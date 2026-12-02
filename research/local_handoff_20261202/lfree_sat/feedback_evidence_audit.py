"""Independently audit saved SAT/local feedback experiments and their evidence.

This imports neither the search, its feedback module nor its SAT encoder.  Each
distinct stored core is checked against a separately constructed strict CNF by
Glucose 3.  This is independent solver corroboration, not a checked proof log.
Finite experiments do not imply a general SAT speedup or a nonexistence result.
"""

from __future__ import annotations

import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path

from pysat.solvers import Solver
from verifier import check_grid, load_witness, validate_witness


ORIENTATION = "paper-lower-left"
METHOD = "alternating_local_sat_core_feedback"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, name, minimum=0):
    require(type(value) is int and value >= minimum,
            f"{name} must be an integer >= {minimum}")
    return value


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    def invalid_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")
    with path.open("r", encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=_unique_object,
                         parse_constant=invalid_constant)


def independent_cnf(n):
    """Build strict coloring CNF by lower-left corner and upper row.

    Variables are 1 + 3*(row*n + column) + color.  No symmetry constraints,
    phases, source assignments, assumptions, or learned cores are added here.
    """
    integer(n, "n", 1)
    clauses = []
    for cell in range(n*n):
        variables = [3*cell + color + 1 for color in range(3)]
        clauses.append(variables)
        for color in range(3):
            for other in range(color + 1, 3):
                clauses.append([-variables[color], -variables[other]])
    count = 0
    for lower in range(n):
        for left in range(n):
            for upper in range(lower):
                right = left + lower - upper
                if right >= n:
                    continue
                cells = (upper*n + left, lower*n + left, lower*n + right)
                for color in range(3):
                    clauses.append([-(3*cell + color + 1) for cell in cells])
                count += 1
    return clauses, count


def canonical_core(raw, n):
    require(type(raw) is list and raw, "stored core must be a nonempty JSON array")
    assignments = {}
    for entry in raw:
        require(type(entry) is list and len(entry) == 2,
                "core entries must be [cell, color] pairs")
        cell, color = entry
        integer(cell, "core cell")
        integer(color, "core color")
        require(cell < n*n and color < 3, "core assignment is outside the grid/color range")
        require(cell not in assignments, "stored core repeats a cell or requires conflicting colors")
        assignments[cell] = color
    return tuple(sorted(assignments.items()))


def audit_runs(root, run_names):
    """Return a JSON-serializable PASS report, raising on any failed check."""
    root = Path(root).resolve()
    require(run_names and len(run_names) == len(set(run_names)),
            "runs must be a nonempty list without duplicates")
    findings = {
        "arithmetic": "exact Python integer recounts",
        "core_check": "independent strict CNF, Glucose 3, UNSAT assumptions; no proof-log certification",
        "source_integrity": [], "witnesses": [], "rows": [], "runs": {},
        "formulae": [], "stored_cores": 0, "unique_core_entailments_checked": 0,
        "sat_calls": 0, "unsat_calls": 0, "budget_calls": 0,
        "frozen_unsat_calls": 0, "empty_core_calls": 0,
        "core_guided_moves": 0, "score_changed_moves": 0, "core_weight_updates": 0,
        "checks": [
            "All archived source/input files match the recorded SHA-256 values",
            "Every worker input-grid hash matches its archived seed input",
            "Every candidate is well formed and its residual is independently recounted",
            "Every zero-residual candidate has a valid matching hashed witness",
            "Every stored distinct core is independently UNSAT under the strict base formula",
            "Core trace references, sizes, releases and SAT/UNSAT/budget counts agree",
            "Control arms have no feedback moves, score changes or weight updates",
            "Every valid saved coloring breaks every stored core",
            "Summary rows agree with worker files",
        ],
    }
    solvers = {}
    checked_cores = set()
    with ExitStack() as stack:
        for run_name in run_names:
            folder = (root / "results" / run_name).resolve()
            require(folder.is_relative_to(root / "results"), "run path escapes results")
            summary = read_json(folder / "summary.json")
            require(summary.get("run_id") == run_name, "summary run identifier mismatch")
            hashes = summary.get("source_hashes")
            require(type(hashes) is dict and hashes, "source hash manifest is absent/empty")
            for filename, expected in sorted(hashes.items()):
                snapshot = (folder / "source" / filename).resolve()
                require(snapshot.is_relative_to(folder / "source"), "source path escapes snapshot")
                require(sha256(snapshot) == expected, f"source hash mismatch: {snapshot}")
                findings["source_integrity"].append({
                    "path": str(snapshot.relative_to(root)), "sha256": expected})
            saved_rows = summary.get("rows")
            require(type(saved_rows) is list, "summary rows must be an array")
            by_label = {}
            for row in saved_rows:
                require(type(row) is dict and type(row.get("label")) is str,
                        "summary row has no string label")
                require(row["label"] not in by_label, "duplicate summary row label")
                by_label[row["label"]] = row
            workers = sorted(path for path in folder.glob("*.json")
                             if path.name != "summary.json" and not path.name.endswith(".witness.json"))
            require(workers, "run contains no worker JSON files")
            require({path.stem for path in workers} == set(by_label),
                    "worker files and summary row labels differ")
            run_rows = []
            associated_witnesses = set()
            for path in workers:
                data = read_json(path)
                label = f"{run_name}/{path.stem}"
                require(data.get("method") == METHOD, f"unsupported worker method: {label}")
                require(data.get("orientation") == ORIENTATION and data.get("k") == 3,
                        f"orientation/colors differ: {label}")
                n = integer(data.get("n"), "n", 1)
                seed = data.get("seed")
                require(type(seed) is int, "seed must be an integer")
                mode = data.get("mode")
                require(mode in ("feedback", "no_feedback", "local"), "invalid search mode")
                input_name = f"input_s{seed}.json"
                require(input_name in hashes, f"input missing from source hashes: {label}")
                initial = read_json(folder / "source" / input_name)
                require(initial.get("orientation") == ORIENTATION, "input orientation mismatch")
                source_grid = initial.get("grid")
                require(type(source_grid) is list and 0 < len(source_grid) <= n, "bad input-grid size")
                check_grid(source_grid, len(source_grid), 3)
                source_digest = hashlib.sha256(json.dumps(source_grid, separators=(",", ":")).encode()).hexdigest()
                require(data.get("source_grid_sha256") == source_digest,
                        f"input-grid hash mismatch: {label}")
                require(data.get("source_n") == len(source_grid), "source_n differs from archived input")
                residual = len(check_grid(data.get("grid"), n, 3))
                require(integer(data.get("best_violations"), "best_violations") == residual,
                        f"saved residual differs: {label}")
                require(integer(data.get("independent_residual"), "independent_residual") == residual,
                        f"prior independent residual differs: {label}")
                require(data.get("nonexistence_certified") is False,
                        "worker incorrectly asserts certified nonexistence")
                witness_path = path.with_name(path.stem + ".witness.json")
                if residual == 0:
                    witness = load_witness(witness_path)
                    verification = validate_witness(witness)
                    require(verification["valid"], f"invalid witness: {label}")
                    require(witness["n"] == n and witness["k"] == 3 and witness["grid"] == data["grid"],
                            "witness differs from worker coloring")
                    witness_digest = sha256(witness_path)
                    require(data.get("witness_sha256") == witness_digest, "witness hash mismatch")
                    require(data.get("independently_verified") is True, "zero residual lacks verification flag")
                    associated_witnesses.add(witness_path)
                    findings["witnesses"].append({"path": str(witness_path.relative_to(root)),
                        "sha256": witness_digest, "n": n, "k": 3, "valid": True,
                        "checked_Ls": verification["checked_pairs"], "implied_R3_lower_bound": n+1})
                else:
                    require(not witness_path.exists() and "witness_sha256" not in data,
                            "invalid candidate has an associated witness")
                    require(data.get("independently_verified") is False,
                            "invalid candidate marked independently verified")
                raw_cores = data.get("cores")
                require(type(raw_cores) is list, "cores must be a JSON array")
                cores = [canonical_core(raw, n) for raw in raw_cores]
                require(len(set(cores)) == len(cores), "duplicate stored core")
                require(integer(data.get("unique_cores"), "unique_cores") == len(cores),
                        "unique core count differs")
                if cores and n not in solvers:
                    clauses, geometric_count = independent_cnf(n)
                    solvers[n] = stack.enter_context(Solver(name="g3", bootstrap_with=clauses))
                    findings["formulae"].append({"n": n, "variables": 3*n*n,
                        "clauses": len(clauses), "geometric_Ls": geometric_count,
                        "solver": "g3", "symmetry_constraints": 0})
                for core in cores:
                    key = (n, core)
                    if key not in checked_cores:
                        assumptions = [3*cell + color + 1 for cell, color in core]
                        require(solvers[n].solve(assumptions=assumptions) is False,
                                f"core is not entailed by base formula: {label}: {core}")
                        checked_cores.add(key)
                    if residual == 0:
                        require(any(data["grid"][cell//n][cell % n] != color for cell, color in core),
                                f"valid coloring violates learned core: {label}")
                trace = data.get("trace")
                require(type(trace) is list, "trace must be an array")
                require(integer(data.get("epochs_completed"), "epochs_completed") == len(trace),
                        "completed epoch count differs")
                counts = {"sat_calls": 0, "unsat_calls": 0, "budget_calls": 0,
                          "frozen_unsat_calls": 0, "empty_core_calls": 0,
                          "core_guided_moves": 0, "score_changed_moves": 0}
                referenced = set()
                steps = 0
                for epoch_index, epoch in enumerate(trace):
                    require(epoch.get("epoch") == epoch_index, "epoch sequence differs")
                    steps += integer(epoch.get("local_steps"), "local_steps")
                    for name in ("core_guided_moves", "score_changed_moves"):
                        counts[name] += integer(epoch.get(name), name)
                    calls = epoch.get("calls")
                    require(type(calls) is list, "epoch calls must be an array")
                    for attempt, call in enumerate(calls):
                        require(call.get("attempt") == attempt, "attempt sequence differs")
                        counts["sat_calls"] += 1
                        outcome = call.get("outcome")
                        require(outcome in ("SAT", "FROZEN_UNSAT", "EMPTY_CORE_UNCERTIFIED", "BUDGET"),
                                "unknown SAT call outcome")
                        if outcome == "FROZEN_UNSAT":
                            counts["unsat_calls"] += 1
                            counts["frozen_unsat_calls"] += 1
                            core_id = integer(call.get("core_id"), "core_id")
                            require(core_id < len(cores), "trace core_id outside stored cores")
                            require(integer(call.get("core_size"), "core_size", 1) == len(cores[core_id]),
                                    "trace core size differs")
                            core_cells = {cell for cell, color in cores[core_id]}
                            require(call.get("core_release") in core_cells, "released cell does not hit core")
                            released = call.get("released")
                            require(type(released) is list, "released cells must be an array")
                            require(all(type(cell) is int and 0 <= cell < n*n for cell in released)
                                    and len(set(released)) == len(released), "invalid released cells")
                            require(not core_cells.intersection(released), "core contains an unfrozen cell")
                            require(integer(call.get("frozen"), "frozen") + len(released) == n*n,
                                    "frozen/released count differs")
                            referenced.add(core_id)
                        else:
                            require("core_id" not in call and "core_size" not in call,
                                    "non-core outcome carries a core reference")
                            if outcome == "EMPTY_CORE_UNCERTIFIED":
                                counts["unsat_calls"] += 1
                                counts["empty_core_calls"] += 1
                            elif outcome == "BUDGET":
                                counts["budget_calls"] += 1
                require(referenced == set(range(len(cores))), "stored cores and trace references differ")
                require(integer(data.get("steps"), "steps") == steps, "local step total differs")
                for name in ("sat_calls", "unsat_calls", "budget_calls", "core_guided_moves", "score_changed_moves"):
                    require(integer(data.get(name), name) == counts[name], f"{name} total differs: {label}")
                require(integer(data.get("repeated_cores"), "repeated_cores")
                        == counts["frozen_unsat_calls"] - len(cores), "repeated core total differs")
                updates = integer(data.get("core_weight_updates"), "core_weight_updates")
                active = integer(data.get("active_feedback_cores"), "active_feedback_cores")
                violated = integer(data.get("feedback_violated_cores"), "feedback_violated_cores")
                require(violated <= active <= len(cores), "feedback core count outside stored pool")
                require(updates <= counts["frozen_unsat_calls"], "more core updates than observed cores")
                if mode != "feedback":
                    require(updates == active == violated == counts["core_guided_moves"]
                            == counts["score_changed_moves"] == 0, "control arm consumed feedback")
                else:
                    if cores:
                        require(active > 0 and updates >= active, "feedback arm observed cores but never stored them")
                    require(counts["core_guided_moves"] <= steps and counts["score_changed_moves"] <= steps,
                            "feedback move count exceeds all local moves")
                if mode == "local":
                    require(not cores and counts["sat_calls"] == 0, "local arm unexpectedly called SAT")
                saved_row = by_label[path.stem]
                for key, value in saved_row.items():
                    if key != "label":
                        require(data.get(key) == value, f"summary/worker mismatch: {label}: {key}")
                audited = {"run": run_name, "label": path.stem, "n": n, "seed": seed,
                    "mode": mode, "status": data.get("status"), "residual": residual,
                    "steps": steps, "stored_cores": len(cores), "active_feedback_cores": active,
                    "core_weight_updates": updates, "source_grid_sha256": source_digest,
                    "worker_sha256": sha256(path), **counts}
                run_rows.append(audited)
                findings["rows"].append(audited)
                findings["stored_cores"] += len(cores)
                findings["core_weight_updates"] += updates
                for name, value in counts.items():
                    findings[name] += value
            require(set(folder.glob("*.witness.json")) == associated_witnesses,
                    "unassociated witness file exists")
            findings["runs"][run_name] = {"workers": len(run_rows),
                "minimum_residual": min(row["residual"] for row in run_rows),
                "valid_witnesses": sum(row["residual"] == 0 for row in run_rows),
                "stored_cores": sum(row["stored_cores"] for row in run_rows),
                "feedback_workers_with_cores": sum(row["mode"] == "feedback" and row["stored_cores"] > 0
                                                   for row in run_rows)}
    findings["unique_core_entailments_checked"] = len(checked_cores)
    findings["workers_checked"] = len(findings["rows"])
    findings["source_files_checked"] = len(findings["source_integrity"])
    findings["valid_witnesses_checked"] = len(findings["witnesses"])
    findings["largest_valid_grid_in_runs"] = max((w["n"] for w in findings["witnesses"]), default=None)
    findings["new_21_grid_found"] = any(w["n"] >= 21 for w in findings["witnesses"])
    findings["verdict"] = "PASS: saved residuals, source/witness integrity, core entailment and trace accounting"
    findings["non_claims"] = ["No general SAT speedup proved", "No checked UNSAT proof log",
                               "No nonexistence or global optimality claim", "No novelty claim"]
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        findings = audit_runs(Path(__file__).resolve().parent, args.runs)
    except (OSError, ValueError, TypeError, KeyError) as error:
        findings = {"verdict": "FAIL", "error": str(error), "runs": args.runs}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(findings, indent=2), encoding="utf-8")
    print(json.dumps({key: findings[key] for key in
                     ("verdict", "workers_checked", "stored_cores", "unique_core_entailments_checked",
                      "valid_witnesses_checked", "new_21_grid_found", "error") if key in findings}))
    return 1 if findings["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())

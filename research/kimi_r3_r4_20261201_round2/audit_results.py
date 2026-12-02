#!/usr/bin/env python3
"""Audit saved T14 run records and local CNF hashes without experiment imports."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    run_path = RESULTS / "run_results.json"
    run_raw = run_path.read_bytes()
    run = json.loads(run_raw)
    need(run["status"] == "UNDECIDED", "unexpected overall run status")
    need([case["branch"] for case in run["results"]] == ["bichromatic", "rainbow"], "branch coverage mismatch")
    observations = []
    for case in run["results"]:
        need((case["n"], case["budget"], case["facet_floor"]) == (14, 16, 13), "experiment parameters changed")
        need(case["conflict_budget"] == 20000, "conflict budget changed")
        need(case["solver_return"] == "UNKNOWN" and case["status"] == "UNDECIDED", "unexpected solver interpretation")
        need(case["directed_L_count"] == 364 and case["facet_L_counts"] == [286, 286, 286], "geometry record changed")
        need(case["solver_stats"]["conflicts"] in (20000, 20001), "unexpected conflict count")
        need("witness" not in case and "proof" not in case, "UNKNOWN case acquired a certificate field")
        cnf_raw = (RESULTS / case["cnf"]).read_bytes()
        need(digest(cnf_raw) == case["cnf_sha256"], "CNF hash mismatch")
        header = cnf_raw.splitlines()[0].decode("ascii").split()
        need(header[:2] == ["p", "cnf"], "invalid CNF header")
        need((int(header[2]), int(header[3])) == (case["variables"], case["clauses"]), "CNF dimensions mismatch")
        branch = case["branch"]
        need(not list(RESULTS.glob(f"*_{branch}_witness.json")), "unexpected witness artifact")
        need(not list(RESULTS.glob(f"*_{branch}.drat")), "unexpected proof artifact")
        observations.append({
            "branch": branch,
            "solver_return": case["solver_return"],
            "conflicts": case["solver_stats"]["conflicts"],
            "variables": case["variables"],
            "clauses": case["clauses"],
            "cnf_sha256": case["cnf_sha256"],
            "elapsed_seconds": case["elapsed_seconds"],
        })

    regression_raw = (RESULTS / "regression_results.json").read_bytes()
    optimized_raw = (RESULTS / "regression_results_optimized.json").read_bytes()
    regression = json.loads(regression_raw)
    optimized = json.loads(optimized_raw)
    need(regression == optimized, "ordinary and optimized regression JSON differ")
    need(regression["status"] == "PASS", "regression did not pass")
    geometry = regression["geometry"]
    need((geometry["host_cells"], geometry["host_directed_Ls"]) == (91, 364), "regression host geometry mismatch")
    need({tuple(f["translation"]) for f in geometry["facets"]} == {(1, 0, 0), (0, 1, 0), (0, 0, 1)}, "facet coverage mismatch")
    need(all((f["cells"], f["directed_Ls"], f["outside_host_Ls"]) == (78, 286, 78) for f in geometry["facets"]), "facet partition mismatch")

    artifacts = [
        HERE / "near_extremal_14.py",
        HERE / "test_near_extremal_14.py",
        HERE / "verify_parent_witness.py",
        HERE / "audit_results.py",
        run_path,
        RESULTS / "regression_results.json",
        RESULTS / "regression_results_optimized.json",
    ]
    output = {
        "status": "PASS",
        "scope": "Saved-record and CNF-hash audit only; not a SAT witness check or UNSAT proof check",
        "run_status": "UNDECIDED",
        "observations": observations,
        "regression_status": "PASS",
        "ordinary_and_optimized_regression_json_equal": True,
        "witness_or_proof_files_present": False,
        "input_sha256": {path.relative_to(HERE).as_posix(): digest(path.read_bytes()) for path in artifacts},
        "run_results_sha256": digest(run_raw),
        "regression_results_sha256": digest(regression_raw),
        "regression_results_optimized_sha256": digest(optimized_raw),
        "theorem_claim": "None",
    }
    raw = (json.dumps(output, indent=2) + "\n").encode("utf-8")
    (RESULTS / "audit_results.json").write_bytes(raw)
    print(raw.decode("utf-8"), end="")


if __name__ == "__main__":
    main()

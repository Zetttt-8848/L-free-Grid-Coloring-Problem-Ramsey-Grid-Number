"""Paired warm-extension experiments with identical source witnesses and budgets.

This measures completion from a supplied smaller coloring, not cold SAT solving.
Published crops are reconstruction benchmarks, never new lower-bound evidence.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys
import time

from benchmark import execute, digest, recover_checkpoint
from verifier import load_witness, validate_witness


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sizes", default="20,21")
    p.add_argument("--seeds", default="0")
    p.add_argument("--anchors", default="top_left,top_right,bottom_left,bottom_right")
    p.add_argument("--methods", default="phase,random,structural,hs")
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--seconds", type=float, default=8)
    p.add_argument("--conflicts", type=int, default=10000)
    p.add_argument("--rounds", type=int, default=500)
    p.add_argument("--run-id", required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parent
    folder = root/"results"/a.run_id
    folder.mkdir(parents=True, exist_ok=False)
    source = load_witness(root/"inputs/paper20.json")
    sources = {name: digest(root/name) for name in [
        "solver.py", "verifier.py", "repair.py", "hs_repair.py", "benchmark.py", "extension_benchmark.py",
        "inputs/paper20.json"]}
    jobs = [(n, seed, anchor, method) for n in map(int, a.sizes.split(","))
            for seed in map(int, a.seeds.split(","))
            for anchor in a.anchors.split(",") for method in a.methods.split(",")]
    random.Random(1781).shuffle(jobs)
    rows = []
    for n, seed, anchor, method in jobs:
        m = n-1
        if not 1 <= m <= source["n"]:
            raise ValueError("published crop only supports target sizes 2..21")
        grid = [row[:m] for row in source["grid"][:m]]
        witness = {"schema_version": 1, "n": m, "k": 3, "orientation": "paper-lower-left",
                   "grid": grid, "provenance": {"source": "published20 top-left crop", "not_new": True}}
        assert validate_witness(witness)["valid"]
        small = folder/f"source{m}.json"
        small.write_text(json.dumps(witness, indent=2), encoding="utf-8")
        label = f"n{n}_{method}_{anchor}_s{seed}"
        output = folder/f"{label}.json"
        common = ["--n", str(n), "--solver", a.solver, "--seed", str(seed), "--output", str(output)]
        if method == "phase":
            dr, dc = (1 if anchor.startswith("bottom") else 0), (1 if anchor.endswith("right") else 0)
            rng = random.Random(seed)
            old = {(r+dr, c+dc): grid[r][c] for r in range(m) for c in range(m)}
            hinted = [[old.get((r,c), rng.randrange(3)) for c in range(n)] for r in range(n)]
            hintfile = folder/f"{label}.hint.json"
            hintfile.write_text(json.dumps({"grid": hinted}), encoding="utf-8")
            command = [sys.executable, "-X", "utf8", str(root/"solver.py"), *common,
                       "--hint", str(hintfile), "--budget-conflicts", "100000000"]
        else:
            script = "hs_repair.py" if method in ("hs", "hs_greedy") else "repair.py"
            command = [sys.executable, "-X", "utf8", str(root/script), *common,
                       "--input", str(small), "--anchor", anchor,
                       "--budget-conflicts", str(a.conflicts), "--rounds", str(a.rounds)]
            if method == "hs_greedy":
                command += ["--hitting-mode", "greedy"]
            elif method != "hs":
                command += ["--policy", method]
        result = execute(command, output, a.seconds)
        if result["status"] == "TIMEOUT" and output.exists():
            partial = recover_checkpoint(output)
            partial.update({"worker_status_at_checkpoint": partial["status"],
                            "status": "TIMEOUT", "process_seconds": result["process_seconds"],
                            "wall_limit_seconds": a.seconds, "argv": command})
            result = partial
        result.update({"n": n, "seed": seed, "anchor": anchor, "method": method})
        if result.get("grid") is not None:
            found = {"schema_version": 1, "n": n, "k": 3,
                     "orientation": "paper-lower-left", "grid": result["grid"],
                     "provenance": {"run": a.run_id, "method": method, "source": str(small)}}
            verification = validate_witness(found)
            if not verification["valid"]:
                raise RuntimeError("Invalid returned SAT coloring")
            result["verification"] = verification
            result["status"] = "SAT_VERIFIED"
            certificate = folder/f"{label}.witness.json"
            certificate.write_text(json.dumps(found, indent=2), encoding="utf-8")
            result["witness_sha256"] = digest(certificate)
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        trace = result.get("trace", [])
        stats = result.get("stats", result.get("stats_cumulative", trace[-1].get("stats_cumulative", {}) if trace else {}))
        row = {key: result.get(key) for key in ("n", "seed", "anchor", "method", "status", "process_seconds")}
        row.update({"rounds_completed": len(trace), "remaining_frozen": result.get("remaining_frozen"),
                    "conflicts_last_checkpoint": stats.get("conflicts"),
                    "frozen_unsat_calls": sum(t.get("outcome") == "FROZEN_UNSAT" for t in trace)})
        rows.append(row)
        print(json.dumps(row), flush=True)
        (folder/"summary.json").write_text(json.dumps({"rows": rows, "source_hashes": sources,
            "sources_unchanged": all(digest(root/name) == sha for name,sha in sources.items()),
            "wall_limit_seconds": a.seconds, "solver": a.solver,
            "scope": "warm extension of published crops; not cold-solving performance",
            "argv": sys.argv}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

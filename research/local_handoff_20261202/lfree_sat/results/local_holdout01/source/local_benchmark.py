"""Ablate dynamic weighting on paired near-solution searches (not a proof)."""
import argparse
import json
from pathlib import Path
import random
import sys

from benchmark import digest, execute
from verifier import check_grid


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=21)
    p.add_argument("--seeds", default="0,1,2,3")
    p.add_argument("--steps", type=int, default=30000)
    p.add_argument("--seconds", type=float, default=15)
    p.add_argument("--run-id", required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parent
    folder = root/"results"/a.run_id
    folder.mkdir(parents=True, exist_ok=False)
    source_files = ["local_search.py", "local_benchmark.py", "benchmark.py", "verifier.py", "inputs/paper20.json"]
    hashes = {name: digest(root/name) for name in source_files}
    jobs = [(seed, interval) for seed in map(int,a.seeds.split(",")) for interval in (0,1000)]
    random.Random(641).shuffle(jobs)
    rows = []
    for seed, interval in jobs:
        output = folder/f"n{a.n}_s{seed}_w{interval}.json"
        command = [sys.executable,"-X","utf8",str(root/"local_search.py"),"--n",str(a.n),
                   "--input",str(root/"inputs/paper20.json"),"--seed",str(seed),
                   "--steps",str(a.steps),"--weight-interval",str(interval),"--output",str(output)]
        result = execute(command,output,a.seconds)
        if result.get("grid") is not None:
            independently_counted = len(check_grid(result["grid"],a.n,3))
            if independently_counted != result["best_violations"]:
                raise RuntimeError("Independent candidate recount disagrees")
            result["independent_violations"] = independently_counted
        result.update({"seed":seed,"weight_interval":interval})
        output.write_text(json.dumps(result,indent=2),encoding="utf-8")
        row = {key:result.get(key) for key in ("seed","weight_interval","status","initial_violations",
                 "best_violations","best_step","process_seconds")}
        rows.append(row)
        print(json.dumps(row),flush=True)
        (folder/"summary.json").write_text(json.dumps({"rows":rows,"source_hashes":hashes,
            "sources_unchanged":all(digest(root/name)==sha for name,sha in hashes.items()),
            "scope":"Fixed-step weighted versus unweighted local search; residual violations are invalid grids",
            "argv":sys.argv},indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()

"""Sequential, process-bounded paired benchmark; every SAT model is checked.

Seeds 0,1,... describe equivalent variable-order perturbations, not independent
mathematical instances. No speedup is inferred from a timeout.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import subprocess
import sys
import time

from verifier import validate_witness


VARIANTS = {
    "exact": [],
    "weak": ["--weak"],
    "precedence": ["--symmetry", "first"],
    "degree": ["--order", "degree"],
    "degree_precedence": ["--order", "degree", "--symmetry", "first"],
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recover_checkpoint(output):
    """Recover complete logged rounds, never a missing SAT model or solver state."""
    data = json.loads(output.read_text(encoding="utf-8"))
    path = output.with_suffix(".trace.jsonl")
    if not path.exists():
        return data
    lines = path.read_bytes().splitlines(keepends=True)
    rounds = []
    for index, raw in enumerate(lines):
        try:
            item = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            if index == len(lines)-1 and not raw.endswith(b"\n"):
                break
            raise ValueError("Corrupt complete checkpoint log line")
        if item["run_id"] != data["run_id"] or item["round"] != index+1:
            raise ValueError("Checkpoint log run or sequence mismatch")
        record = item["record"]
        if record["round"] != item["round"]:
            raise ValueError("Checkpoint log record index mismatch")
        rounds.append(record)
    if len(rounds) < len(data.get("trace", [])):
        raise ValueError("Checkpoint log shorter than saved trace")
    if rounds[:len(data.get("trace", []))] != data.get("trace", []):
        raise ValueError("Checkpoint log disagrees with saved history")
    data["trace"] = rounds
    data["completed_rounds_recovered"] = len(rounds)
    if rounds:
        last = rounds[-1]
        data["stats_cumulative"] = last["stats_cumulative"]
        data["core_count"] = last["core_count"]
        data["remaining_frozen"] = last["frozen_count"]
        data["hitting_set_size"] = last["hitting_set_size"]
    return data


def execute(command, output, seconds):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("wall limit must be finite and positive")
    start = time.perf_counter()
    try:
        completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", timeout=seconds)
        result = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {
            "status": "ERROR", "stderr": completed.stderr, "stdout": completed.stdout}
        result["exit_code"] = completed.returncode
        if completed.returncode:
            result["status"] = "ERROR"
            result["stderr"] = completed.stderr
    except subprocess.TimeoutExpired:
        result = {"status": "TIMEOUT", "grid": None}
    result["process_seconds"] = time.perf_counter()-start
    result["wall_limit_seconds"] = seconds
    result["argv"] = command
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sizes", default="16,18,20")
    p.add_argument("--seeds", default="0,1,2")
    p.add_argument("--solvers", default="cadical195,g4")
    p.add_argument("--variants", default="exact,weak,precedence,degree,degree_precedence")
    p.add_argument("--seconds", type=float, default=8)
    p.add_argument("--conflicts", type=int, default=30000)
    p.add_argument("--run-id", required=True)
    a = p.parse_args()
    if a.conflicts <= 0 or not math.isfinite(a.seconds) or a.seconds <= 0:
        p.error("conflicts and finite wall time must be positive")
    root = Path(__file__).resolve().parent
    folder = root / "results" / a.run_id
    folder.mkdir(parents=True, exist_ok=False)
    source_files = [root/name for name in ("solver.py", "verifier.py", "benchmark.py")]
    inputs = {str(x.relative_to(root)): digest(x) for x in source_files}
    snapshot = folder/"source"
    snapshot.mkdir()
    for source in source_files:
        (snapshot/source.name).write_bytes(source.read_bytes())
    jobs = [(n, seed, backend, variant)
            for n in map(int, a.sizes.split(","))
            for seed in map(int, a.seeds.split(","))
            for backend in a.solvers.split(",")
            for variant in a.variants.split(",")]
    random.Random(9142).shuffle(jobs)
    rows = []
    started = time.time()
    for n, seed, backend, variant in jobs:
        label = f"n{n}_{backend}_{variant}_s{seed}"
        output = folder / f"{label}.json"
        order = "row" if seed == 0 else "random"
        command = [sys.executable, "-X", "utf8", str(root/"solver.py"),
                   "--n", str(n), "--solver", backend, "--order", order,
                   "--seed", str(seed), "--budget-conflicts", str(a.conflicts),
                   "--output", str(output), *VARIANTS[variant]]
        result = execute(command, output, a.seconds)
        result.update({"n": n, "k": 3, "variant": variant, "seed": seed, "solver": backend})
        if result["status"] == "SAT":
            witness = {"schema_version": 1, "n": n, "k": 3,
                       "orientation": "paper-lower-left", "grid": result["grid"],
                       "provenance": {"run": a.run_id, "label": label}}
            verified = validate_witness(witness)
            if not verified["valid"]:
                raise RuntimeError(f"Independent verification failed: {label}: {verified}")
            certificate = folder / f"{label}.witness.json"
            certificate.write_text(json.dumps(witness, indent=2), encoding="utf-8")
            result["verification"] = verified
            result["witness_sha256"] = digest(certificate)
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        row = {key: result.get(key) for key in (
            "n", "variant", "seed", "solver", "status", "solve_seconds", "total_seconds", "process_seconds")}
        row.update({key: result.get("stats", {}).get(key) for key in ("conflicts", "decisions", "propagations")})
        rows.append(row)
        print(json.dumps(row), flush=True)
        with (folder/"summary.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(row))
            writer.writeheader()
            writer.writerows(rows)
    report = {
        "run_id": a.run_id, "started_unix": started, "elapsed_seconds": time.time()-started,
        "python": sys.version, "platform": platform.platform(),
        "argv": sys.argv, "execution": "sequential single worker; other host workloads uncontrolled",
        "source_hashes": inputs, "rows": rows,
        "sources_unchanged": all(digest(root/name) == sha for name,sha in inputs.items()),
        "caveats": ["Equivalent formula permutations, not independent problem families",
                    "Cold subprocess startup included in process_seconds",
                    "TIMEOUT and BUDGET are unresolved; UNSAT status is uncertified",
                    "Do not compare runtime to paper hardware or claim global record"]}
    (folder/"summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

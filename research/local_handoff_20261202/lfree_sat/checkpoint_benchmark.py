"""Same search trace, different recording implementation: no inference of SAT speedup."""
import json
from pathlib import Path
import random
import sys
from benchmark import execute,digest


def main():
    root=Path(__file__).resolve().parent
    folder=root/"results/checkpoint01"
    folder.mkdir(parents=True,exist_ok=False)
    old=root/"results/candidate01/source/hs_repair.py"
    source=root/"results/local_holdout01/n21_s5_w1000.json"
    inputs=["hs_repair.py","repair.py","solver.py","checkpoint_benchmark.py","benchmark.py",
            "results/candidate01/source/hs_repair.py","results/candidate01/source/repair.py",
            "results/candidate01/source/solver.py","results/local_holdout01/n21_s5_w1000.json"]
    hashes={name:digest(root/name) for name in inputs}
    jobs=[(kind,repeat) for kind in ("old","throttled") for repeat in range(3)]
    random.Random(619).shuffle(jobs)
    rows=[]
    signatures=[]
    for kind,repeat in jobs:
        output=folder/f"{kind}_{repeat}.json"
        script=old if kind=="old" else root/"hs_repair.py"
        command=[sys.executable,"-X","utf8",str(script),"--n","21","--input",str(source),
                 "--candidate","--anchor","top_left","--solver","cadical195","--seed","0",
                 "--budget-conflicts","10000","--rounds","300","--output",str(output)]
        data=execute(command,output,30)
        if data["status"] in ("TIMEOUT","ERROR"):
            raise RuntimeError("Fixed-work comparison did not complete")
        signature=[{key:t.get(key) for key in ("round","outcome","core_cells","hitting_set_cells","stats_cumulative")}
                   for t in data["trace"]]
        signatures.append(signature)
        if signature!=signatures[0]:
            raise RuntimeError("Search traces differ; timing attribution invalid")
        data["search_trace_matches"]=True
        output.write_text(json.dumps(data,indent=2),encoding="utf-8")
        row={"kind":kind,"repeat":repeat,"process_seconds":data["process_seconds"],
             "elapsed_seconds":data["elapsed_seconds"],"core_count":data["core_count"],
             "solve_seconds":data["solve_seconds"],"hitman_seconds":data["hitman_seconds"],"trace_matches":True}
        rows.append(row)
        print(json.dumps(row),flush=True)
        (folder/"summary.json").write_text(json.dumps({"rows":rows,"source_hashes":hashes,
            "sources_unchanged":all(digest(root/name)==sha for name,sha in hashes.items()),
            "scope":"Same 300 search rounds; measures recording overhead only"},indent=2),encoding="utf-8")


if __name__=="__main__":
    main()

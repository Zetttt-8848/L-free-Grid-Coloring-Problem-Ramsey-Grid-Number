"""Compare phase hints and core repairs from the SAME invalid complete candidate."""
import argparse
import json
from pathlib import Path
import random
import sys

from benchmark import execute, digest, recover_checkpoint
from verifier import check_grid, validate_witness


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--inputs", nargs="+", required=True)
    p.add_argument("--methods", default="phase,random,blocked,hs")
    p.add_argument("--seconds", type=float, default=12)
    p.add_argument("--conflicts", type=int, default=10000)
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--rounds", type=int, default=1000)
    p.add_argument("--run-id", required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    folder=root/"results"/a.run_id
    folder.mkdir(parents=True,exist_ok=False)
    files=["solver.py","repair.py","hs_repair.py","verifier.py","benchmark.py","candidate_benchmark.py",*a.inputs]
    hashes={name:digest(root/name) for name in files}
    jobs=[(path,method) for path in a.inputs for method in a.methods.split(",")]
    random.Random(7181).shuffle(jobs)
    rows=[]
    for source,method in jobs:
        src=json.loads((root/source).read_text(encoding="utf-8"))
        grid=src["grid"]
        n=len(grid)
        invalid=check_grid(grid,n,3)
        label=Path(source).stem+"_"+method
        output=folder/(label+".json")
        common=["--n",str(n),"--solver",a.solver,"--seed","0","--output",str(output)]
        if method=="phase":
            command=[sys.executable,"-X","utf8",str(root/"solver.py"),*common,
                     "--hint",str(root/source),"--budget-conflicts","100000000"]
        else:
            command=[sys.executable,"-X","utf8",str(root/("hs_repair.py" if method in ("hs","hs_greedy") else "repair.py")),
                     *common,"--input",str(root/source),"--candidate","--anchor","top_left",
                     "--budget-conflicts",str(a.conflicts),"--rounds",str(a.rounds)]
            if method=="hs_greedy":
                command += ["--hitting-mode","greedy"]
            elif method!="hs":
                command += ["--policy",method]
        result=execute(command,output,a.seconds)
        if result["status"]=="TIMEOUT" and output.exists():
            partial=recover_checkpoint(output)
            partial.update({"status":"TIMEOUT","process_seconds":result["process_seconds"],"argv":command,
                            "wall_limit_seconds":a.seconds})
            result=partial
        if result.get("grid") is not None:
            certificate={"schema_version":1,"n":n,"k":3,"orientation":"paper-lower-left",
                         "grid":result["grid"],"provenance":{"run":a.run_id,"candidate":source}}
            verification=validate_witness(certificate)
            if not verification["valid"]:
                raise RuntimeError("returned SAT grid is invalid")
            result["status"]="SAT_VERIFIED"
            result["verification"]=verification
            (folder/(label+".witness.json")).write_text(json.dumps(certificate,indent=2),encoding="utf-8")
        result.update({"source_candidate":source,"source_violations":len(invalid),"method":method})
        output.write_text(json.dumps(result,indent=2),encoding="utf-8")
        trace=result.get("trace",[])
        row={key:result.get(key) for key in ("source_candidate","source_violations","method","status","process_seconds",
                                            "remaining_frozen","hitting_set_size","core_count")}
        row["rounds_completed"]=len(trace)
        row["conflicts_last_checkpoint"]=result.get("stats_cumulative",trace[-1].get("stats_cumulative",{}) if trace else result.get("stats",{})).get("conflicts")
        rows.append(row)
        print(json.dumps(row),flush=True)
        (folder/"summary.json").write_text(json.dumps({"rows":rows,"source_hashes":hashes,
            "sources_unchanged":all(digest(root/name)==sha for name,sha in hashes.items()),
            "wall_limit_seconds":a.seconds,"scope":"Exploratory frontier repair of selected near-solutions", "argv":sys.argv},indent=2),encoding="utf-8")


if __name__=="__main__":
    main()

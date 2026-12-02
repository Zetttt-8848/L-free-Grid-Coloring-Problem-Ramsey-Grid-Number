"""Paired wall-bounded ablation of SAT-core feedback, sequential randomized jobs."""
import argparse
import csv
import json
from importlib.metadata import version
from pathlib import Path
import platform
import random
import sys
import time

from benchmark import digest,execute
from verifier import check_grid,validate_witness


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-id",required=True)
    p.add_argument("--family",choices=("extension","frontier","random"),default="extension")
    p.add_argument("--seeds",default="10,11,12,13")
    p.add_argument("--n",type=int,default=21)
    p.add_argument("--seconds",type=float,default=8)
    p.add_argument("--epoch-steps",type=int,default=2000)
    p.add_argument("--sat-calls",type=int,default=16)
    p.add_argument("--conflicts",type=int,default=1000)
    p.add_argument("--core-weight",type=int,default=8)
    p.add_argument("--modes",default="local,no_feedback,feedback")
    a=p.parse_args()
    if a.n<1 or a.seconds<=0:
        p.error("n and seconds must be positive")
    root=Path(__file__).resolve().parent
    folder=root/"results"/a.run_id
    folder.mkdir(parents=True,exist_ok=False)
    source=folder/"source"
    source.mkdir()
    names=("feedback_benchmark.py","guided_search.py","core_feedback.py","core_feedback_fast.py","local_search.py",
           "solver.py","benchmark.py","verifier.py")
    hashes={}
    for name in names:
        hashes[name]=digest(root/name)
        (source/name).write_bytes((root/name).read_bytes())
    cases=[]
    for seed in map(int,a.seeds.split(",")):
        if a.family=="extension":
            if a.n!=21:
                p.error("extension family currently fixes paper20 -> 21")
            data=json.loads((root/"inputs/paper20.json").read_text(encoding="utf-8"))
        elif a.family=="frontier":
            if a.n!=21:
                p.error("frontier family currently fixes n=21")
            data=json.loads((root/f"results/local_holdout01/n21_s{seed}_w1000.json").read_text(encoding="utf-8"))
        else:
            rng=random.Random(seed ^ 0x71A1)
            data={"n":a.n,"grid":[[rng.randrange(3) for _ in range(a.n)] for _ in range(a.n)]}
        initial={"grid":data["grid"],"orientation":"paper-lower-left",
                 "provenance":{"family":a.family,"seed":seed,"source_role":"candidate_initialization"}}
        filename=f"input_s{seed}.json"
        (source/filename).write_text(json.dumps(initial),encoding="utf-8")
        hashes[filename]=digest(source/filename)
        cases.extend((seed,mode,filename) for mode in a.modes.split(","))
    random.Random(86109).shuffle(cases)
    rows=[]
    summary={"run_id":a.run_id,"family":a.family,"parameters":vars(a),
             "source_hashes":hashes,"python":platform.python_version(),
             "python_sat":version("python-sat"),
             "platform":platform.platform(),"processor":platform.processor(),
             "order_seed":86109,"rows":rows,
             "contract":"Same input and seed, same cooperative end-to-end budget; external cap has two-second safety grace. Serial randomized order; timeouts censored. Separate core entailment audit required.",
             "note":"Seeds are search trajectories, not independent mathematical instances. No global speedup or new bound is inferred from residual counts."}
    started=time.perf_counter()
    for seed,mode,filename in cases:
        label=f"n{a.n}_s{seed}_{mode}"
        output=folder/(label+".json")
        command=[sys.executable,"-X","utf8",str(root/"guided_search.py"),"--n",str(a.n),
                 "--input",str(source/filename),"--seed",str(seed),"--mode",mode,
                 "--output",str(output),"--seconds",str(a.seconds),"--epochs","100000",
                 "--epoch-steps",str(a.epoch_steps),"--sat-calls",str(a.sat_calls),
                 "--conflicts",str(a.conflicts),"--core-weight",str(a.core_weight)]
        result=execute(command,output,a.seconds+2)
        if result["status"]=="TIMEOUT" and output.exists():
            saved=json.loads(output.read_text(encoding="utf-8"))
            saved.update({"interrupted":True,"snapshot_status":saved["status"],"status":"TIMEOUT",
                          "process_seconds":result["process_seconds"],"wall_limit_seconds":a.seconds+2,"argv":command})
            result=saved
        if result["status"]=="ERROR":
            output.write_text(json.dumps(result,indent=2),encoding="utf-8")
            raise RuntimeError(f"worker failed: {result.get('stderr')}")
        if result.get("grid") is not None:
            residual=len(check_grid(result["grid"],a.n,3))
            if residual!=result["best_violations"]:
                raise RuntimeError("independent candidate residual mismatch")
            result["independent_residual"]=residual
            if residual==0:
                witness={"schema_version":1,"n":a.n,"k":3,"orientation":"paper-lower-left",
                         "grid":result["grid"],"provenance":{"run":a.run_id,"label":label}}
                validation=validate_witness(witness)
                if not validation["valid"]:
                    raise RuntimeError("independent witness rejection")
                certificate=folder/(label+".witness.json")
                certificate.write_text(json.dumps(witness,indent=2),encoding="utf-8")
                result["witness_sha256"]=digest(certificate)
                result["independently_verified"]=True
        output.write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")
        row={"label":label,"seed":seed,"mode":mode,**{k:result.get(k) for k in
             ("status","independent_residual","initial_violations","best_violations",
              "final_local_violations","steps","unique_cores","repeated_cores",
              "core_guided_moves","score_changed_moves","sat_calls","unsat_calls",
              "budget_calls","local_seconds","sat_seconds","elapsed_seconds","process_seconds")}}
        rows.append(row)
        summary["elapsed_seconds"]=time.perf_counter()-started
        (folder/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
        with (folder/"summary.csv").open("w",newline="",encoding="utf-8") as stream:
            writer=csv.DictWriter(stream,fieldnames=list(row))
            writer.writeheader()
            writer.writerows(rows)
        print(json.dumps(row),flush=True)


if __name__=="__main__":
    main()

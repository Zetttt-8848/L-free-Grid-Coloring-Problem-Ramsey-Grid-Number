"""Run the independent evidence checker with the installed audit provenance tool."""
import argparse
import json
from pathlib import Path
import platform
import subprocess
import sys


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--audit-skill",type=Path,required=True)
    p.add_argument("--run-id",default="audit01")
    p.add_argument("--runs",nargs="+",required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    declared={"evidence_audit.py","verifier.py","inputs/paper20.json"}
    for name in a.runs:
        folder=root/"results"/name
        declared.update(str(path.relative_to(root)).replace("\\","/") for path in folder.glob("*.json"))
        summary=json.loads((folder/"summary.json").read_text(encoding="utf-8"))
        declared.update(str((folder/"source"/filename).relative_to(root)).replace("\\","/")
                        for filename in summary["source_hashes"])
    inputs=sorted(declared)
    contract={"claim_id":"LFREE_PHASE1_FINITE_ARTIFACT_AUDIT",
        "mathematics":{"assertion_tested":"Saved full witnesses satisfy exactly the directed equal-arm L property; saved candidate residual counts and source hashes agree",
            "coefficient_domain":"Exact integers; Fraction for medians of integer counts",
            "conventions":"Zero-based row/column, d>0, (r,c),(r+d,c),(r+d,c+d), nonwrapping, three colors",
            "inputs":inputs,"bounds":{"board_sizes":[16,17,20,21],"runs":a.runs,"colors":3},
            "non_claims":["No general performance improvement", "No new 21x21 witness unless present and checked", "No certified UNSAT", "No global novelty"]},
        "execution_artifacts":inputs,
        "software":[{"name":"Python","version":platform.python_version()}],
        "randomness":{"used":False,"generator":"none; deterministic audit of saved data","seed":None}}
    contract_path=root/"reports"/(a.run_id+"-contract.json")
    contract_path.write_text(json.dumps(contract,indent=2),encoding="utf-8")
    command=[sys.executable,"-X","utf8",str(a.audit_skill/"scripts/run_experiment.py"),
             "--root",str(root),"--contract",str(contract_path),"--output","reports/"+a.run_id,
             "--timeout","30","--max-output-bytes","1048576"]
    for filename in inputs:
        command.extend(["--input",filename])
    target="reports/"+a.run_id+"/verification.json"
    command.extend(["--result",target,"--",sys.executable,"-X","utf8","evidence_audit.py",
                    "--output",target,"--runs",*a.runs])
    subprocess.run(command,cwd=root,check=True)
    subprocess.run([sys.executable,"-X","utf8",str(a.audit_skill/"scripts/validate_manifest.py"),
                    str(root/"reports"/a.run_id/"manifest.json"),"--root",str(root)],cwd=root,check=True)


if __name__=="__main__":
    main()

"""Record a bounded, hashed independent audit of feedback experiment artifacts."""
import argparse
import json
from pathlib import Path
import platform
import subprocess
import sys


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit-skill",type=Path,required=True)
    p.add_argument("--run-id",default="feedback_audit01")
    p.add_argument("--runs",nargs="+",required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parent
    declared={"feedback_evidence_audit.py","verifier.py","run_feedback_audit.py"}
    for name in a.runs:
        folder=root/"results"/name
        declared.update(str(path.relative_to(root)).replace("\\","/") for path in folder.glob("*.json"))
        summary=json.loads((folder/"summary.json").read_text(encoding="utf-8"))
        declared.update(str((folder/"source"/filename).relative_to(root)).replace("\\","/")
                        for filename in summary["source_hashes"])
    inputs=sorted(declared)
    contract={"claim_id":"LFREE_CORE_FEEDBACK_FINITE_AUDIT",
        "mathematics":{"assertion_tested":"Saved candidate residuals and source hashes agree; every stored nonempty UNSAT assumption core is independently rechecked against a separately constructed unrestricted grid CNF",
            "coefficient_domain":"Exact integer colors and Boolean clauses",
            "conventions":"Zero-based row/column, d>0, (r,c),(r+d,c),(r+d,c+d), nonwrapping, three colors; fixed color labels",
            "inputs":inputs,"bounds":{"runs":a.runs,"colors":3},
            "non_claims":["No certified global UNSAT proof", "No general speedup", "No new 21x21 witness unless explicitly present and checked", "Core checks rely on a second SAT implementation; tiny cores also have separate enumeration tests"]},
        "execution_artifacts":inputs,
        "software":[{"name":"Python","version":platform.python_version()}],
        "randomness":{"used":False,"generator":"none; deterministic audit of saved artifacts","seed":None}}
    contract_path=root/"reports"/(a.run_id+"-contract.json")
    contract_path.write_text(json.dumps(contract,indent=2),encoding="utf-8")
    command=[sys.executable,"-X","utf8",str(a.audit_skill/"scripts/run_experiment.py"),
             "--root",str(root),"--contract",str(contract_path),"--output","reports/"+a.run_id,
             "--timeout","60","--max-output-bytes","1048576"]
    for filename in inputs:
        command.extend(["--input",filename])
    target="reports/"+a.run_id+"/verification.json"
    command.extend(["--result",target,"--",sys.executable,"-X","utf8","feedback_evidence_audit.py",
                    "--output",target,"--runs",*a.runs])
    subprocess.run(command,cwd=root,check=True)
    subprocess.run([sys.executable,"-X","utf8",str(a.audit_skill/"scripts/validate_manifest.py"),
                    str(root/"reports"/a.run_id/"manifest.json"),"--root",str(root)],cwd=root,check=True)


if __name__=="__main__":
    main()

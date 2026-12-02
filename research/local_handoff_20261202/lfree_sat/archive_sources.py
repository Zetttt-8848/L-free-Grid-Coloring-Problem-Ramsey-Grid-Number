"""Pin each completed run's declared code/data without replacing old snapshots."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil


def main():
    p=argparse.ArgumentParser()
    p.add_argument("runs",nargs="+")
    args=p.parse_args()
    root=Path(__file__).resolve().parent
    for name in args.runs:
        folder=root/"results"/name
        summary=json.loads((folder/"summary.json").read_text(encoding="utf-8"))
        checks={}
        for filename,expected in summary["source_hashes"].items():
            relative=Path(filename)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("only project-relative declared inputs may be archived")
            output=folder/"source"/relative
            if output.exists():
                actual=hashlib.sha256(output.read_bytes()).hexdigest()
            else:
                source=root/relative
                actual=hashlib.sha256(source.read_bytes()).hexdigest()
                if actual==expected:
                    output.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(source,output)
            checks[filename]=actual==expected
            if not checks[filename]:
                raise RuntimeError(f"Cannot archive mismatched source {filename} for {name}")
        (folder/"source_verification.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
        print(name, "PASS", len(checks))


if __name__=="__main__":
    main()

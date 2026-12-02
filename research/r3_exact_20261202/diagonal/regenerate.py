"""Restore the exact archived proof traces from the small deterministic plan."""
import hashlib
import json
import lzma
from pathlib import Path
from discover import refute
HERE = Path(__file__).resolve().parent

def main():
    plan = json.loads(lzma.decompress((HERE/'core-plan.json.xz').read_bytes()))
    for entry in plan['cores']:
        steps = refute(set(entry['fixed']), record=True)
        if steps is None:
            raise ValueError('Failed to reconstruct rigidity proof')
        entry['steps'] = steps
    raw = (json.dumps(plan, separators=(',', ':'))+'\n').encode()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != 'b0584cddcb15a70c72ec2d8bdb53a34c2954a2e817d8f7fc525fb45d18211dbb':
        raise ValueError('Regenerated proof hash mismatch: '+digest)
    out = lzma.compress(raw, check=lzma.CHECK_CRC64, preset=3)
    (HERE/'discovery.json.xz').write_bytes(out)
    print(digest, len(plan['cores']))
if __name__ == '__main__':
    main()

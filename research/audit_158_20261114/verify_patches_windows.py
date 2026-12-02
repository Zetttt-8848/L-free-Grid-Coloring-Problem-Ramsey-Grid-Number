"""Replay the seven square-extension proofs used by the side-158 certificate.

Flush the Windows C runtimes before reading python-sat's proof file; otherwise
get_proof() can return a truncated trace. This does not change proof contents.
"""
import ctypes
import json
import lzma
import sys
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'boundary_certificates_20261115'))
import verify_square_patches as v

original = Solver.get_proof
def flushed(self, *args, **kwargs):
    if sys.platform == 'win32':
        ctypes.CDLL('ucrtbase').fflush(None)
        ctypes.CDLL('msvcrt').fflush(None)
    return original(self, *args, **kwargs)
Solver.get_proof = flushed

catalog = json.loads(lzma.decompress((v.HERE/'triangle_grid_catalogs.json.xz').read_bytes()))
words = sorted({q for w in catalog['13/11'] for q in v.orientations(13, w.encode())})
assert len(words) == 126
cache = HERE/'patch_proofs'
cache.mkdir(exist_ok=True)
for p in v.PATCHES[:2]:
    for start in range(0, len(words), p.group):
        v.verify_group(Path(sys.argv[1]).resolve(), p, words[start:start+p.group],
                       cache/f'{p.side}_{start}.rup.xz')
        print(f'PASS side={p.side} offset=({p.x},{p.y}) start={start}', flush=True)
print('All seven groups passed. Catalog completeness is not established by this replay.')

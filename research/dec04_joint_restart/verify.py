"""Reconstruct the jointly optimized prices and replay the signed 137-square certificate."""
from hashlib import sha256
from pathlib import Path
import json
import lzma
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent


def module(path, pinned, larger_prices=False):
    raw = path.read_bytes().replace(b"\r\n",b"\n")
    assert sha256(raw).hexdigest() == pinned
    text = raw.decode()
    if larger_prices:
        # This package's denominator is twice PR 43's. Exact integers up
        # to 2048 have the same mathematical meaning after its unit rescaling.
        assert text.count("p <= 1024") == 2
        text = text.replace("p <= 1024","p <= 2048")
    env = dict(__file__=str(path),__name__=path.parent.name)
    exec(compile(text,str(path),"exec"),env)
    return env


def unpack(path,digest=None):
    data = path.read_bytes()
    if digest:
        assert sha256(data).hexdigest() == digest
    return json.loads(lzma.decompress(data))


def main(root):
    joint = module(SOURCE/"dec04_joint_pricing/verify.py",
                   "eda73a628d0c8d2f4620f8b63e60b4e93a4d79a8156a5d30918d338232d83479",True)
    floors = module(SOURCE/"dec04_all_triangle_floors/verify.py",
                    "a12e7051940ad6082824a97241c1b230a2844c6ecc9a3fefad929d47fe238257")
    ten = module(SOURCE/"dec04_t10_profiles/verify.py",
                 "f5d0f2d937e7d949da160a0e31f6e174255ef2efa595031e185d9c834b06a055")
    witness = unpack(HERE/"certificate.json.xz")
    J, a = joint["lower"](root,witness)
    f = unpack(SOURCE/"dec04_all_triangle_floors/witness.json.xz",
               "3e5f78759230fbe85e9ef9455acd81aa78704f1c55a8c148d6865b33d610da55")
    rows = floors["validated_rows"](f,floors["upstream_floors"](root))
    for (m,d,x,y),(r,p) in rows.items():
        J += r*p
        a[list(floors["placement_indices"](m,d,x,y))] += p
    t = unpack(SOURCE/"dec04_t10_profiles/prices.json.xz",
               "84d0906050711c4f4d121390fa57dbffbf8873a705872d271af7049edf4e3c68")
    one,two = json.loads((SOURCE/"dec04_t10_profiles/supports.json").read_text())
    singles = np.array([i for i,j,count in one])
    pairs = np.array([[i,j] for i,j,count in two])
    for d,x,y,b,values in t["rows"]:
        w = np.zeros(120,np.int64)
        for i,p in values:
            w[i] = p
        assert ten["loss_floor"](w,singles,pairs) == b
        a[ten["local_indices"](d,x,y)] += w
        J += b
    U,C,D,local,charges = joint["upper"](root,witness,a)
    gain = joint["ten_cell_gain"](witness["packing"],a,charges)
    V = U-gain
    assert (J,U,gain)==(139736783758748,145555715692060,24397246043)
    if len(sys.argv)>2:
        np.savez(sys.argv[2],res=a,charges=charges)
    print(json.dumps(dict(denominator=128,lower=J,separate_upper=U,cap_cost=C,
                          clique_credit=D,corner_maxima=local,packed=len(witness["packing"]),
                          packing_gain=gain,upper=V,margin=J-V),indent=2))


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())

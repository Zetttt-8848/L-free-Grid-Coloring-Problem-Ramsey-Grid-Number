"""Verify the support-sensitive T10 inequalities, the host cover, and the final T5 packing."""
from pathlib import Path
from hashlib import sha256
import importlib.util
import json
import lzma
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
N = 137
END = np.cumsum([0]+[(N-h)**2 for h in range(1,N)])


def loss_floor(weights, singles, pairs):
    return min(int(weights[singles].min()), int(weights[pairs].sum(axis=1).min()),
               int(np.partition(weights,2)[:3].sum()))


def local_indices(d,x,y):
    return np.array([END[h*d-1]+(x+u*d)*(N-h*d)+y+v*d
                     for u in range(9) for v in range(u+1) for h in range(1,9-u)])


def verify_cover(free,singles,pairs):
    total = 0
    for d in range(1,18):
        width = N-8*d
        x,y = np.indices((width,width))
        local = local_indices(d,x,y)
        assert local.shape == (120,width,width)
        values = free[local]
        feasible = values.sum(axis=0)>=3
        for i in singles:
            feasible |= values[i]
        for i,j in pairs:
            feasible |= values[i] & values[j]
        assert feasible.all(), d
        total += width**2
    return total


def main(prices):
    data = np.load(prices)
    a,q = data["res"],data["charges"]
    assert a.dtype == q.dtype == np.int64
    for field, expected in ((a,"00617cff90c2088aac39d2cf377ed70eab265c5427769bd1ee13c662f64e7f91"),
                            (q,"bc3addeebb9b7fa91e4b61515eae6390cfa61f27414057960bdbf390aa014b0e")):
        assert sha256(field.astype("<i8").tobytes()).hexdigest() == expected
    cert = json.loads(lzma.decompress((HERE/"prices.json.xz").read_bytes()))
    one,two = json.loads((HERE/"supports.json").read_text())
    singles = np.array([i for i,j,count in one])
    pairs = np.array([[i,j] for i,j,count in two])
    assert len(singles)==6 and len(pairs)==315
    slack = np.maximum(q.max(axis=0)-a,0)
    free = slack==0
    extra = cert["cover"]
    assert len(extra)==len(set(extra)) and all(0<=k<len(free) and not free[k] for k in extra)
    free[extra]=True
    ceiling = int(slack[extra].sum())
    triangles = verify_cover(free,singles,pairs)
    paid = np.zeros_like(a)
    gain = 0
    for d,x,y,b,prices in cert["rows"]:
        assert all(type(v) is int for v in (d,x,y,b))
        assert d>0 and min(x,y)>=0 and max(x,y)+8*d<N and b>0
        weights = np.zeros(120,np.int64)
        for i,v in prices:
            assert type(i) is int and type(v) is int and 0<=i<120 and weights[i]==0 and v>0
            weights[i]=v
        assert loss_floor(weights,singles,pairs)==b
        paid[local_indices(d,x,y)] += weights
        gain += b
    assert np.all(paid<=slack) and ceiling==261890146977 and gain==260350799447
    path = HERE.parent/"dec04_joint_pricing"/"verify.py"
    content = path.read_bytes().replace(b"\r\n",b"\n")
    assert sha256(content).hexdigest()=="eda73a628d0c8d2f4620f8b63e60b4e93a4d79a8156a5d30918d338232d83479"
    spec = importlib.util.spec_from_file_location("literal_replay",path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    a = a+paid
    t5 = module.ten_cell_gain(cert["t5"],a,q)
    assert t5==23736860651
    J,V = 139784629549793+gain,146023567855975-t5
    if len(sys.argv)>2:
        np.savez(sys.argv[2],res=a,charges=q)
    print(json.dumps(dict(placements=triangles,priced_copies=len(cert["rows"]),
                          profit=gain,artificial_paid_corners=len(extra),ceiling=ceiling,
                          ten_cell_copies=len(cert["t5"]),ten_cell_gain=t5,denominator=128,
                          lower=J,upper=V,margin=J-V),indent=2))


if __name__=="__main__":
    main(sys.argv[1])

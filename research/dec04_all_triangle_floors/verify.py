"""Exact primal/dual replay for every side-137 cardinality floor of orders 10 to 40."""
from collections import Counter
from hashlib import sha256
import importlib.util
import json
import lzma
from pathlib import Path
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
N = 137
END = np.cumsum([0] + [(N-h)**2 for h in range(1, N)])
PIN = "8b4c34836e1f2087612fc4ca3eb8412d1629965cb35a5c50737c3e3407c0e59c"


def upstream_floors(root):
    src = root / "research/r3_exact_20261202/upper/consumer"
    sys.path.insert(0, str(src))
    from transfer import UP, inject, square_transfer
    source = (UP / "verify.py").read_bytes()
    assert sha256(source).hexdigest() == PIN
    code = source.decode()
    # Execute the archived provenance, catalog, packing and ambient patch checks.
    # Return their callable count constraint before global placement accumulation.
    code = inject(code, '    for rule in cert["rules"]:', '''    return placement_constraint
    for rule in cert["rules"]:''')
    env = dict(__file__=str(UP / "verify.py"), __name__="placement_floors")
    exec(compile(code, str(UP / "verify.py"), "exec"), env)
    cert = square_transfer(env["read_json"](UP / "certificate.json.xz"), N)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "input.json"
        path.write_text(json.dumps(cert))
        return env["verify_certificate"](path)


def histogram(field, m, d):
    span = m-2
    width = N-d*span
    counts = np.zeros((width, width), dtype=np.int32)
    # Add explicit local (u,v,h) corner placements to every host origin.
    # This implementation has no discovery-side prefix sums or recurrence.
    for h in range(1, span+1):
        side = N-d*h
        plane = field[END[d*h-1]:END[d*h]].reshape((side, side))
        for u in range(span+1-h):
            for v in range(u+1):
                counts += plane[d*u:d*u+width, d*v:d*v+width]
    return counts


def placement_indices(m, d, x, y):
    for u in range(m-1):
        for v in range(u+1):
            for k in range(1, m-1-u):
                h = d*k
                yield int(END[h-1]) + (x+d*u)*(N-h) + y+d*v


def validated_rows(w, floor):
    rows = {}
    for m, d, x, y, r, p in w["row_prices"]["prices"]:
        assert all(type(k) is int for k in (m,d,x,y,r,p))
        assert 10 <= m <= 40 and d > 0 and min(x,y) >= 0
        assert max(x,y)+d*(m-2) < N and p > 0
        assert r == floor(m,d,x,y)[0] and (m,d,x,y) not in rows
        rows[m,d,x,y] = r,p
    return rows


def all_bounds(field, floor):
    total, counts = 0, Counter()
    for m in range(10,41):
        for d in range(1,1+(N-1)//(m-2)):
            span = d*(m-2)
            width = N-span
            if m <= 13:
                # Compute all orientations individually, including surviving
                # profile intersections at near-boundary coordinates.
                bounds = np.fromiter((floor(m,d,x,y)[0] for x in range(width)
                                      for y in range(width)), np.int32).reshape((width,width))
            else:
                # At these orders the upstream formula tests only whether one
                # diagonal seven-step continuation fits the host.
                generic = floor(m,d,width-1,0)[0]
                interior = floor(m,d,0,0)[0]
                x,y = np.ogrid[:width,:width]
                clear = (np.minimum(x,y) >= 7*d) | (np.maximum(x,y) < width-7*d)
                bounds = np.where(clear,interior,generic)
            actual = histogram(field,m,d)
            assert np.all(actual >= 4*bounds), (m,d)
            counts[m] += int(bounds.size)
            total += int(bounds.size)
    return total, dict(counts)


def run(root, snapshot):
    lower = 69554919023858
    upper = 73007711960894
    w = json.loads(lzma.decompress((HERE/"witness.json.xz").read_bytes()))
    with np.load(snapshot) as q:
        a,q = q["res"],q["charges"]
    assert a.shape == (847756,) and q.shape == (3,847756)
    assert a.dtype == q.dtype == np.int64
    assert sha256(a.astype("<i8").tobytes()).hexdigest() == "9d6d25f652e17908a22c61713f34c34e6d79924449745539dc79b642e6915272"
    assert sha256(q.astype("<i8").tobytes()).hexdigest() == "8be8233277f09030b4550259379fb63ab9fc74edfde9d9fae453a1e3d5d744dd"
    floor = upstream_floors(root)
    rows = validated_rows(w,floor)
    assert w["row_prices"]["s"] == 2
    assert w["rainbow_fractions"]["s"] == 4
    z = q.max(axis=0)
    field = (4*(a >= z)).astype(np.int32)
    paid = set()
    for e,t in w["rainbow_fractions"]["nz"]:
        assert type(e) is int and type(t) is int and 0 <= e < len(a)
        assert e not in paid and field[e] == 0 and 1 <= t <= 4
        field[e] = t
        paid.add(e)
    total, counts = all_bounds(field,floor)
    assert total == 1126823
    primal = int(np.maximum(z-a,0) @ field.astype(np.int64))
    load = np.zeros_like(a)
    lower_gain = 0
    for (m,d,x,y),(r,p) in rows.items():
        ids = list(placement_indices(m,d,x,y))
        assert len(ids) == m*(m-1)*(m-2)//6
        load[ids] += p
        lower_gain += r*p
    a2 = 2*a+load
    upper_cost = int((np.maximum(2*z,a2)-2*np.maximum(z,a)).sum())
    dual = lower_gain-upper_cost
    assert 2*dual == primal == 4*333323783945
    previous = HERE.parent/"dec04_joint_pricing"/"verify.py"
    raw = previous.read_bytes().replace(b"\r\n",b"\n")
    assert sha256(raw).hexdigest() == "eda73a628d0c8d2f4620f8b63e60b4e93a4d79a8156a5d30918d338232d83479"
    spec = importlib.util.spec_from_file_location("joint_replay",previous)
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    gain = replay.ten_cell_gain(w["packing"],a2,2*q)
    assert gain == 23780119161
    if len(sys.argv) == 4:
        np.savez(sys.argv[3],res=a2,charges=2*q)
    J = 2*lower+lower_gain
    V = 2*upper+upper_cost-gain
    print(json.dumps(dict(test_count=total,positive_row_prices=len(rows),paid_primal_entries=len(paid),
                          extra_lower=lower_gain,extra_upper=upper_cost,optimal_saving_over_64=dual//2,
                          ten_cell_copies=len(w["packing"]),ten_cell_saving=gain,denominator=128,
                          lower=J,upper=V,margin=J-V),indent=2))


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))

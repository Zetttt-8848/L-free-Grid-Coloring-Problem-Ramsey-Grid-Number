"""Verify an integer side-137 score from local catalogs and physical grid coordinates."""
from collections import Counter, defaultdict
from itertools import combinations, product, chain
from pathlib import Path
import gzip
import hashlib
import json
import lzma
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
SIDE = 137
PIN = "8b4c34836e1f2087612fc4ca3eb8412d1629965cb35a5c50737c3e3407c0e59c"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def lower(root, witness):
    src = root / "research/r3_exact_20261202/upper/consumer"
    sys.path.insert(0, str(src))
    from transfer import UP, inject, square_transfer
    code = (UP / "verify.py").read_bytes()
    assert digest(code) == PIN
    code = code.decode()
    # The inherited replay validates the local evidence, counts literal loads
    # and independently recomputes their antidiagonal orbit sums.
    for old, new in (
        ("            ck = (is_refl, er, surv_ids)",
         '            if rule.get("generic_profile"):\n                surv_ids = None\n            ck = (is_refl, er, surv_ids)'),
        ("            J_phys += fl1 + fl2", "            coeff = next(prices)\n            J_phys += coeff*(fl1+fl2)"),
        ("            J_orbit += 2 * fl1", "            J_orbit += 2*coeff*fl1"),
        ("                    w = wv[ci]", "                    w = coeff*wv[ci]"),
        ("                w = w_phys[ci]", "                w = coeff*w_phys[ci]"),
        ("    cap_phys = 0", "    return J_phys, J_orbit, host_I, orbit_sum\n    cap_phys = 0"),
    ):
        code = inject(code, old, new)
    env = dict(__file__=str(UP / "verify.py"), __name__="local_replay")
    exec(compile(code, str(UP / "verify.py"), "exec"), env)
    template = square_transfer(env["read_json"](UP / "certificate.json.xz"), SIDE)
    original = template["rules"]
    rows, multipliers = [], []
    prices = iter(witness["inherited"])
    assert len(witness["inherited"]) == 60367
    for rule in original:
        locations = []
        for xy in rule["translations_xy"]:
            p = next(prices)
            assert type(p) is int and 0 <= p <= 1024
            if p:
                locations.append(xy)
                multipliers.append(p)
        if locations:
            rows.append(dict(rule, translations_xy=locations))
    assert next(prices, None) is None
    by_orientation = defaultdict(list)
    for i, t, x, y, p in witness["extended"]:
        assert all(type(v) is int for v in (i, t, x, y, p))
        assert 0 <= i < len(original) and 0 <= t < 6 and 1 <= p <= 1024
        by_orientation[i, t].append((x, y, p))
    geometry = {}
    for (i, t), locations in sorted(by_orientation.items()):
        source = original[i]
        order = source["order"]
        if order not in geometry:
            geometry[order] = env["build_phys_geom"](order)
        _, _, key_id, _, permutations = geometry[order]
        w = source["weights"]
        if source["sym"]:
            w = [w[j] for j in key_id]
        rotated = [w[j] for j in permutations[t]]
        # Re-derive the oriented lower bound from physical catalog profiles and
        # directional rays. No supplied floor or placement incidence is used.
        rows.append(dict(source, weights=rotated, sym=False, generic_profile=True,
                         translations_xy=[[x, y] for x, y, p in locations]))
        multipliers.extend(p for x, y, p in locations)
    template["rules"] = rows
    env["prices"] = iter(multipliers)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "input.json"
        path.write_text(json.dumps(template))
        J, J2, host, orbit = env["verify_certificate"](path)
    assert next(env["prices"], None) is None and J == J2
    for h, plane in host.items():
        for x, row in enumerate(plane):
            for y, load in enumerate(row):
                a, b, c = x-y, y, SIDE-1-x-h
                assert load*(1 if b == c else 2) == orbit[h, a, min(b, c), max(b, c)]
    flat = np.concatenate([np.asarray(host[h], dtype=np.int64).ravel() for h in range(1, SIDE)])
    return J, flat


def upper(root, witness, residual):
    offsets = [0] + [sum((SIDE-j)**2 for j in range(1, h)) for h in range(1, SIDE)]
    cap_cost = 0
    for s, bx, by, m, price in witness["caps"]:
        assert all(type(z) is int for z in (s, bx, by, m, price))
        assert s >= 1 and m >= 3 and price > 0 and min(bx, by) >= 0
        assert max(bx, by) + s*(m-2) < SIDE
        cap_cost += price*(m*(m-1)//2-(m-1)+(m-1)//3)
        for step in range(1, m-1):
            h = s*step
            width = SIDE-h
            plane = residual[offsets[h]: offsets[h]+width**2].reshape((width, width))
            for t in range(m-1-step):
                plane[bx+s*t, by:by+s*t+1:s] -= price
    charges = np.zeros((3, residual.size), dtype=np.int64)
    path = root / "research/r3_exact_20261202/upper/consumer/line_cliques.jsonl.gz"
    assert digest(path.read_bytes()) == "dfe6d8578e3dc77b23d373b0c7526ca397b3e3b7007c1632d03bacf7c95bcf83"
    coupon_rows = []
    with gzip.open(path, "rt") as stream:
        for record, price in zip(stream, witness["clique"], strict=True):
            axis, line, vertices, _ = json.loads(record)
            if price:
                coupon_rows.append((axis, line, vertices, price))
    coupon_rows.extend(witness["extra_clique"])
    coupon_credit = 0
    for axis, line, vertices, price in coupon_rows:
        assert type(price) is int and price > 0 and axis in range(3)
        assert len(set(vertices)) == len(vertices) and all(0 <= v < SIDE for v in vertices)
        t, r = divmod(len(vertices), 3)
        coupon_credit += price*(3*t*(t-1)//2+r*t)
        for a, b in combinations(sorted(vertices), 2):
            h = b-a
            x, y = ((a, line), (line-h, a), (a, a-line))[axis]
            assert 0 <= min(x, y) and max(x, y) < SIDE-h
            charges[axis, offsets[h]+(SIDE-h)*x+y] += price
    local = int(np.maximum(charges.max(axis=0), residual).sum())
    return cap_cost-coupon_credit+local, cap_cost, coupon_credit, local, charges


def ten_cell_gain(chosen, residual, charges):
    scores = np.vstack([residual, charges])
    n=137
    ends=np.cumsum([0]+[(n-d)**2 for d in range(1,n)])
    def decode(idx):
        d=int(np.searchsorted(ends,idx,side='right'))
        x,y=divmod(idx-int(ends[d-1]),n-d)
        return ((x,y),(x+d,y),(x+d,y+d))
    # Normalize the first cell to color zero; all 6 palette permutations preserve channels.
    labels=np.array([(0,)+word for word in product(range(3),repeat=9)],np.int8)
    used=set();gain=0
    for row in chosen:
        assert len(set(row))==10 and used.isdisjoint(row)
        used.update(row)
        edges=[decode(v) for v in row]
        points=set(chain.from_iterable(edges))
        assert len(points)==10
        x0,y0=map(min,zip(*points));d=min(b[0]-a[0] for a,b,c in edges)
        assert points=={(x0+d*x,y0+d*y) for x in range(4) for y in range(x+1)}
        index={p:i for i,p in enumerate(sorted(points))}
        cost=np.zeros(len(labels),np.int64);ok=np.ones(len(labels),bool)
        for price,(a,b,c) in zip(row,edges):
            aa,bb,cc=(labels[:,index[p]] for p in (a,b,c))
            ok &= ~((aa==bb)&(aa==cc))
            channel=np.where(aa==bb,1,np.where(bb==cc,2,np.where(aa==cc,3,0)))
            cost+=scores[channel,price]
        assert ok.sum()==5772
        gain+=int(scores[:,row].max(axis=0).sum()-cost[ok].max())
    return gain


def main():
    w = json.loads(lzma.decompress((HERE / "certificate.json.xz").read_bytes()))
    want = json.loads((HERE / "score.json").read_text())
    root = Path(sys.argv[1]).resolve()
    J, loads = lower(root, w)
    load_hash = digest(loads.astype("<i8").tobytes())
    V, C, D, local, charges = upper(root, w, loads)
    assert (J, V, J-V) == (want["J"], want["V"], want["margin"])
    assert w["denominator"] == 64
    if len(sys.argv) == 3:
        np.savez(sys.argv[2], res=loads, charges=charges)
    gain = ten_cell_gain(w["ten_cell_packing"], loads, charges)
    assert gain == 11957430093
    print(json.dumps(dict(denominator=64, lower=J, separate_upper=V, separate_margin=J-V,
                          ten_cell_savings=gain, upper=V-gain, margin=J-V+gain, cap_cost=C,
                          coupon_credit=D, local_sum=local, load_sha256=load_hash,
                          active_inherited=sum(p>0 for p in w["inherited"]),
                          active_extended=len(w["extended"]), active_caps=len(w["caps"]),
                          cap_dilations=dict(Counter(c[0] for c in w["caps"])),
                          active_inherited_cliques=sum(p>0 for p in w["clique"]),
                          active_new_cliques=len(w["extra_clique"])), indent=2))


if __name__ == "__main__":
    main()

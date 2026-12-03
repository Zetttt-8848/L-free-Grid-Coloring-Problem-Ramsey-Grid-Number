"""Verify the seven repriced bands and the four-color side certificate."""
import argparse
from bisect import bisect_right
from fractions import Fraction
from functools import cache
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = "dedb95898bbe726843a68eb733fe8f0bc82c5399f3ea20085afdbd8f487c7c70"
SIDE = 21_947_731
MAX_LENGTH = 21_950_000
MIN_MARKS = 456_588
TIERS = [(39, 99), (32, 80), (28, 77), (26, 75), (20, 41)]
EXPECTED = {
    SIDE: 936525691682134438484918646616529826730468944,
    SIDE - 1: -46893032033700989088655322591050555285020240,
}

def require(ok, label):
    if not ok:
        raise ValueError(label)

def materialize_band(template, width, value, upper_cap, matrix, pi, alpha):
    """Rescale terminal intervals and calculate each new audit checksum."""
    band = {
        "B0": width, "B1": width, "P1": MAX_LENGTH, "K0": MIN_MARKS,
        "D": value, "samples": [],
    }
    # The archived independent audit uses the actual test scalar for D.
    inverse = (MAX_LENGTH + width * alpha - Fraction(value)) / (width * MIN_MARKS)
    for source_row in template["samples"]:
        i, reverse = source_row["row"], source_row["reverse"]
        row = {"row": i, "reverse": reverse, "bins": []}
        checksum = 0
        for item in source_row["bins"]:
            j = item["bin"]
            h = matrix[i][-1-j if reverse else j]
            bounds = []
            for arcs in item["duals"]:
                fixed = sum(m * upper_cap(width * (b-a+1)) for a,b,m in arcs if b < j)
                end = [(width * (j-a), m) for a,b,m in arcs if b == j]
                bounds.append((fixed, end))
            segments = []
            squared = 0
            denom = h.denominator * inverse.denominator * 20_971_520
            for left, right, ix in item["blocks"]:
                a = (left-1)*width // template["B0"] + 1
                b = right*width // template["B0"]
                if b < a:
                    continue
                segments.append([a,b,ix])
                fixed, end = bounds[ix]
                cost = fixed + sum(m * upper_cap(base+b-int(reverse)) for base,m in end)
                score = (h.numerator * inverse.denominator * 20_971_520
                         - h.denominator * inverse.numerator * cost)
                squared += (b-a+1) * max(0,score)**2
            checksum += (10**9 * pi[i] * Fraction(squared, denom**2)).__floor__()
            row["bins"].append({"bin": j, "blocks": segments, "duals": item["duals"]})
        row["variance_floor_nanos"] = checksum
        band["samples"].append(row)
    return band

def check(root):
    raw = (root/"certificate.json.xz").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == UPSTREAM, "inherited certificate SHA-256")
    # The capacities precede the large, unchanged outer DP proof in this pinned input.
    prefix = lzma.decompress(raw).split(b',"outer_tiers_2seg"',1)[0]
    data = json.loads(prefix+b"}")
    mod_spec = importlib.util.spec_from_file_location("pinned_r4", root/"verify.py")
    original = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(original)
    cert = json.loads((HERE/"certificate.json").read_text(encoding="ascii"))
    alpha = Fraction(data["window_table_excess"])
    den = int(data["window_denominator"])
    corr = list(map(int,data["window_correlations"]))
    g,h,pi = original.load_and_verify_window(root/"window_tables",
                    data["rational_window_inputs"], den, corr, alpha)
    spans = data["b_spans"]
    @cache
    def cap(u):
        if u <= 0:
            return 0
        require(u <= spans[-1], "binary span support")
        return min(original.old_cap(u,True), bisect_right(spans,u-1)-1)
    bands = []
    for j,(width,value) in enumerate(cert["bands"]):
        band = materialize_band(data["binary_bands"][37],width,value,cap,h,pi,alpha)
        band["band_id"] = j
        bands.append(band)
    original.verify_farkas_bands(bands,g,h,pi,alpha,cap,spans[-1])
    print("Verified seven repriced Farkas bands and interval-arc coverage.")
    rows = cert["rows"]
    require(len(rows)==570, "row count")
    original.audit_rows(rows,bands,data["inner_thresholds"],den,corr,alpha)
    print("Verified 570 binary capacity rows.")
    weights = original.correlations()
    for n,expected in EXPECTED.items():
        result = original.outer_multiscale(rows,n,weights,TIERS)
        require(result["margin"] == expected, "outer integer margin")
        print(n, json.dumps(result,sort_keys=True))
    require(EXPECTED[SIDE]>0, "strict contradiction")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, default=HERE.parent/"r4_mcf_minimax_20261126")
    check(parser.parse_args().upstream.resolve())

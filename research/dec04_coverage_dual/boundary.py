"""Exact boundary table and missing-coverage cost of a given pair of filters."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
SUBDIVISIONS = 4
FILTER_DEN = 1_000_000
G_DEN = 20 * 2**20
INVERSE_BOUND = F(502, 125)


def endpoint_cost(g, probability, coefficients, bin_width):
    """Construct each test row; outside the free bins its value is one."""
    count = len(coefficients)
    if not count or any(type(z) is not int for z in coefficients):
        raise ValueError("Invalid comparison filter")
    gd = G_DEN * SUBDIVISIONS
    hd = 2 * FILTER_DEN * gd
    norm_excess = F(0)
    coverage = [F(0)] * count
    for row, pi in zip(g, probability):
        weights = [z for z in row for _ in range(SUBDIVISIONS)]
        if sum(weights) != gd:
            raise ValueError("Incorrect mass")
        h = [sum(w * coefficients[s-i] for i, w in enumerate(weights[:s+1]))
             for s in range(count)]
        norm_excess += pi * F(sum(z*z - hd*hd for z in h), hd*hd)
        h.extend([hd] * len(weights))
        for j in range(count):
            mass = sum(w*z for w, z in zip(weights, h[j:]))
            coverage[j] += pi * F(mass, gd*hd)
    deficits = [max(0, 1-f) for f in coverage]
    # For physical spacing b, the coverage between adjacent samples is affine.
    # Convexity of the positive part gives the trapezoid upper bound. The
    # last sample at j=count has coverage one, hence its deficit is zero.
    loss = bin_width * sum(deficits) - F(bin_width-1, 2)*deficits[0]
    return bin_width*norm_excess, loss


def certify(inputs, filters, width, inverse):
    if width % SUBDIVISIONS:
        raise ValueError("Width must be divisible by the number of sub-bins")
    data = json.loads(Path(filters).read_text())
    raw = inputs["table_ascii"]
    def mat(name):
        return [[F(x) for x in row.split(",")] for row in raw[name].splitlines()]
    G = mat("G")
    pi, = mat("p")
    g = [[int(x*2**20) for x in row] for row in G]
    if any(F(i,2**20)!=x for row, ir in zip(G,g) for x,i in zip(row,ir)):
        raise ValueError("Non-dyadic coefficient")
    if len(data)!=2 or len(g)!=6 or len(pi)!=6 or sum(pi)!=1 or min(pi)<0:
        raise ValueError("Unexpected window dimensions")
    total_norm = F(200*width-1)
    total_loss = F(0)
    for direction, coefficients in zip([1,-1],data):
        norm, loss = endpoint_cost([row[::direction] for row in g], pi,
                                    coefficients, width//SUBDIVISIONS)
        total_norm += norm
        total_loss += loss
    return total_norm, total_loss, (total_norm + 2*inverse*total_loss)/width


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--upstream", type=Path, default=HERE.parent/"dec04_joint")
    cmd.add_argument("--pooled", action="store_true")
    args = cmd.parse_args()
    sys.path.insert(0, str(args.upstream))
    from golomb import read_inputs
    inverse = INVERSE_BOUND
    filename = "filters.json"
    if args.pooled:
        inverse *= F(637,1000)
        filename = "pooled_filters.json"
    norm, loss, value = certify(read_inputs(), HERE/filename, 1952, inverse)
    upper = -(-value*100000//1)
    print(f"width=1952 norm_excess<={-(-norm*1000//1)}/1000 "
          f"coverage_loss<={-(-loss*1000//1)}/1000 beta<={upper}/100000")

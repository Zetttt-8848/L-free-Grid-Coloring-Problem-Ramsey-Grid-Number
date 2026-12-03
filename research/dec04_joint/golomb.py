"""Exact Golomb and window checker excerpted from the PR #20 package.

Source: research/r4_mcf_minimax_20261126/verify.py at
3679a030cb3858168945efd9d5b4569ebe37cb35. The table loader now reads
embedded ASCII bytes. The binary-source and outer DP stages are unnecessary.
"""
from bisect import bisect_right
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt
from pathlib import Path
import hashlib
import json
import lzma

G_DEN = 20_971_520
WIDTHS = (4, 8, 12, 18, 24, 35, 50, 70, 100, 140, 200, 280, 400, 600, 850, 1200, 1800)

def need(ok, msg):
    if not ok:
        raise ValueError(msg)


# ---------------------------------------------------------------------------
# 1. Window matrices, correlations, table excess, and 401 coverage alignments
# ---------------------------------------------------------------------------

def load_and_verify_window(ascii_tables, expected_hashes, den, r, alpha):
    need(len(r) == 200 and min(r) >= 0 and 2 * sum(r) - r[0] == den and alpha > 0, "window normalization")
    mats = {}
    for name, t in ascii_tables.items():
        need(hashlib.sha256(t.encode("ascii")).hexdigest() == expected_hashes[name+".txt"],"table checksum")
        mats[name] = [[F(v) for v in line.split(",")] for line in t.splitlines()]
    G, H, (pi,) = mats["G"], mats["H"], mats["p"]
    need(len(G) == len(H) == len(pi) == 6 and sum(pi) == 1 and all(x > 0 for x in pi), "row probabilities")

    m = 200
    need(all(row[m:2*m] == [1]*m for row in H),"constant middle of window tables")
    G_int = []
    for j in range(6):
        need(len(G[j]) == m and len(H[j]) == 3 * m and all(x >= 0 for x in G[j]) and all(x >= 0 for x in H[j]), "matrix dimensions")
        mass = sum(G[j])
        need(mass == 20, f"unexpected row mass {mass}")
        row_int = []
        for x in G[j]:
            xi = (x * 1_048_576).numerator
            need((x * 1_048_576).denominator == 1 and F(xi, G_DEN) == x / mass, "non-dyadic G entry")
            row_int.append(int(xi))
        G_int.append(row_int)

    for d in range(m):
        exp_corr = sum(pi[j] * sum(G[j][i] * G[j][i + d] for i in range(m - d)) / 400 for j in range(6))
        need(exp_corr == F(r[d], den), f"window correlation mismatch at shift {d}")
    exp_alpha = sum(pi[j] * sum(x * x for x in H[j]) for j in range(6)) - 2 * m
    need(exp_alpha == alpha, "window table_excess mismatch")

    for shift in range(2 * m + 1):
        cov = sum(pi[j] * sum(G[j][i] * H[j][shift + i] for i in range(m)) / 20 for j in range(6))
        need(cov >= 1, f"window coverage failed at alignment {shift}")

    return G_int, H, pi


# ---------------------------------------------------------------------------
# 2. First-principles Golomb seeds g_2..g_10, RUP seeds e_2..e_16, and spans
# ---------------------------------------------------------------------------

def verify_small_golomb_seeds(g_seeds):
    rulers = {
        1: [0],
        2: [0, 1],
        3: [0, 1, 3],
        4: [0, 1, 4, 6],
        5: [0, 1, 4, 9, 11],
        6: [0, 1, 4, 10, 12, 17],
        7: [0, 1, 4, 10, 18, 23, 25],
        8: [0, 1, 4, 9, 15, 22, 32, 34],
        9: [0, 1, 5, 12, 25, 27, 35, 41, 44],
        10: [0, 1, 6, 10, 23, 26, 34, 41, 53, 55],
    }
    g_ver = {1: 0}
    for k in range(2, 11):
        R = rulers[k]
        need(len(R) == k and R[0] == 0 and R == sorted(R), f"invalid Golomb witness k={k}")
        diffs = [R[j] - R[i] for i in range(k) for j in range(i + 1, k)]
        need(len(diffs) == len(set(diffs)), f"duplicate difference in Golomb witness k={k}")
        L_opt = R[-1]
        max_L = L_opt - 1

        def has_ruler(idx, last_pos, rev_marks, diffs_mask):
            if idx == k:
                return True
            rem = k - idx
            min_pos = max(last_pos + 1, g_ver.get(idx + 1, 0))
            max_pos = max_L - g_ver[rem]
            for x in range(min_pos, max_pos + 1):
                d_bits = rev_marks >> (max_L - x)
                if d_bits & diffs_mask:
                    continue
                if has_ruler(idx + 1, x, rev_marks | (1 << (max_L - x)), diffs_mask | d_bits):
                    return True
            return False

        need(not has_ruler(1, 0, 1 << max_L, 0), f"smaller Golomb ruler exists for k={k}")
        g_ver[k] = L_opt

    for k_s, v in g_seeds.items():
        need(g_ver[int(k_s)] == v, f"Golomb seed mismatch at k={k_s}")
    return g_ver


def audit_golomb_spans(g_ver, gol_wit_c, limit):
    need(len(gol_wit_c) == limit + 1 and gol_wit_c[:2] == [0, 0], "bad gol_wit_c length")
    gol = [0, 0]
    ep_cache = [0]
    run_sum = 0
    for k in range(2, limit + 1):
        bound = max(gol[k - 1] + 1, g_ver.get(k, 0))
        c = gol_wit_c[k]
        need(type(c) is int and 0 <= c < k, f"bad Golomb witness rank at k={k}")
        if c > 0:
            while len(ep_cache) <= c:
                idx = len(ep_cache)
                run_sum += gol[idx]
                ep_cache.append(ep_cache[-1] + run_sum)
            H_val = c * k - c * (c + 1) // 2
            num = H_val * (H_val + 1) + 4 * ep_cache[c]
            cand = (num + c * (c + 1) - 1) // (c * (c + 1))
            if cand > bound:
                bound = cand
        gol.append(bound)
    return gol


@lru_cache(None)
def old_cap(n, binary):
    if n <= 0:
        return 0
    cap = n if binary else (1 + isqrt(8 * n - 7)) // 2
    gamma = 2 * old_cap(n, False) if binary else 1
    for w in WIDTHS:
        a = n + w - 1
        cap = min(cap, (a + isqrt(a * a + 4 * w * a * gamma * (w - 1))) // (2 * w))
    return cap


def verify_farkas_bands(bands, G_int, H, pi, alpha, cap_fn, max_span_covered):
    for idx_b, band in enumerate(bands):
        need(band["band_id"] == idx_b, "band_id sequence mismatch")
        B0, B1, P1, K0 = band["B0"], band["B1"], band["P1"], band["K0"]
        D_star = F(band["D"])
        need(1 <= B0 <= B1 and K0 >= 1 and D_star > 0, "invalid band bounds")
        need(200 * B1 <= max_span_covered, "band span exceeds recursive span table")
        need(F(P1) + B0 * alpha - D_star > 0, "non-positive denominator in test scalar lambda*")

        lam_inv = (F(P1) + B1 * alpha - D_star) / (K0 * B0)
        samples = band["samples"]
        need(len(samples) == 12, "expected 12 oriented window rows")
        seen_rows = set()
        total_nanos = 0

        for entry in samples:
            r_idx = entry["row"]
            rev = bool(entry["reverse"])
            need(0 <= r_idx < 6 and (r_idx, rev) not in seen_rows, "duplicate row sample")
            seen_rows.add((r_idx, rev))

            row_nanos = 0
            seen_bins = set()
            for b_entry in entry["bins"]:
                j = b_entry["bin"]
                need(type(j) is int and 0 <= j < 200 and j not in seen_bins, "invalid or duplicate bin")
                seen_bins.add(j)
                target = H[r_idx][-1 - j] if rev else H[r_idx][j]
                g_req = [G_int[r_idx][199 - r] if rev else G_int[r_idx][r] for r in range(j + 1)]

                const_ub = []
                bnd_arcs = []
                for mults in b_entry["duals"]:
                    cov = [0] * (j + 1)
                    cub = 0
                    barcs = []
                    for a, b, y_int in mults:
                        need(type(a) is int and type(b) is int and type(y_int) is int and 0 <= a <= b <= j and y_int > 0, "bad Farkas dual arc")
                        for r_pos in range(a, b + 1):
                            cov[r_pos] += y_int
                        if b < j:
                            cub += y_int * cap_fn((b - a + 1) * B1)
                        else:
                            barcs.append(((j - a) * B1, y_int))
                    for r_pos in range(j + 1):
                        need(cov[r_pos] >= g_req[r_pos], f"Farkas dual under-covers pos {r_pos} on band {idx_b}")
                    const_ub.append(cub)
                    bnd_arcs.append(barcs)

                tn, td = target.numerator, target.denominator
                ln, ld = lam_inv.numerator, lam_inv.denominator
                m_den = td * ld * G_DEN
                a_int = tn * ld * G_DEN
                b_int = td * ln
                bin_num_sq = 0
                prev_kr = 0
                for kl, kr, d_idx in b_entry["blocks"]:
                    need(type(kl) is int and type(kr) is int and type(d_idx) is int, "non-int block entry")
                    need(prev_kr < kl <= kr <= B0 and 0 <= d_idx < len(const_ub), "invalid k block")
                    prev_kr = kr
                    span_part = (kr - 1) if rev else kr
                    ub_num = const_ub[d_idx] + sum(y_int * cap_fn(base_sp + span_part) for base_sp, y_int in bnd_arcs[d_idx])
                    sf_num = a_int - b_int * ub_num
                    if sf_num > 0:
                        bin_num_sq += (kr - kl + 1) * (sf_num * sf_num)
                row_nanos += (F(bin_num_sq, m_den * m_den) * pi[r_idx] * 10**9).__floor__()

            need(row_nanos == entry["variance_floor_nanos"], f"row nanos mismatch on band {idx_b}")
            total_nanos += row_nanos

        need(F(total_nanos, 10**9) >= D_star, f"band {idx_b} verified discrepancy below claimed D*")


def verify_inner_thresholds(lengths, wit_B_band, inner_bands, den, r, alpha):
    need(len(lengths) == 201 and len(wit_B_band) == 201, "bad inner threshold count")
    need(all(type(a) is int and a < b for a, b in zip(lengths, lengths[1:])), "inner threshold monotonicity")
    for idx, k in enumerate(range(4600, 4801)):
        length = lengths[idx]
        B, b_id = wit_B_band[idx]
        band = inner_bands[b_id]
        D_inn = F(band["D"])
        p = length - 1
        c = F((k - 1) * r[0], den)
        need(band["B0"] <= B <= band["B1"] and D_inn < p <= band["P1"] and k >= band["K0"] and p - 1 >= 400 * B, f"inner domain fail at k={k}")
        need(k * k > (p + B * alpha - D_inn) * (1 + c / B), f"inner threshold inequality failed at k={k}")



def verify_inputs(d):
    den=int(d["window_denominator"])
    r=list(map(int,d["window_correlations"]))
    alpha=F(d["window_table_excess"])
    g,H,pi=load_and_verify_window(d["table_ascii"],d["rational_window_inputs"],den,r,alpha)
    base=verify_small_golomb_seeds(d["gol_seeds"])
    spans=audit_golomb_spans(base,d["gol_wit_c"],d["gol_limit"])
    def cap(u):
        return 0 if u<=0 else min(old_cap(u,False),bisect_right(spans,u-1)-1)
    verify_farkas_bands(d["inner_bands"],g,H,pi,alpha,cap,spans[-1])
    verify_inner_thresholds(d["inner_thresholds"],d["inner_witness_B_band"],d["inner_bands"],den,r,alpha)
    return [[F(v,1048576) for v in row] for row in g],H,pi

def read_inputs():
    raw=Path(__file__).with_name("inputs.json.xz").read_bytes()
    need(hashlib.sha256(raw).hexdigest()=="bfd9dc3ed6a083c10723ef8b0a02087fb4ccfebe76d165137a305dc1a810f6bb","packed input hash")
    return json.loads(lzma.decompress(raw))

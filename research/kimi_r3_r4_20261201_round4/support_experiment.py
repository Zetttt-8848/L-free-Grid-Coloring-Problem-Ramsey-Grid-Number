#!/usr/bin/env python3
"""Bounded support-first experiment for the round-4 equality predicate.

The support model contains rainbow positions only. A fixed-support color model
is attempted for at most the first support returned by the solver. No UNSAT is
promoted to a mathematical exclusion without a checked proof, which this
experiment does not generate.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import itertools
import json
import platform
import sys
import threading
import time
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195


N = 14
PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[1]
RESULTS = PACKAGE / "results"
W0_SOURCE = ROOT / "research/boundary_certificates_20261115/triangle_literal_examples.json"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def cells() -> list[tuple[int, int]]:
    return [(x, y) for x in range(1, N) for y in range(x)]


def corners() -> list[tuple[tuple[int, int], ...]]:
    return [
        ((x, y), (x + d, y), (x + d, y + d))
        for x in range(1, N)
        for y in range(x)
        for d in range(1, N - x)
    ]


def gaps(corner: tuple[tuple[int, int], ...]) -> tuple[int, int, int]:
    (x, y), (right_x, right_y), (top_x, top_y) = corner
    d = right_x - x
    require(right_y == y and top_x == right_x and top_y == y + d, "invalid L")
    return x - y - 1, y, 13 - x - d


def margins(order: int) -> list[tuple[int, int, int]]:
    total = N - order
    return [
        (a, b, total - a - b)
        for a in range(total + 1)
        for b in range(total + 1 - a)
    ]


def literal_copy_corners(order: int, margin: tuple[int, int, int]) -> set[tuple]:
    a, b, _ = margin
    result = set()
    for x in range(1, order):
        for y in range(x):
            for d in range(1, order - x):
                result.add((
                    (x + a + b, y + b),
                    (x + d + a + b, y + b),
                    (x + d + a + b, y + d + b),
                ))
    return result


def color_var(cell_index: int, color: int) -> int:
    return 3 * cell_index + color + 1


def one_hot_clauses(cell_count: int) -> list[list[int]]:
    result = []
    for p in range(cell_count):
        variables = [color_var(p, c) for c in range(3)]
        result.append(variables)
        result.extend([[-a, -b] for a, b in itertools.combinations(variables, 2)])
    return result


def prescribed_corner_clauses(
    corner: tuple[tuple[int, int], ...],
    index: dict[tuple[int, int], int],
    rainbow: bool,
) -> list[list[int]]:
    result = []
    for c in range(3):
        result.append([-color_var(index[p], c) for p in corner])
    if rainbow:
        for a, b in itertools.combinations(corner, 2):
            for c in range(3):
                result.append([-color_var(index[a], c), -color_var(index[b], c)])
    else:
        for assignment in itertools.permutations(range(3)):
            result.append([
                -color_var(index[p], c) for p, c in zip(corner, assignment)
            ])
    return result


def support_geometry() -> dict:
    corner_list = corners()
    require(len(cells()) == 91 and len(corner_list) == 364, "host census failed")
    gap_list = [gaps(corner) for corner in corner_list]
    multiplicities = [sum(g > 0 for g in gap) for gap in gap_list]
    require([multiplicities.count(j) for j in range(4)] == [1, 33, 165, 165], "multiplicity census failed")
    copy_groups = {}
    for order in (11, 12):
        for margin in margins(order):
            selected = {
                tuple(corner) for corner, gap in zip(corner_list, gap_list)
                if all(gap[i] >= margin[i] for i in range(3))
            }
            literal = literal_copy_corners(order, margin)
            require(selected == literal, f"margin/literal mismatch: {order}, {margin}")
            require(len(selected) == (165 if order == 11 else 220), "copy census failed")
            copy_groups[f"T{order}:{margin}"] = [
                i for i, corner in enumerate(corner_list) if corner in selected
            ]
    require(sum(key.startswith("T11") for key in copy_groups) == 10, "T11 count failed")
    require(sum(key.startswith("T12") for key in copy_groups) == 6, "T12 count failed")
    groups = {
        "n3": [i for i, m in enumerate(multiplicities) if m == 3],
        **{
            f"v{i}": [
                j for j, gap in enumerate(gap_list)
                if sum(g > 0 for g in gap) == 2 and gap[i] == 0
            ]
            for i in range(3)
        },
    }
    require(len(groups["n3"]) == 165, "central support population failed")
    require([len(groups[f"v{i}"]) for i in range(3)] == [55, 55, 55], "pair support population failed")
    return {
        "corners": corner_list,
        "gaps": gap_list,
        "multiplicities": multiplicities,
        "copy_groups": copy_groups,
        "groups": groups,
    }


def support_formula(geometry: dict) -> dict:
    clauses = []
    top_id = 364
    for i, multiplicity in enumerate(geometry["multiplicities"]):
        if multiplicity <= 1:
            clauses.append([-(i + 1)])
    exact_bounds = {"n3": 7, "v0": 3, "v1": 3, "v2": 3}
    for name, bound in exact_bounds.items():
        indices = geometry["groups"][name]
        card = CardEnc.equals(
            lits=[i + 1 for i in indices], bound=bound,
            top_id=top_id, encoding=EncType.seqcounter,
        )
        clauses += card.clauses
        top_id = card.nv
    for name, indices in geometry["copy_groups"].items():
        bound = 7 if name.startswith("T11") else 10
        card = CardEnc.atleast(
            lits=[i + 1 for i in indices], bound=bound,
            top_id=top_id, encoding=EncType.seqcounter,
        )
        clauses += card.clauses
        top_id = card.nv
    return {
        "clauses": clauses,
        "top_id": top_id,
        "exact_bounds": exact_bounds,
    }


def color_formula(
    geometry: dict,
    support: list[int],
    normalize: bool = True,
) -> dict:
    cell_list = cells()
    index = {p: i for i, p in enumerate(cell_list)}
    clauses = one_hot_clauses(len(cell_list))
    selected = set(support)
    for i, corner in enumerate(geometry["corners"]):
        clauses += prescribed_corner_clauses(corner, index, i in selected)
    normalization = None
    if normalize:
        require(selected, "cannot normalize an empty support")
        first = geometry["corners"][min(selected)]
        for c, p in enumerate(first):
            clauses.append([color_var(index[p], c)])
        normalization = {
            "corner_index": min(selected),
            "corner": first,
            "ordered_colors": [0, 1, 2],
        }
    return {"clauses": clauses, "top_id": 273, "normalization": normalization}


def word_support(word: str, geometry: dict) -> list[int]:
    require(len(word) == 91 and set(word) <= set("012"), "invalid archived word")
    color = dict(zip(cells(), word))
    result = []
    for i, corner in enumerate(geometry["corners"]):
        values = [color[p] for p in corner]
        require(len(set(values)) > 1, f"archived word is not proper at L {i}")
        if len(set(values)) == 3:
            result.append(i)
    return result


def normalize_on_first_rainbow(word: str, corner: tuple) -> str:
    color = dict(zip(cells(), word))
    permutation = {color[p]: str(i) for i, p in enumerate(corner)}
    require(len(permutation) == 3, "normalization corner is not rainbow")
    return "".join(permutation[c] for c in word)


def decode_word(model: list[int]) -> str:
    positive = set(model)
    result = []
    for p in range(91):
        selected = [c for c in range(3) if color_var(p, c) in positive]
        require(len(selected) == 1, f"invalid color model at cell {p}")
        result.append(str(selected[0]))
    return "".join(result)


def support_metrics(support: list[int], geometry: dict) -> dict:
    selected = set(support)
    require(len(selected) == len(support), "duplicate support index")
    require(all(0 <= i < 364 for i in selected), "support index out of range")
    groups = {
        name: sum(i in selected for i in indices)
        for name, indices in geometry["groups"].items()
    }
    multiplicities = {
        f"n{j}": sum(
            i in selected and m == j
            for i, m in enumerate(geometry["multiplicities"])
        )
        for j in range(4)
    }
    copies = {
        name: sum(i in selected for i in indices)
        for name, indices in geometry["copy_groups"].items()
    }
    facet_counts = [
        sum(i in selected and geometry["gaps"][i][side] > 0 for i in range(364))
        for side in range(3)
    ]
    alpha = [sum(g >= 2 for g in gap) for gap in geometry["gaps"]]
    beta = [sum(g >= 3 for g in gap) for gap in geometry["gaps"]]
    A = sum(alpha[i] for i in selected)
    B = sum(beta[i] for i in selected)
    A3 = sum(alpha[i] for i in selected if geometry["multiplicities"][i] == 3)
    A2 = A - A3
    equality = (
        multiplicities == {"n0": 0, "n1": 0, "n2": 9, "n3": 7}
        and groups == {"n3": 7, "v0": 3, "v1": 3, "v2": 3}
        and facet_counts == [13, 13, 13]
        and len(selected) == 16
    )
    floors = all(
        count >= (7 if name.startswith("T11") else 10)
        for name, count in copies.items()
    )
    aggregates = {"A": A, "B": B, "A2": A2, "A3": A3}
    aggregate_checks = {
        "A_at_least_30": A >= 30,
        "A_B_A3_at_least_63": A + B + A3 >= 63,
        "A3_at_least_12": A3 >= 12,
        "A2_at_least_9": A2 >= 9,
    }
    return {
        "support_size": len(selected),
        "multiplicities": multiplicities,
        "groups": groups,
        "facet_counts": facet_counts,
        "translated_copy_counts": copies,
        "equality_support": equality,
        "translated_floors_satisfied": floors,
        "aggregate_values": aggregates,
        "aggregate_checks": aggregate_checks,
    }


def cardinality_controls() -> int:
    checks = 0
    for bound in range(7):
        card = CardEnc.equals(
            lits=list(range(1, 7)), bound=bound,
            top_id=6, encoding=EncType.seqcounter,
        )
        with Cadical195(bootstrap_with=card.clauses) as solver:
            for bits in itertools.product((0, 1), repeat=6):
                assumptions = [i + 1 if bit else -(i + 1) for i, bit in enumerate(bits)]
                actual = bool(solver.solve(assumptions=assumptions))
                require(actual == (sum(bits) == bound), f"cardinality mismatch {bound} {bits}")
                checks += 1
    return checks


def local_color_controls() -> int:
    corner = ((1, 0), (2, 0), (2, 1))
    index = {p: i for i, p in enumerate(corner)}
    checks = 0
    for rainbow in (False, True):
        clauses = one_hot_clauses(3) + prescribed_corner_clauses(corner, index, rainbow)
        with Cadical195(bootstrap_with=clauses) as solver:
            for assignment in itertools.product(range(3), repeat=3):
                proper = len(set(assignment)) > 1
                expected = proper and ((len(set(assignment)) == 3) == rainbow)
                assumptions = [color_var(i, c) for i, c in enumerate(assignment)]
                require(bool(solver.solve(assumptions=assumptions)) == expected,
                        f"local color mismatch {rainbow} {assignment}")
                checks += 1
    return checks


def archived_controls(geometry: dict) -> dict:
    source_bytes = W0_SOURCE.read_bytes()
    original = "".join(json.loads(source_bytes)["14"])
    support = word_support(original, geometry)
    metrics = support_metrics(support, geometry)
    require(metrics["support_size"] == 17 and not metrics["equality_support"], "W0 support control failed")
    target = support_formula(geometry)
    support_assumptions = [i + 1 if i in set(support) else -(i + 1) for i in range(364)]
    with Cadical195(bootstrap_with=target["clauses"]) as solver:
        require(not solver.solve(assumptions=support_assumptions), "W0 satisfied equality support")
        require(not solver.solve(assumptions=[-(i + 1) for i in range(364)]), "empty support accepted")

    first_corner = geometry["corners"][support[0]]
    word = normalize_on_first_rainbow(original, first_corner)
    exact_color = color_formula(geometry, support)
    assumptions = [color_var(i, int(c)) for i, c in enumerate(word)]
    with Cadical195(bootstrap_with=exact_color["clauses"]) as solver:
        require(solver.solve(assumptions=assumptions), "W0 exact-support color control failed")
        require(decode_word(solver.get_model()) == word, "W0 decode failed")
        require(not solver.solve(assumptions=[color_var(i, 0) for i in range(91)]), "monochrome accepted")
    return {
        "source": str(W0_SOURCE.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "w0_support_size": len(support),
        "w0_equality_support": metrics["equality_support"],
        "w0_rejected_by_target_support": True,
        "empty_support_rejected": True,
        "w0_exact_support_color_model_accepted": True,
        "w0_decoding_exact": True,
        "monochrome_rejected": True,
    }


def run_controls() -> dict:
    geometry = support_geometry()
    result = {
        "schema": "lgrid-round4-support-controls-v1",
        "status": "PASS",
        "python_version": sys.version,
        "python_sat_version": importlib.metadata.version("python-sat"),
        "solver": "Cadical195",
        "cell_count": 91,
        "host_l_count": 364,
        "translated_T11_count": 10,
        "translated_T12_count": 6,
        "literal_margin_membership_checks": 16,
        "cardinality_checks": cardinality_controls(),
        "local_color_checks": local_color_controls(),
        "archived_controls": archived_controls(geometry),
        "target_witness_found": False,
        "note": "Controls validate the implementation only; they do not decide the target predicate.",
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "support_controls.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8", newline="\n",
    )
    return result


def timed_solve(clauses: list[list[int]], seconds: float) -> dict:
    require(seconds > 0, "no solver time remains")
    started = time.monotonic()
    solver = Cadical195(bootstrap_with=clauses, use_timer=True)
    timer = threading.Timer(seconds, solver.interrupt)
    timer.daemon = True
    try:
        timer.start()
        answer = solver.solve_limited(expect_interrupt=True)
        interrupted = not timer.is_alive()
        model = solver.get_model() if answer is True else None
        stats = solver.accum_stats()
        solver_seconds = solver.time()
    finally:
        timer.cancel()
        timer.join()
        solver.delete()
    return {
        "answer": answer,
        "model": model,
        "interrupted": interrupted,
        "stats": stats,
        "solver_seconds": solver_seconds,
        "wall_seconds": time.monotonic() - started,
    }


def public_stage(result: dict) -> dict:
    return {
        "solver_return": {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[result["answer"]],
        "interrupted": result["interrupted"],
        "wall_seconds": result["wall_seconds"],
        "solver_seconds": result["solver_seconds"],
        "stats": result["stats"],
    }


def run_target(seconds: int) -> dict:
    require(1 <= seconds <= 120, "the total target limit must be between 1 and 120 seconds")
    controls = run_controls()
    require(controls["status"] == "PASS", "controls failed")
    geometry = support_geometry()
    support_cnf = support_formula(geometry)
    target_started = time.monotonic()
    support_result = timed_solve(support_cnf["clauses"], float(seconds))
    support_elapsed = time.monotonic() - target_started
    support = None
    metrics = None
    color_result = None
    color_cnf = None
    word = None
    if support_result["answer"] is True:
        support = [i for i in range(364) if i + 1 in set(support_result["model"])]
        metrics = support_metrics(support, geometry)
        require(metrics["equality_support"], "solver support failed exact equality checks")
        require(metrics["translated_floors_satisfied"], "solver support failed translated floors")
        require(all(metrics["aggregate_checks"].values()), "aggregate cross-check failed")
        remaining = seconds - support_elapsed
        if remaining > 0.001:
            color_cnf = color_formula(geometry, support)
            color_result = timed_solve(color_cnf["clauses"], remaining)
            if color_result["answer"] is True:
                word = decode_word(color_result["model"])
                require(word_support(word, geometry) == support, "color model changed the support")
    if support_result["answer"] is False:
        status = "UNVERIFIED_SUPPORT_SOLVER_UNSAT"
        predicate = "UNDECIDED_WITHOUT_CHECKED_PROOF"
    elif support_result["answer"] is None:
        status = "UNKNOWN_SUPPORT_INTERRUPTED"
        predicate = "UNDECIDED"
    elif color_result is None:
        status = "SAT_SUPPORT_CANDIDATE_COLOR_NOT_RUN"
        predicate = "UNDECIDED_NO_COLOR_SEARCH"
    elif color_result["answer"] is True:
        status = "SAT_COLORING_CANDIDATE_UNVERIFIED"
        predicate = "WITNESS_PENDING_INDEPENDENT_CHECK"
    elif color_result["answer"] is False:
        status = "UNVERIFIED_FIXED_SUPPORT_SOLVER_UNSAT"
        predicate = "UNDECIDED_OTHER_SUPPORTS_NOT_TESTED"
    else:
        status = "UNKNOWN_FIXED_SUPPORT_COLOR_INTERRUPTED"
        predicate = "UNDECIDED"
    result = {
        "schema": "lgrid-round4-support-experiment-v1",
        "status": status,
        "equality_predicate_status": predicate,
        "solver": "Cadical195",
        "python_version": sys.version,
        "python_sat_version": importlib.metadata.version("python-sat"),
        "platform": platform.platform(),
        "combined_target_wall_limit_seconds": seconds,
        "combined_target_wall_seconds": time.monotonic() - target_started,
        "support_stage": {
            **public_stage(support_result),
            "variable_count": support_cnf["top_id"],
            "clause_count": len(support_cnf["clauses"]),
            "exact_bounds": support_cnf["exact_bounds"],
            "formula_sha256": hashlib.sha256(json.dumps(
                support_cnf["clauses"], separators=(",", ":")
            ).encode("ascii")).hexdigest(),
        },
        "support_candidate": support,
        "support_metrics": metrics,
        "color_stage": None if color_result is None else {
            **public_stage(color_result),
            "variable_count": color_cnf["top_id"],
            "clause_count": len(color_cnf["clauses"]),
            "normalization": color_cnf["normalization"],
            "formula_sha256": hashlib.sha256(json.dumps(
                color_cnf["clauses"], separators=(",", ":")
            ).encode("ascii")).hexdigest(),
        },
        "candidate_word": word,
        "proof_trace_recorded": False,
        "proof_trace_independently_checked": False,
        "controls_file": "results/support_controls.json",
        "scope": "One equality-type support and at most one fixed-support color model; not all supports, not all T14 parents, and not a full square.",
        "nonclaim": "Any UNSAT is unverified without a checked proof; one fixed-support outcome does not decide other supports. UNKNOWN is undecided.",
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "equality_experiment.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8", newline="\n",
    )
    if support is not None:
        (RESULTS / "support_candidate.json").write_text(
            json.dumps({
                "schema": "lgrid-round4-support-candidate-v1",
                "selected_l_indices": support,
                "candidate_only_not_a_coloring": True,
            }, indent=2, sort_keys=True) + "\n",
            encoding="utf-8", newline="\n",
        )
    if word is not None:
        (RESULTS / "equality_witness.json").write_text(
            json.dumps({"word": word}, indent=2, sort_keys=True) + "\n",
            encoding="utf-8", newline="\n",
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", help="run the preregistered bounded target")
    parser.add_argument("--seconds", type=int, default=120)
    args = parser.parse_args()
    result = run_target(args.seconds) if args.run else run_controls()
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

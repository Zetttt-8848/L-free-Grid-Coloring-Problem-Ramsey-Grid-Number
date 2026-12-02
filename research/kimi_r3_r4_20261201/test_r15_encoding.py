#!/usr/bin/env python3
"""Exhaustive semantic regressions for the budgeted rainbow CNF encoder."""

import itertools
import json
from pathlib import Path

from r15_experiment import Formula, physical_counts, triangle

HERE = Path(__file__).resolve().parent


def need(condition, message):
    if not condition:
        raise ValueError(message)


def satisfies(formula, assignment):
    need(set(assignment) == set(range(1, formula.nv + 1)), "incomplete assignment")
    return all(any(assignment[abs(lit)] == (lit > 0) for lit in clause) for clause in formula.clauses)


def bare_three_cell_formula(branch="none"):
    formula = Formula.__new__(Formula)
    formula.clauses = []
    formula.nv = 0
    formula.branch = branch
    formula.color = [[formula.new_var() for _ in range(3)] for _ in range(3)]
    formula.extreme = (0, 1, 2)
    formula.add_color_constraints()
    formula.add_extreme_branch()
    return formula


def word_assignment(formula, word):
    assignment = {}
    for variables, color in zip(formula.color, word):
        for c, variable in enumerate(variables):
            assignment[variable] = c == color
    return assignment


def indicator_truth_table():
    formula = bare_three_cell_formula()
    q = formula.new_var()
    formula.add_rainbow_semantics((0, 1, 2), q)
    accepted = 0
    cases = 0
    for word in itertools.product(range(3), repeat=3):
        for q_value in (False, True):
            assignment = word_assignment(formula, word)
            assignment[q] = q_value
            proper = len(set(word)) > 1
            rainbow = len(set(word)) == 3
            expected = proper and q_value == rainbow
            observed = satisfies(formula, assignment)
            need(observed == expected, f"indicator mismatch at {word}, q={q_value}")
            accepted += int(observed)
            cases += 1
    need((cases, accepted) == (54, 24), "unexpected indicator truth-table totals")
    return {"cases": cases, "accepted_assignments": accepted}


def counter_truth_tables():
    records = []
    for k in (-1, 0, 2):
        formula = Formula.__new__(Formula)
        formula.clauses = []
        formula.nv = 4
        formula.counter = {}
        flags = [1, 2, 3, 4]
        formula.add_full_counter(flags, k)
        auxiliary = list(formula.counter.values())
        accepted_words = 0
        for bits in itertools.product((False, True), repeat=4):
            models = []
            for aux_bits in itertools.product((False, True), repeat=len(auxiliary)):
                assignment = dict(zip(flags + auxiliary, bits + aux_bits))
                if satisfies(formula, assignment):
                    models.append(assignment)
            expected_sat = 0 <= sum(bits) <= k
            need(len(models) == int(expected_sat), f"counter coverage mismatch at k={k}, flags={bits}")
            if models:
                accepted_words += 1
                for (i, j), variable in formula.counter.items():
                    expected = sum(bits[:i]) >= j
                    need(models[0][variable] == expected, f"counter value mismatch at k={k}, {(i, j)}")
        records.append({"budget": k, "assignments_enumerated": 2 ** (4 + len(auxiliary)), "accepted_flag_words": accepted_words})
    return records


def branch_coverage():
    accepted = {}
    for branch in ("bichromatic", "rainbow"):
        formula = bare_three_cell_formula(branch)
        words = {
            word
            for word in itertools.product(range(3), repeat=3)
            if satisfies(formula, word_assignment(formula, word))
        }
        accepted[branch] = sorted(words)
    need(len(accepted["bichromatic"]) == 6, "bichromatic branch does not contain all six two-color words")
    need(accepted["rainbow"] == [(0, 1, 2)], "rainbow normalization mismatch")
    accepted_sets = {branch: set(words) for branch, words in accepted.items()}
    proper_words = [word for word in itertools.product(range(3), repeat=3) if len(set(word)) > 1]
    for word in proper_words:
        covering_branches = []
        for branch, branch_words in accepted_sets.items():
            if any(tuple(perm[c] for c in word) in branch_words for perm in itertools.permutations(range(3))):
                covering_branches.append(branch)
        expected_branch = "bichromatic" if len(set(word)) == 2 else "rainbow"
        need(covering_branches == [expected_branch], f"palette coverage mismatch at {word}: {covering_branches}")
    return {
        "proper_extreme_words": len(proper_words),
        "palette_permutations_per_word": 6,
        "accepted_words": {branch: [list(word) for word in words] for branch, words in accepted.items()},
    }


def assignment_from_colors(formula, colors):
    proper, rainbows = physical_counts(formula.n, colors)
    rainbow_set = set(rainbows)
    assignment = {}
    for variables, color in zip(formula.color, colors):
        for c, variable in enumerate(variables):
            assignment[variable] = c == color
    q_values = []
    for corners, q in zip(formula.ls, formula.q):
        value = corners in rainbow_set
        assignment[q] = value
        q_values.append(value)
    for (i, j), variable in formula.counter.items():
        assignment[variable] = sum(q_values[:i]) >= j
    return proper, len(rainbows), assignment


def witness_regressions():
    cells, _ = triangle(4)
    missing = (0, 0, 1, 1, 1, 0)
    positive = (0, 0, 1, 1, 1, 2)
    need(len(cells) == 6, "unexpected T4 cell count")

    formula = Formula(4, 0, "bichromatic")
    proper, count, assignment = assignment_from_colors(formula, missing)
    extreme_word = tuple(missing[v] for v in formula.extreme)
    need(proper and count == 0, "formerly omitted witness is not proper with zero rainbows")
    need(extreme_word == (0, 1, 0), "wrong omitted-branch regression witness")
    need(satisfies(formula, assignment), "bichromatic branch rejects the formerly omitted witness")

    zero = Formula(4, 0, "rainbow")
    one = Formula(4, 1, "rainbow")
    proper, count, zero_assignment = assignment_from_colors(zero, positive)
    _, _, one_assignment = assignment_from_colors(one, positive)
    need(proper and count == 1, "positive-budget witness does not have exactly one rainbow")
    need(not satisfies(zero, zero_assignment), "zero-budget formula accepts one-rainbow witness")
    need(satisfies(one, one_assignment), "one-budget formula rejects one-rainbow witness")
    return {
        "formerly_omitted_extreme_word": list(extreme_word),
        "formerly_omitted_witness_colors": list(missing),
        "one_rainbow_witness_colors": list(positive),
        "one_rainbow_witness_count": count,
        "zero_budget_rejects_one_rainbow": True,
        "one_budget_accepts_one_rainbow": True,
    }


def main():
    result = {
        "status": "PASS",
        "scope": "Exhaustive CNF assignment tests only; not an order-15 result",
        "indicator": indicator_truth_table(),
        "counters": counter_truth_tables(),
        "branch_coverage": branch_coverage(),
        "witness_regressions": witness_regressions(),
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    (HERE / "r15_results" / "encoding_regression_results.json").write_bytes(raw)
    print(raw.decode("utf-8"), end="")


if __name__ == "__main__":
    main()

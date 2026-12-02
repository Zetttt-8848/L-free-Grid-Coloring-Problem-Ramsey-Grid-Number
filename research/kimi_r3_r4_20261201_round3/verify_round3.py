#!/usr/bin/env python3
"""Independently reconstruct the three-witness census and all radius-two repairs."""

import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = HERE / "results"
LITERAL_PATH = ROOT / "research" / "boundary_certificates_20261115" / "triangle_literal_examples.json"
EXTENSION_PATH = ROOT / "research" / "weak_triangle_20261123" / "data" / "order14_extension_minima.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def geometry(n):
    cells = [(x, y) for x in range(1, n) for y in range(x)]
    coordinate_ls = [
        ((x, y), (x + d, y), (x + d, y + d))
        for x, y in cells
        for d in range(1, n - x)
    ]
    position = {cell: i for i, cell in enumerate(cells)}
    indexed_ls = [tuple(position[cell] for cell in corners) for corners in coordinate_ls]
    return cells, coordinate_ls, indexed_ls


def physical(colors, indexed_ls):
    rainbow = []
    for i, (a, b, c) in enumerate(indexed_ls):
        word = (colors[a], colors[b], colors[c])
        if word[0] == word[1] == word[2]:
            return None
        if len(set(word)) == 3:
            rainbow.append(i)
    return rainbow


def selected_words(examples, extension):
    words = [("W0", "".join(examples["14"]))]
    for label, source_order, cutoff in (("W1", 11, 5), ("W2", 12, 8)):
        matches = [
            entry["witness"] for entry in extension
            if entry["source_order"] == source_order
            and entry["cutoff"] == cutoff
            and entry["minimum"] == 17
        ]
        need(len(matches) == 1, f"cannot identify {label} in the extension archive")
        words.append((label, matches[0]))
    need(len({word for _, word in words}) == 3, "the selected sources are not distinct")
    all_extension_min17 = {entry["witness"] for entry in extension if entry["minimum"] == 17}
    need(set(all_extension_min17) == {words[1][1], words[2][1]}, "unexpected extension witness census")
    return words


def independent_relaxation():
    accepted = []
    refinable = 0
    for n0 in (0, 1):
        for n1, n2, n3 in itertools.product(range(17), repeat=3):
            total = n0 + n1 + n2 + n3
            if total > 16 or n1 + 2 * n2 + 3 * n3 < 39:
                continue
            need(n3 >= 39 - 2 * total + 2 * n0 + n1, "refined floor counterexample")
            accepted.append((total, n0, n1, n2, n3))
            found_split = False
            for u0 in range(n1 + 1):
                for u1 in range(n1 - u0 + 1):
                    u = (u0, u1, n1 - u0 - u1)
                    for v0 in range(n2 + 1):
                        for v1 in range(n2 - v0 + 1):
                            v = (v0, v1, n2 - v0 - v1)
                            if all(n3 + n2 - v[i] + u[i] >= 13 for i in range(3)):
                                found_split = True
                                break
                        if found_split:
                            break
                    if found_split:
                        break
                if found_split:
                    break
            need(found_split, "unrefinable projected count vector")
            refinable += 1
    need(len(accepted) == 76, "independent aggregate count mismatch")
    by_total = Counter(item[0] for item in accepted)
    equality = sorted(item for item in accepted if item[4] == 7)
    need(equality == [(16, 0, 0, 9, 7)], "independent equality-type mismatch")
    return {
        "scope": "Aggregate count projection with existential labelled facet refinements; not an enumeration of colorings",
        "accepted_integer_tuples": len(accepted),
        "accepted_tuples_by_total": {str(t): by_total[t] for t in sorted(by_total)},
        "accepted_tuples_with_individual_facet_refinement": refinable,
        "minimum_c_minus_39_plus_2t": min(item[4] - (39 - 2 * item[0]) for item in accepted),
        "minimum_refined_central_slack": min(item[4] - (39 - 2 * item[0] + 2 * item[1] + item[2]) for item in accepted),
        "minimum_central_count": min(item[4] for item in accepted),
        "central_count_7_equality_types": [list(item) for item in equality],
        "floors_for_totals_13_through_16": {"13": 13, "14": 11, "15": 9, "16": 7},
    }


def main():
    cells, coordinate_ls, indexed_ls = geometry(14)
    need((len(cells), len(coordinate_ls)) == (91, 364), "host geometry mismatch")
    facets = [set(), set(), set()]
    multiplicities = Counter()
    for i, ((x, y), second, third) in enumerate(coordinate_ls):
        d = second[0] - x
        need(second == (x + d, y) and third == (x + d, y + d) and d > 0, "orientation mismatch")
        gaps = (x - y - 1, y, 13 - x - d)
        multiplicity = 0
        for axis in range(3):
            if gaps[axis] > 0:
                facets[axis].add(i)
                multiplicity += 1
        multiplicities[multiplicity] += 1
    need([len(facet) for facet in facets] == [286, 286, 286], "facet cardinality mismatch")
    need([len(set(range(364)) - facet) for facet in facets] == [78, 78, 78], "facet exterior mismatch")
    central = facets[0] & facets[1] & facets[2]
    need(len(central) == 165, "central intersection mismatch")

    central_cells, central_coordinate_ls, _ = geometry(11)
    shifted_cells = [(x + 2, y + 1) for x, y in central_cells]
    shifted_ls = [
        tuple((x + 2, y + 1) for x, y in corners)
        for corners in central_coordinate_ls
    ]
    need(len(shifted_cells) == 55 and len(set(shifted_cells)) == 55, "central cell mismatch")
    need(len(shifted_ls) == 165 and len(set(shifted_ls)) == 165, "central L mismatch")
    need({coordinate_ls[i] for i in central} == set(shifted_ls), "central identity mismatch")
    need(all(cell in shifted_cells for corners in shifted_ls for cell in corners), "central L escapes central cells")

    literal_raw = LITERAL_PATH.read_bytes()
    extension_raw = EXTENSION_PATH.read_bytes()
    examples = json.loads(literal_raw)
    extension = json.loads(extension_raw)
    words = selected_words(examples, extension)

    cells13, _, indexed13 = geometry(13)
    original13 = [int(color) for color in "".join(examples["13"])]
    rainbow13 = physical(original13, indexed13)
    need(rainbow13 is not None and len(rainbow13) == 11, "T13 source mismatch")

    expected_census_records = []
    source_metrics = {}
    for label, word in words:
        need(len(word) == 91 and set(word) <= set("012"), f"invalid {label} word")
        original = [int(color) for color in word]
        rainbow = physical(original, indexed_ls)
        need(rainbow is not None and len(rainbow) == 17, f"{label} properness or total mismatch")
        chosen = set(rainbow)
        total = len(chosen)
        facet_counts = [len(chosen & facet) for facet in facets]
        central_count = len(chosen & central)
        membership = Counter(sum(i in facet for facet in facets) for i in chosen)
        pairwise = [len(chosen & facets[a] & facets[b]) for a, b in ((0, 1), (0, 2), (1, 2))]
        rhs = sum(facet_counts) - 2 * total + 2 * membership[0] + membership[1]
        need(central_count == rhs, f"{label} exact central identity failed")
        source_metrics[label] = {
            "word": word,
            "rainbow_count": total,
            "facet_rainbow_counts": facet_counts,
            "central_T11_rainbow_count": central_count,
            "rainbows_by_facet_multiplicity": {str(k): membership[k] for k in range(4)},
            "pairwise_intersection_counts": pairwise,
        }
        expected_census_records.append({
            "label": label,
            "word": word,
            "proper": True,
            "rainbow_count": total,
            "facet_rainbow_counts": facet_counts,
            "central_T11_rainbow_count": central_count,
            "noncentral_rainbow_count": total - central_count,
            "outside_facet_incidence": sum(total - count for count in facet_counts),
            "rainbows_by_facet_multiplicity": {str(k): membership[k] for k in range(4)},
            "pairwise_intersection_counts": pairwise,
            "facet_floor_13_satisfied": all(count >= 13 for count in facet_counts),
            "exact_central_identity_rhs": rhs,
        })

    _, _, indexed4 = geometry(4)
    need(physical([0] * 6, indexed4) is None, "all-zero negative control was not rejected")

    census_path = RESULTS / "intersection_census.json"
    census = load(census_path)
    need(census["status"] == "FINITE-CHECKED", "census status mismatch")
    expected_host = {
        "cells": 91,
        "directed_Ls": 364,
        "facet_L_counts": [286, 286, 286],
        "facet_external_L_counts": [78, 78, 78],
        "host_population_by_facet_multiplicity": {str(k): multiplicities[k] for k in range(4)},
        "central_T11": {
            "embedding": "(X,Y)->(X+2,Y+1)",
            "cells": 55,
            "directed_Ls": 165,
            "equals_triple_facet_L_set": True,
        },
    }
    need(census["host"] == expected_host, "saved host census mismatch")
    relaxation = independent_relaxation()
    need(census["integer_relaxation"] == relaxation, "saved integer relaxation mismatch")
    need(census["literal_T13"] == {"proper": True, "rainbow_count": 11}, "saved T13 record mismatch")
    need(census["literal_T14_witnesses"] == expected_census_records, "saved witness census mismatch")
    expected_source_hashes = {
        "triangle_literal_examples.json": hashlib.sha256(literal_raw).hexdigest(),
        "order14_extension_minima.json": hashlib.sha256(extension_raw).hexdigest(),
    }
    need(census["source_sha256"] == expected_source_hashes, "census source hashes mismatch")
    need(census["script_sha256"] == sha256(HERE / "intersection_census.py"), "census script hash mismatch")

    total_checked = 0
    total_proper = 0
    total_parent_occurrences = 0
    unique_parents = set()
    global_best_total = None
    global_best_record = None
    expected_source_records = []

    for label, word in words:
        original = [int(color) for color in word]
        checked = 0
        proper_count = 0
        parent_occurrences = 0
        histogram = Counter()
        best_total = None
        best_record = None

        def evaluate(colors):
            nonlocal checked, proper_count, parent_occurrences, best_total, best_record
            nonlocal total_checked, total_proper, total_parent_occurrences
            nonlocal global_best_total, global_best_record
            checked += 1
            total_checked += 1
            rainbow = physical(colors, indexed_ls)
            if rainbow is None:
                return
            proper_count += 1
            total_proper += 1
            total = len(rainbow)
            histogram[total] += 1
            chosen = set(rainbow)
            facet_counts = [len(chosen & facet) for facet in facets]
            central_count = len(chosen & central)
            if total <= 16:
                need(all(count >= 13 for count in facet_counts), "inherited facet-floor conflict")
                membership = Counter(sum(i in facet for facet in facets) for i in chosen)
                need(central_count >= 39 - 2 * total + 2 * membership[0] + membership[1], "refined central-floor conflict")
                parent_occurrences += 1
                total_parent_occurrences += 1
                unique_parents.add(tuple(colors))
            distance = sum(a != b for a, b in zip(colors, original))
            record = {
                "source_witness": label,
                "colors": list(colors),
                "hamming_distance_from_source": distance,
                "rainbow_count": total,
                "facet_rainbow_counts": facet_counts,
                "central_T11_rainbow_count": central_count,
            }
            if best_total is None or total < best_total:
                best_total = total
                best_record = record
            if global_best_total is None or total < global_best_total:
                global_best_total = total
                global_best_record = record

        evaluate(original)
        for i in range(91):
            for new_color in range(3):
                if new_color != original[i]:
                    candidate = list(original)
                    candidate[i] = new_color
                    evaluate(candidate)
        for i in range(91):
            for j in range(i + 1, 91):
                for first in range(3):
                    if first == original[i]:
                        continue
                    for second in range(3):
                        if second == original[j]:
                            continue
                        candidate = list(original)
                        candidate[i] = first
                        candidate[j] = second
                        evaluate(candidate)
        need(checked == 16563, f"{label} repair coverage mismatch")
        need(best_record is not None, f"{label} has no proper coloring")
        expected_source_records.append({
            "source_witness": label,
            "checked_evaluations": checked,
            "proper_evaluations": proper_count,
            "rainbow_histogram": {str(k): histogram[k] for k in sorted(histogram)},
            "minimum_rainbow_count": best_total,
            "parent_candidate_occurrences_at_most_16": parent_occurrences,
            "best_coloring": best_record,
        })

    need(total_checked == 49689, "three-neighborhood coverage mismatch")
    repair_path = RESULTS / "repair_results.json"
    repair = load(repair_path)
    expected_repair_status = "PARENT_CANDIDATE_FOUND" if unique_parents else "FINITE-CHECKED"
    need(repair["status"] == expected_repair_status, "repair status mismatch")
    need(repair["unrestricted_parent_status"] == ("CANDIDATE_REQUIRES_INDEPENDENT_CHECK" if unique_parents else "UNDECIDED"), "repair parent status mismatch")
    expected_enumeration = {
        "radius": 2,
        "source_neighborhoods": 3,
        "evaluations_per_neighborhood": 16563,
        "checked_evaluations": total_checked,
        "proper_evaluations": total_proper,
        "duplicates_across_neighborhoods": "Counted separately; no global distinctness claim",
    }
    need(repair["enumeration"] == expected_enumeration, "saved enumeration metadata mismatch")
    need(repair["minimum_rainbow_count_across_sources"] == global_best_total, "saved global minimum mismatch")
    need(repair["parent_candidate_occurrences_at_most_16"] == total_parent_occurrences, "saved parent occurrences mismatch")
    need(repair["unique_parent_candidates_at_most_16"] == len(unique_parents), "saved unique parent count mismatch")
    need(repair["best_coloring"] == global_best_record, "saved global best coloring mismatch")
    need(repair["per_source"] == expected_source_records, "saved per-source repair census mismatch")
    need(repair["source_sha256"] == expected_source_hashes, "repair source hashes mismatch")
    need(repair["script_sha256"] == sha256(HERE / "repair_radius2.py"), "repair script hash mismatch")

    witness_path = RESULTS / "radius2_parent_witness.json"
    if unique_parents:
        need(witness_path.is_file(), "parent witness is missing")
        witness = load(witness_path)
        need(repair["parent_witness"] == witness_path.name, "repair witness reference mismatch")
        need(witness["n"] == 14 and witness["budget"] == 16 and witness["facet_floor"] == 13, "witness budget mismatch")
        supplied_cells = [tuple(cell) for cell in witness["cells"]]
        need(supplied_cells == cells, "witness cell order mismatch")
        colors = witness["colors"]
        need(len(colors) == 91 and all(color in (0, 1, 2) for color in colors), "witness color word mismatch")
        rainbow = physical(colors, indexed_ls)
        need(rainbow is not None and len(rainbow) <= 16, "witness is not a proper parent")
        need(len(rainbow) == witness["rainbow_count"], "witness rainbow total mismatch")
        chosen = set(rainbow)
        facet_counts = [len(chosen & facet) for facet in facets]
        central_count = len(chosen & central)
        need(all(count >= 13 for count in facet_counts), "witness facet floor failed")
        membership = Counter(sum(i in facet for facet in facets) for i in chosen)
        need(central_count >= 39 - 2 * len(rainbow) + 2 * membership[0] + membership[1], "witness refined central floor failed")
        labels = ("a1_b0_c0", "a0_b1_c0", "a0_b0_c1")
        need(witness["facet_rainbow_counts"] == dict(zip(labels, facet_counts)), "witness facet counts mismatch")
        need(witness["central_T11_rainbow_count"] == central_count, "witness central count mismatch")
        need(witness["source_witness"] == global_best_record["source_witness"], "witness source mismatch")
        need(witness["hamming_distance_from_source_before_palette_normalization"] == global_best_record["hamming_distance_from_source"], "witness distance mismatch")
        forward = {}
        backward = {}
        for old, new in zip(global_best_record["colors"], colors):
            if old in forward:
                need(forward[old] == new, "witness is not a palette image")
            else:
                forward[old] = new
            if new in backward:
                need(backward[new] == old, "witness palette map is not injective")
            else:
                backward[new] = old
        need(len(forward) == 3 and len(backward) == 3, "witness palette map is not bijective")
        extreme = [colors[cells.index(cell)] for cell in ((1, 0), (13, 0), (13, 12))]
        if witness["branch"] == "rainbow":
            need(extreme == [0, 1, 2], "rainbow normalization mismatch")
        else:
            need(witness["branch"] == "bichromatic" and set(extreme) == {0, 1}, "bichromatic normalization mismatch")
        need(witness["cnf_sha256"] is None, "unexpected CNF claim in a finite-repair witness")
        parent_status = "FINITE-CHECKED"
        witness_hash = sha256(witness_path)
    else:
        need(not witness_path.exists(), "unexpected parent witness after failed repair")
        need(repair["parent_witness"] is None, "unexpected repair witness reference")
        parent_status = "UNDECIDED"
        witness_hash = None

    result = {
        "status": "PASS",
        "scope": "Independent coordinate reconstruction and complete recomputation of three radius-two neighborhoods; no global nonexistence or full-square claim",
        "central_T11_identity_checked": True,
        "integer_relaxation_checked": relaxation,
        "source_literals": source_metrics,
        "repair_recomputation": {
            "checked_evaluations": total_checked,
            "proper_evaluations": total_proper,
            "minimum_rainbow_count": global_best_total,
            "parent_candidate_occurrences_at_most_16": total_parent_occurrences,
            "unique_parent_candidates_at_most_16": len(unique_parents),
            "per_source": [
                {
                    "source_witness": row["source_witness"],
                    "checked_evaluations": row["checked_evaluations"],
                    "proper_evaluations": row["proper_evaluations"],
                    "minimum_rainbow_count": row["minimum_rainbow_count"],
                    "parent_candidate_occurrences_at_most_16": row["parent_candidate_occurrences_at_most_16"],
                }
                for row in expected_source_records
            ],
        },
        "unrestricted_parent_status": parent_status,
        "theorem_claim": "A checked parent would improve only the local T14 upper endpoint; no T15 or full-square consequence is automatic. Failed local repairs leave the unrestricted parent proposition undecided.",
        "negative_control": "All-zero T4 coloring contains a monochromatic L and is rejected",
        "input_sha256": {
            "triangle_literal_examples.json": expected_source_hashes["triangle_literal_examples.json"],
            "order14_extension_minima.json": expected_source_hashes["order14_extension_minima.json"],
            "intersection_census": sha256(census_path),
            "repair_results": sha256(repair_path),
            "radius2_parent_witness": witness_hash,
            "intersection_census_script": sha256(HERE / "intersection_census.py"),
            "repair_radius2_script": sha256(HERE / "repair_radius2.py"),
            "verifier": sha256(Path(__file__)),
        },
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    (RESULTS / "verification_results.json").write_bytes(raw)
    print(raw.decode("utf-8"), end="")


if __name__ == "__main__":
    main()

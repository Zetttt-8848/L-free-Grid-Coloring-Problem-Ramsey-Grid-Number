#!/usr/bin/env python3
"""Exhaustively test the radius-two repair neighborhood of the archived T14 witness."""

import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "research" / "boundary_certificates_20261115" / "triangle_literal_examples.json"
OUT = HERE / "results"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def geometry():
    cells = [(x, y) for x in range(1, 14) for y in range(x)]
    index = {cell: i for i, cell in enumerate(cells)}
    coordinate_ls = [
        ((x, y), (x + d, y), (x + d, y + d))
        for x, y in cells
        for d in range(1, 14 - x)
    ]
    indexed_ls = [tuple(index[cell] for cell in corners) for corners in coordinate_ls]
    facets = [set(), set(), set()]
    for i, ((x, y), second, third) in enumerate(coordinate_ls):
        d = second[0] - x
        need(second == (x + d, y) and third == (x + d, y + d), "orientation mismatch")
        gaps = (x - y - 1, y, 13 - x - d)
        for axis in range(3):
            if gaps[axis] > 0:
                facets[axis].add(i)
    return cells, indexed_ls, facets


def proper_rainbows(colors, indexed_ls):
    rainbows = []
    for i, (a, b, c) in enumerate(indexed_ls):
        ca, cb, cc = colors[a], colors[b], colors[c]
        if ca == cb == cc:
            return None
        if ca != cb and cb != cc and ca != cc:
            rainbows.append(i)
    return rainbows


def normalize_extreme(cells, colors):
    extreme = [(1, 0), (13, 0), (13, 12)]
    word = [colors[cells.index(cell)] for cell in extreme]
    need(len(set(word)) in (2, 3), "proper coloring has a monochromatic extreme L")
    mapping = {word[0]: 0, word[1]: 1}
    if len(set(word)) == 3:
        mapping[word[2]] = 2
        branch = "rainbow"
    else:
        branch = "bichromatic"
    unused_palette = [c for c in range(3) if c not in mapping.values()]
    for old in range(3):
        if old not in mapping:
            mapping[old] = unused_palette.pop()
    need(not unused_palette, "palette normalization is not bijective")
    return [mapping[color] for color in colors], branch


def main():
    cells, indexed_ls, facets = geometry()
    need((len(cells), len(indexed_ls)) == (91, 364), "T14 geometry mismatch")
    need(all(len(facet) == 286 for facet in facets), "facet geometry mismatch")
    central = facets[0] & facets[1] & facets[2]
    need(len(central) == 165, "central intersection cardinality mismatch")

    source_raw = SOURCE.read_bytes()
    extension_path = ROOT / "research" / "weak_triangle_20261123" / "data" / "order14_extension_minima.json"
    extension_raw = extension_path.read_bytes()
    examples = json.loads(source_raw)
    extension = json.loads(extension_raw)
    witness_words = [("W0", "".join(examples["14"]))]
    for entry in extension:
        if entry["minimum"] == 17 and all(entry["witness"] != word for _, word in witness_words):
            witness_words.append((f"W{len(witness_words)}", entry["witness"]))
    need(len(witness_words) == 3, "expected three distinct saved T14 17-rainbow words")
    OUT.mkdir(parents=True, exist_ok=True)

    total_checked = 0
    total_proper = 0
    total_parent_occurrences = 0
    unique_parents = set()
    global_best_total = None
    global_best_record = None
    parent_witness_path = None
    source_records = []

    def enumerate_word(label, word):
        nonlocal total_checked, total_proper, total_parent_occurrences
        nonlocal global_best_total, global_best_record, parent_witness_path
        original = [int(color) for color in word]
        original_rainbows = proper_rainbows(original, indexed_ls)
        need(original_rainbows is not None and len(original_rainbows) == 17, "source witness mismatch")
        checked = 0
        proper_count = 0
        parent_occurrences = 0
        histogram = Counter()
        best_total = None
        best_record = None

        def evaluate(colors):
            nonlocal checked, proper_count, parent_occurrences, best_total, best_record
            nonlocal total_checked, total_proper, total_parent_occurrences
            nonlocal global_best_total, global_best_record, parent_witness_path
            checked += 1
            total_checked += 1
            rainbows = proper_rainbows(colors, indexed_ls)
            if rainbows is None:
                return
            proper_count += 1
            total_proper += 1
            total = len(rainbows)
            histogram[total] += 1
            rainbow_set = set(rainbows)
            facet_counts = [len(rainbow_set & facet) for facet in facets]
            central_count = len(rainbow_set & central)
            if total <= 16:
                need(all(count >= 13 for count in facet_counts), "candidate conflicts with the inherited facet-floor theorem")
                need(central_count >= 39 - 2 * total, "candidate violates the central-floor inequality")
                parent_occurrences += 1
                total_parent_occurrences += 1
                unique_parents.add(tuple(colors))
            distance = sum(a != b for a, b in zip(colors, original))
            if best_total is None or total < best_total:
                best_total = total
                best_record = {
                    "source_witness": label,
                    "colors": list(colors),
                    "hamming_distance_from_source": distance,
                    "rainbow_count": total,
                    "facet_rainbow_counts": facet_counts,
                    "central_T11_rainbow_count": central_count,
                }
            if global_best_total is None or total < global_best_total:
                global_best_total = total
                global_best_record = {
                    "source_witness": label,
                    "colors": list(colors),
                    "hamming_distance_from_source": distance,
                    "rainbow_count": total,
                    "facet_rainbow_counts": facet_counts,
                    "central_T11_rainbow_count": central_count,
                }
                if total <= 16:
                    normalized, branch = normalize_extreme(cells, colors)
                    labels = ("a1_b0_c0", "a0_b1_c0", "a0_b0_c1")
                    witness = {
                        "n": 14,
                        "budget": 16,
                        "facet_floor": 13,
                        "branch": branch,
                        "cells": cells,
                        "colors": normalized,
                        "rainbow_count": total,
                        "facet_rainbow_counts": dict(zip(labels, facet_counts)),
                        "central_T11_rainbow_count": central_count,
                        "construction": "Best result in exhaustive radius-two repair of three archived 17-rainbow T14 colorings",
                        "source_witness": label,
                        "hamming_distance_from_source_before_palette_normalization": distance,
                        "cnf_sha256": None,
                    }
                    parent_witness_path = OUT / "radius2_parent_witness.json"
                    parent_witness_path.write_bytes((json.dumps(witness, indent=2) + "\n").encode("utf-8"))

        evaluate(original)
        for i in range(91):
            for color in range(3):
                if color != original[i]:
                    candidate = list(original)
                    candidate[i] = color
                    evaluate(candidate)
        for i in range(91):
            for j in range(i + 1, 91):
                for color_i in range(3):
                    if color_i == original[i]:
                        continue
                    for color_j in range(3):
                        if color_j != original[j]:
                            candidate = list(original)
                            candidate[i] = color_i
                            candidate[j] = color_j
                            evaluate(candidate)
        need(checked == 16563, "radius-two coverage mismatch")
        need(best_record is not None, "no proper coloring found")
        source_records.append({
            "source_witness": label,
            "checked_evaluations": checked,
            "proper_evaluations": proper_count,
            "rainbow_histogram": {str(k): histogram[k] for k in sorted(histogram)},
            "minimum_rainbow_count": best_total,
            "parent_candidate_occurrences_at_most_16": parent_occurrences,
            "best_coloring": best_record,
        })

    for label, word in witness_words:
        enumerate_word(label, word)
    need(total_checked == 3 * 16563, "three-neighborhood coverage mismatch")
    need(global_best_record is not None, "no proper coloring found")
    result = {
        "status": "PARENT_CANDIDATE_FOUND" if unique_parents else "FINITE-CHECKED",
        "scope": "Complete Hamming-radius-two neighborhoods of three archived T14 colorings; not a global minimum or nonexistence proof",
        "unrestricted_parent_status": "CANDIDATE_REQUIRES_INDEPENDENT_CHECK" if unique_parents else "UNDECIDED",
        "enumeration": {
            "radius": 2,
            "source_neighborhoods": 3,
            "evaluations_per_neighborhood": 16563,
            "checked_evaluations": total_checked,
            "proper_evaluations": total_proper,
            "duplicates_across_neighborhoods": "Counted separately; no global distinctness claim",
        },
        "minimum_rainbow_count_across_sources": global_best_total,
        "parent_candidate_occurrences_at_most_16": total_parent_occurrences,
        "unique_parent_candidates_at_most_16": len(unique_parents),
        "best_coloring": global_best_record,
        "per_source": source_records,
        "parent_witness": parent_witness_path.name if parent_witness_path else None,
        "source_sha256": {
            "triangle_literal_examples.json": hashlib.sha256(source_raw).hexdigest(),
            "order14_extension_minima.json": hashlib.sha256(extension_raw).hexdigest(),
        },
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "theorem_claim": "None without an independently checked parent witness; failed local repairs have no global consequence",
    }
    raw = (json.dumps(result, indent=2) + "\n").encode("utf-8")
    (OUT / "repair_results.json").write_bytes(raw)
    print(raw.decode("utf-8"), end="")


if __name__ == "__main__":
    main()

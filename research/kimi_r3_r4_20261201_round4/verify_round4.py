#!/usr/bin/env python3
"""Independent evidence reconciliation for round 4; never invokes a solver."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

from verify_coloring import check_word
from verify_fixed_support import verify_core
from verify_support import evaluate_support


PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[1]
RESULTS = PACKAGE / "results"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def load(name: str) -> dict:
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=RESULTS / "verification_results.json")
    args = parser.parse_args()

    experiment = load("equality_experiment.json")
    candidate = load("support_candidate.json")
    saved_support_check = load("support_verification.json")
    independent = evaluate_support(candidate["selected_l_indices"])
    require(independent == saved_support_check, "saved and recomputed support checks differ")
    require(independent["valid_equality_support_with_translated_floors"], "support is invalid")
    require(experiment["support_candidate"] == candidate["selected_l_indices"], "support arrays differ")

    core = verify_core(candidate["selected_l_indices"])
    saved_core = load("fixed_support_core.json")
    require(json.loads(json.dumps(core, sort_keys=True)) == saved_core,
            "saved and recomputed four-L core checks differ")
    require(core["status"] == "PROVED_FINITE_CORE", "fixed-support core proof failed")
    require(core["assignments_enumerated"] == 729, "incomplete core coverage")
    require(core["assignments_satisfying_first_three"] == 6, "core pattern count mismatch")
    require(core["assignments_satisfying_all_four"] == 0, "core completion exists")

    measured = experiment["support_metrics"]
    comparisons = {
        "support_size": measured["support_size"] == independent["t"],
        "multiplicities": measured["multiplicities"] == independent["counts"],
        "facet_counts": measured["facet_counts"] == independent["facet_counts"],
        "translated_copy_counts": measured["translated_copy_counts"] == independent["translated_copy_counts"],
        "aggregate_values": measured["aggregate_values"] == independent["aggregate_values"],
        "aggregate_checks": measured["aggregate_checks"] == independent["aggregate_checks"],
        "equality_support": measured["equality_support"] == independent["equality_support"],
        "translated_floors": measured["translated_floors_satisfied"] == independent["translated_floors_satisfied"],
        "pair_exclusion_counts": [measured["groups"][f"v{i}"] for i in range(3)] == independent["v"],
        "central_count": measured["groups"]["n3"] == independent["central_count"],
        "fixed_support_core": core["support_sha256"] == independent["support_sha256"],
    }
    require(all(comparisons.values()), f"production/independent mismatch: {comparisons}")

    for controls_name in ("control_checks.json", "support_controls.json", "support_checker_controls.json"):
        require(load(controls_name)["status"] == "PASS", f"controls failed: {controls_name}")

    witness_check = None
    if experiment["candidate_word"] is not None:
        witness_check = check_word(experiment["candidate_word"])
        require(witness_check["equality_predicate"], "full coloring witness failed independent check")
        require(independent["valid_equality_support_with_translated_floors"], "witness support mismatch")

    support_sat = experiment["support_stage"]["solver_return"] == "SAT"
    require(support_sat, "this evidence reconciler expected the recorded support model")
    require(not experiment["proof_trace_recorded"], "unexpected unchecked proof-trace field")
    require(not experiment["proof_trace_independently_checked"], "unexpected proof-check claim")
    require(experiment["combined_target_wall_seconds"] <= experiment["combined_target_wall_limit_seconds"],
            "target exceeded its preregistered limit")
    require(experiment["equality_predicate_status"].startswith("UNDECIDED"),
            "the one-support experiment must leave the full predicate undecided")

    evidence_files = [
        "control_checks.json",
        "support_controls.json",
        "support_checker_controls.json",
        "support_candidate.json",
        "support_verification.json",
        "fixed_support_core.json",
        "equality_experiment.json",
    ]
    result = {
        "schema": "lgrid-round4-verification-v1",
        "status": "PASS_SUPPORT_AND_FIXED_SUPPORT_CORE",
        "python_version": sys.version,
        "platform": platform.platform(),
        "solver_invoked_by_this_verifier": False,
        "independent_comparisons": comparisons,
        "support_indices_sha256": independent["support_sha256"],
        "host_ls_sha256": independent["host_ls_sha256"],
        "support_is_valid": True,
        "support_is_a_proper_coloring": False,
        "full_coloring_witness_found": witness_check is not None,
        "full_coloring_check": witness_check,
        "raw_fixed_support_solver_return": experiment["color_stage"]["solver_return"] if experiment["color_stage"] else None,
        "fixed_support_unsat_independently_proved": True,
        "fixed_support_infeasibility_method": "Four literal Ls on six cells; all 729 assignments checked, six satisfy the first three rainbows and zero satisfy all four prescriptions.",
        "fixed_support_core_indices": {"rainbow": [300, 301, 330], "bichromatic": [332]},
        "equality_predicate_status": "UNDECIDED_OTHER_SUPPORTS_NOT_TESTED",
        "unrestricted_T14_parent_status": "UNDECIDED",
        "T15_extension_status": "NOT_ACTIVATED_NO_PARENT",
        "new_Ramsey_bound": False,
        "R3_change": False,
        "R4_change": False,
        "scope": "One valid support is proved infeasible for a proper prescribed coloring by a four-L core; all other supports and the full equality type remain undecided.",
        "evidence_sha256": {
            name: sha256(RESULTS / name) for name in evidence_files
        },
        "source_sha256": {
            "ORDER14_EXTENSIONS.md": sha256(ROOT / "research/weak_triangle_20261123/ORDER14_EXTENSIONS.md"),
            "triangle_literal_examples.json": sha256(ROOT / "research/boundary_certificates_20261115/triangle_literal_examples.json"),
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

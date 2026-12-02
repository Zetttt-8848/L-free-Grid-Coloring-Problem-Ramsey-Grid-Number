"""Checkpoint log recovery contracts; no SAT solving or performance work."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmark import recover_checkpoint


RUN_ID = "unit-test-recovery"


def record(index):
    return {
        "round": index,
        "outcome": "BUDGET_EXHAUSTED",
        "stats_cumulative": {"conflicts": 10 * index, "decisions": 25 * index},
        "core_count": index,
        "frozen_count": 100 - index,
        "hitting_set_size": index,
    }


def envelope(index, *, run_id=RUN_ID):
    return {"run_id": run_id, "round": index, "record": record(index)}


def line(item):
    return json.dumps(item, separators=(",", ":")).encode("utf-8") + b"\n"


class CheckpointRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.output = Path(self.temporary.name) / "checkpoint.json"
        self.log = self.output.with_suffix(".trace.jsonl")

    def write_snapshot(self, completed=1):
        data = {
            "run_id": RUN_ID,
            "status": "RUNNING",
            "grid": None,
            "trace": [record(index) for index in range(1, completed + 1)],
            "stats_cumulative": {"conflicts": 10 * completed, "decisions": 25 * completed},
            "core_count": completed,
            "remaining_frozen": 100 - completed,
            "hitting_set_size": completed,
            "preserved_metadata": "test-input",
        }
        self.output.write_text(json.dumps(data), encoding="utf-8")
        return data

    def test_complete_jsonl_extends_old_snapshot_and_refreshes_counters(self):
        self.write_snapshot(completed=1)
        self.log.write_bytes(b"".join(line(envelope(index)) for index in range(1, 4)))
        original_snapshot = self.output.read_bytes()
        recovered = recover_checkpoint(self.output)
        self.assertEqual(recovered["trace"], [record(1), record(2), record(3)])
        self.assertEqual(recovered["completed_rounds_recovered"], 3)
        self.assertEqual(recovered["stats_cumulative"], record(3)["stats_cumulative"])
        self.assertEqual(recovered["core_count"], 3)
        self.assertEqual(recovered["remaining_frozen"], 97)
        self.assertEqual(recovered["hitting_set_size"], 3)
        self.assertEqual(recovered["preserved_metadata"], "test-input")
        self.assertEqual(recovered["status"], "RUNNING")
        self.assertIsNone(recovered["grid"])
        self.assertEqual(self.output.read_bytes(), original_snapshot)

    def test_unfinished_final_line_is_ignored(self):
        self.write_snapshot(completed=1)
        self.log.write_bytes(line(envelope(1)) + line(envelope(2)) + b'{"run_id":"unit-test')
        recovered = recover_checkpoint(self.output)
        self.assertEqual(recovered["trace"], [record(1), record(2)])
        self.assertEqual(recovered["completed_rounds_recovered"], 2)

    def test_conflicting_saved_prefix_is_rejected(self):
        self.write_snapshot(completed=1)
        changed = envelope(1)
        changed["record"]["stats_cumulative"]["conflicts"] = 999
        self.log.write_bytes(line(changed))
        with self.assertRaisesRegex(ValueError, "disagrees"):
            recover_checkpoint(self.output)

    def test_truncated_utf8_final_line_is_ignored(self):
        self.write_snapshot(completed=1)
        self.log.write_bytes(line(envelope(1)) + b'{"note":"\xe4\xb8')
        recovered = recover_checkpoint(self.output)
        self.assertEqual(recovered["trace"], [record(1)])

    def test_complete_final_json_without_newline_is_recovered(self):
        self.write_snapshot(completed=1)
        self.log.write_bytes(line(envelope(1)) + line(envelope(2)).rstrip(b"\n"))
        recovered = recover_checkpoint(self.output)
        self.assertEqual(recovered["trace"], [record(1), record(2)])

    def test_corrupt_middle_line_is_rejected(self):
        self.write_snapshot(completed=1)
        self.log.write_bytes(line(envelope(1)) + b'{"bad":\n' + line(envelope(3)))
        with self.assertRaisesRegex(ValueError, "Corrupt complete checkpoint log line"):
            recover_checkpoint(self.output)

    def test_corrupt_final_line_with_newline_is_rejected(self):
        self.write_snapshot(completed=1)
        self.log.write_bytes(line(envelope(1)) + b'{"bad":\n')
        with self.assertRaisesRegex(ValueError, "Corrupt complete checkpoint log line"):
            recover_checkpoint(self.output)

    def test_wrong_run_id_is_rejected_even_on_unterminated_final_line(self):
        self.write_snapshot(completed=1)
        wrong = envelope(2, run_id="a-different-run")
        self.log.write_bytes(line(envelope(1)) + line(wrong).rstrip(b"\n"))
        with self.assertRaisesRegex(ValueError, "run or sequence mismatch"):
            recover_checkpoint(self.output)

    def test_nonconsecutive_rounds_are_rejected(self):
        self.write_snapshot(completed=0)
        for sequence in ((2,), (1, 3), (1, 1), (1, 2, 4)):
            with self.subTest(sequence=sequence):
                self.log.write_bytes(b"".join(line(envelope(index)) for index in sequence))
                with self.assertRaisesRegex(ValueError, "run or sequence mismatch"):
                    recover_checkpoint(self.output)

    def test_inner_record_round_mismatch_is_rejected(self):
        self.write_snapshot(completed=1)
        wrong = envelope(2)
        wrong["record"]["round"] = 3
        self.log.write_bytes(line(envelope(1)) + line(wrong))
        with self.assertRaisesRegex(ValueError, "record index mismatch"):
            recover_checkpoint(self.output)

    def test_log_shorter_than_snapshot_is_rejected(self):
        self.write_snapshot(completed=2)
        for raw in (b"", line(envelope(1)), line(envelope(1)) + b'{"round":'):
            with self.subTest(raw=raw):
                self.log.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, "shorter than saved trace"):
                    recover_checkpoint(self.output)

    def test_no_log_returns_original_snapshot(self):
        original = self.write_snapshot(completed=2)
        self.assertEqual(recover_checkpoint(self.output), original)

    def test_round_log_cannot_supply_a_missing_sat_model_or_promote_status(self):
        self.write_snapshot(completed=1)
        final = copy.deepcopy(envelope(2))
        final["record"]["outcome"] = "SAT"
        self.log.write_bytes(line(envelope(1)) + line(final))
        recovered = recover_checkpoint(self.output)
        self.assertEqual(recovered["completed_rounds_recovered"], 2)
        self.assertEqual(recovered["status"], "RUNNING")
        self.assertIsNone(recovered["grid"])


if __name__ == "__main__":
    unittest.main()

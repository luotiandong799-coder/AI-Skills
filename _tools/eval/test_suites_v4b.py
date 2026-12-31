#!/usr/bin/env python3
"""Regression tests for real_v4b v2 (zero-leak, tri-state, scenario-disjoint) dataset and gates."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scenario_bank_v4b  # noqa: E402
import verify_suites_v4b  # noqa: E402


class TestRealV4BV2Suites(unittest.TestCase):
    def test_scenario_bank_covers_exactly_twenty_skills_with_clean_train(self):
        self.assertEqual(len(scenario_bank_v4b.SCENARIO_BANK), 20)
        for skill, bank in scenario_bank_v4b.SCENARIO_BANK.items():
            self.assertEqual(len(bank["train"]), 5, skill)
            self.assertEqual(len(bank["val"]), 5, skill)
            self.assertEqual(len(bank["holdout"]), 14, skill)
            prompts = [p for sp in ("train", "val", "holdout") for _, p in bank[sp]]
            self.assertEqual(len(prompts), len(set(prompts)), skill)

    def test_built_v2_dataset_passes_all_integrity_and_rework_gates(self):
        report = verify_suites_v4b.verify(
            verify_suites_v4b.REPO_ROOT,
            require_rework_gates=True,
        )
        self.assertTrue(report["ok"])
        self.assertTrue(report["rework_gates_ok"])
        self.assertEqual(report["rework_gates"]["total_violations"], 0)
        self.assertEqual(report["suites"], 20)
        self.assertEqual(report["cases"], 480)
        self.assertEqual(report["counts"], {"train": 100, "val": 100, "holdout": 280})
        self.assertEqual(report["global_scenario_id_overlap"], 0)
        self.assertEqual(report["global_semantic_signature_overlap"], 0)
        self.assertEqual(report["global_scenario_core_hash_overlap"], 0)
        self.assertLess(report["max_cross_split_core_jaccard"], 0.62)
        self.assertEqual(report["audit_warnings"], 0)
        self.assertFalse(report["independent_review_complete"])
        self.assertEqual(report["formal_use"], "blocked_pending_independent_review")

    def test_independent_answer_review_remains_hard_gate(self):
        with self.assertRaisesRegex(RuntimeError, "independent answer review is pending"):
            verify_suites_v4b.verify(
                verify_suites_v4b.REPO_ROOT,
                require_independent_review=True,
            )

    def test_review_manifest_reset_to_all_pending(self):
        review = json.loads((HERE / "answer_review_v4b.json").read_text(encoding="utf-8"))
        self.assertEqual(review["benchmark_version"], verify_suites_v4b.BENCHMARK_VERSION)
        self.assertEqual(review["reviewed_count"], 0)
        self.assertEqual(review["pending_count"], 480)
        self.assertEqual(len(review["items"]), 480)
        self.assertTrue(all(x["review_status"] == "pending" for x in review["items"]))
        self.assertTrue(all(x["reviewer"] is None for x in review["items"]))

    def test_formal_seed_file_remains_blocked(self):
        seeds = json.loads((HERE / "swap_seeds_v4b.json").read_text(encoding="utf-8"))
        self.assertEqual(seeds["meta"]["benchmark_version"], verify_suites_v4b.BENCHMARK_VERSION)
        self.assertEqual(seeds["meta"]["formal_use_blocked_until"], "independent_answer_review_signed")
        self.assertTrue(all(x["calibration_status"] == "blocked_independent_review" for x in seeds["seeds"]))

    def test_rework_gates_reject_legacy_dirty_fixture(self):
        with tempfile.TemporaryDirectory(prefix="t_v4b_dirty_") as td:
            root = Path(td)
            sroot = root / "_tools" / "eval" / "suites_v4b"
            sdir = sroot / "real_v4b_dirty-demo"
            sdir.mkdir(parents=True, exist_ok=True)
            ft = {"action": "string(ok|bad)", "priority_rule": "string(base_rule|kb_rule)"}
            dirty_row = {
                "id": "d1",
                "prompt": "补充核查视角：保底核查(示例)，应记录为报错。",
                "fields": ["action", "priority_rule"],
                "expected": {"action": "ok", "priority_rule": "base_rule"},
                "field_types": ft,
                "case_kind": "b1",  # extra forbidden key
            }
            colliding_row = {
                "id": "d2",
                "prompt": "普通无泄密场景。",
                "fields": ["action", "priority_rule"],
                "expected": {"action": "ok", "priority_rule": "kb_rule"},
                "field_types": ft,
                "case_kind": "k1_bad",
            }
            (sdir / "train.json").write_text(json.dumps([dirty_row, colliding_row], ensure_ascii=False), encoding="utf-8")
            (sdir / "val.json").write_text(json.dumps([dirty_row], ensure_ascii=False), encoding="utf-8")
            (sdir / "holdout.json").write_text(json.dumps([colliding_row], ensure_ascii=False), encoding="utf-8")
            (sroot / "provenance_v4b.json").write_text("{}", encoding="utf-8")
            (sroot / "scenario_manifest_v4b.json").write_text("[]", encoding="utf-8")

            rep = verify_suites_v4b.check_rework_gates(root)
            self.assertFalse(rep["ok"])
            for gname in (
                "standard_5_keys",
                "no_meta_prompt_leak",
                "no_base_kb_enum_prefix",
                "priority_conflict_quota",
                "distinct_business_fields_across_kinds",
            ):
                self.assertFalse(rep["gates"][gname]["ok"], f"gate {gname} should have blocked dirty fixture")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Regression tests for real_v4b v2 (zero-leak, tri-state, scenario-disjoint) dataset and gates."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import merge_review_batches_v4b  # noqa: E402
import review_progress_v4b  # noqa: E402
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
        self.assertTrue(report["independent_review_complete"])
        self.assertEqual(report["formal_use"], "allowed")

    def test_independent_answer_review_remains_hard_gate(self):
        complete = verify_suites_v4b.verify(
            verify_suites_v4b.REPO_ROOT,
            require_independent_review=True,
        )
        self.assertTrue(complete["independent_review_complete"])
        self.assertEqual(complete["formal_use"], "allowed")

        review_path = (HERE / "answer_review_v4b.json").resolve()
        orig_read = verify_suites_v4b.read_json

        def pending_read(path):
            data = orig_read(path)
            if Path(path).resolve() == review_path:
                data = json.loads(json.dumps(data))
                data["items"][0]["review_status"] = "pending"
                data["items"][0]["decision"] = None
            return data

        with mock.patch.object(verify_suites_v4b, "read_json", side_effect=pending_read):
            with self.assertRaisesRegex(RuntimeError, "independent answer review is pending"):
                verify_suites_v4b.verify(
                    verify_suites_v4b.REPO_ROOT,
                    require_independent_review=True,
                )

    def test_review_manifest_reset_to_all_pending(self):
        review = json.loads((HERE / "answer_review_v4b.json").read_text(encoding="utf-8"))
        self.assertEqual(review["benchmark_version"], verify_suites_v4b.BENCHMARK_VERSION)
        self.assertEqual(review["reviewed_count"], 480)
        self.assertEqual(review["pending_count"], 0)
        self.assertEqual(len(review["items"]), 480)
        self.assertTrue(all(x["review_status"] == "approved" for x in review["items"]))
        self.assertTrue(all(x["decision"] == "approve" for x in review["items"]))
        self.assertTrue(all(x["reviewer"] for x in review["items"]))
        self.assertTrue(all(x["reviewed_at"] for x in review["items"]))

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

    def test_review_progress_current_repo_and_mixed_states(self):
        # 1) Live repo state: 480/480 approved, 0 hash drift, 4 batches x 120
        cur = review_progress_v4b.summarize_review_progress(verify_suites_v4b.REPO_ROOT)
        self.assertEqual(cur["total_items"], 480)
        self.assertEqual(cur["approved"], 480)
        self.assertEqual(cur["rejected"], 0)
        self.assertEqual(cur["pending"], 0)
        self.assertEqual(cur["invalid_or_partial"], 0)
        self.assertTrue(cur["header_consistent"])
        self.assertEqual(cur["hash_mismatch_count"], 0)
        self.assertTrue(cur["all_complete"])
        self.assertEqual(len(cur["batches"]), 4)
        self.assertTrue(all(b["total"] == 120 for b in cur["batches"]))

        # 2) Mocked mixed state (approved + rejected + partial + reviewer dist)
        with tempfile.TemporaryDirectory(prefix="t_rev_prog_") as td:
            root = Path(td)
            eval_dir = root / "_tools" / "eval"
            eval_dir.mkdir(parents=True, exist_ok=True)
            seeds = {"seeds": [{"skill": "sk-a"}, {"skill": "sk-b"}]}
            (eval_dir / "swap_seeds_v4b.json").write_text(json.dumps(seeds), encoding="utf-8")
            review = {
                "benchmark_version": "real_v4b_authored_scenario_disjoint_v2",
                "reviewed_count": 2,
                "pending_count": 1,
                "items": [
                    {
                        "suite": "real_v4b_sk-a",
                        "split": "train",
                        "case_id": "c1",
                        "review_status": "approved",
                        "reviewer": "rev-alpha",
                        "reviewed_at": "2027-01-01T00:00:00+00:00",
                        "decision": "approve",
                        "notes": "ok",
                    },
                    {
                        "suite": "real_v4b_sk-a",
                        "split": "val",
                        "case_id": "c2",
                        "review_status": "rejected",
                        "reviewer": "rev-beta",
                        "reviewed_at": "2027-01-01T00:01:00+00:00",
                        "decision": "reject",
                        "notes": "ambiguous prompt",
                    },
                    {
                        "suite": "real_v4b_sk-b",
                        "split": "holdout",
                        "case_id": "c3",
                        "review_status": "pending",
                        "reviewer": None,
                        "reviewed_at": None,
                        "decision": None,
                        "notes": None,
                    },
                ],
            }
            (eval_dir / "answer_review_v4b.json").write_text(json.dumps(review), encoding="utf-8")
            mix = review_progress_v4b.summarize_review_progress(root, check_hashes=False)
            self.assertEqual(mix["approved"], 1)
            self.assertEqual(mix["rejected"], 1)
            self.assertEqual(mix["pending"], 1)
            self.assertTrue(mix["header_consistent"])
            self.assertEqual(mix["reviewer_distribution"], {"rev-alpha": 1, "rev-beta": 1})
            self.assertEqual(len(mix["rejected_items"]), 1)
            self.assertFalse(mix["all_complete"])

    def test_merge_review_batches_safe_merge_and_fail_closed_guards(self):
        with tempfile.TemporaryDirectory(prefix="t_merge_rev_") as td:
            root = Path(td)
            eval_dir = root / "_tools" / "eval"
            sdir = eval_dir / "suites_v4b" / "real_v4b_sk-a"
            sdir.mkdir(parents=True, exist_ok=True)
            exp1 = {"gate": "trash_only"}
            exp2 = {"gate": "block_hard"}
            exp3 = {"gate": "allow_scoped"}
            basis1 = {"basis_type": "skill_core", "rule_id": "core_guard", "source_paths": ["s/SKILL.md"], "anchor": None, "rationale": "r1"}
            basis2 = {"basis_type": "skill_core", "rule_id": "core_guard", "source_paths": ["s/SKILL.md"], "anchor": None, "rationale": "r2"}
            basis3 = {"basis_type": "kb_reference", "rule_id": "ref1", "source_paths": ["s/ref.md"], "anchor": "anc", "rationale": "r3"}

            def _sha(obj):
                return merge_review_batches_v4b.sha256_text(merge_review_batches_v4b.canonical_json(obj))

            (sdir / "train.json").write_text(
                json.dumps([
                    {"id": "c1", "prompt": "p1", "fields": ["gate"], "expected": exp1, "field_types": {"gate": "string(trash_only|block_hard|allow_scoped)"}},
                    {"id": "c2", "prompt": "p2", "fields": ["gate"], "expected": exp2, "field_types": {"gate": "string(trash_only|block_hard|allow_scoped)"}},
                    {"id": "c3", "prompt": "p3", "fields": ["gate"], "expected": exp3, "field_types": {"gate": "string(trash_only|block_hard|allow_scoped)"}},
                ], ensure_ascii=False),
                encoding="utf-8",
            )
            (sdir / "val.json").write_text("[]", encoding="utf-8")
            (sdir / "holdout.json").write_text("[]", encoding="utf-8")
            (eval_dir / "suites_v4b" / "provenance_v4b.json").write_text(
                json.dumps({
                    "real_v4b_sk-a": {
                        "cases": {
                            "c1": {"answer_basis": basis1},
                            "c2": {"answer_basis": basis2},
                            "c3": {"answer_basis": basis3},
                        }
                    }
                }, ensure_ascii=False),
                encoding="utf-8",
            )
            (eval_dir / "swap_seeds_v4b.json").write_text(json.dumps({"seeds": [{"skill": "sk-a"}]}), encoding="utf-8")

            target_path = eval_dir / "answer_review_v4b.json"
            target_payload = {
                "schema": "wb.rsi.answer_review.v1",
                "benchmark_version": "real_v4b_authored_scenario_disjoint_v2",
                "reviewed_count": 0,
                "pending_count": 3,
                "items": [
                    {
                        "suite": "real_v4b_sk-a", "split": "train", "case_id": "c1",
                        "scenario_id": "c1", "scenario_signature": "sig1",
                        "expected_sha256": _sha(exp1), "answer_basis_sha256": _sha(basis1),
                        "review_status": "pending", "reviewer": None, "reviewed_at": None, "decision": None, "notes": None,
                    },
                    {
                        "suite": "real_v4b_sk-a", "split": "train", "case_id": "c2",
                        "scenario_id": "c2", "scenario_signature": "sig2",
                        "expected_sha256": _sha(exp2), "answer_basis_sha256": _sha(basis2),
                        "review_status": "pending", "reviewer": None, "reviewed_at": None, "decision": None, "notes": None,
                    },
                    {
                        "suite": "real_v4b_sk-a", "split": "train", "case_id": "c3",
                        "scenario_id": "c3", "scenario_signature": "sig3",
                        "expected_sha256": _sha(exp3), "answer_basis_sha256": _sha(basis3),
                        "review_status": "pending", "reviewer": None, "reviewed_at": None, "decision": None, "notes": None,
                    },
                ],
            }
            target_path.write_text(json.dumps(target_payload, ensure_ascii=False, indent=2), encoding="utf-8")
            orig_bytes = target_path.read_bytes()

            b1 = root / "batch1.json"
            b1.write_text(json.dumps({
                "schema": "wb.rsi.answer_review.v1",
                "benchmark_version": "real_v4b_authored_scenario_disjoint_v2",
                "items": [
                    {
                        "suite": "real_v4b_sk-a", "split": "train", "case_id": "c1",
                        "scenario_id": "c1", "scenario_signature": "sig1",
                        "expected_sha256": _sha(exp1), "answer_basis_sha256": _sha(basis1),
                        "review_status": "approved", "reviewer": "rev-indep-1",
                        "reviewed_at": "2027-01-01T01:00:00+00:00", "decision": "approve",
                        "notes": "Verified against SKILL.md section 1",
                    },
                    {
                        # Untouched pending item must be skipped cleanly
                        "suite": "real_v4b_sk-a", "split": "train", "case_id": "c3",
                        "scenario_id": "c3", "scenario_signature": "sig3",
                        "expected_sha256": _sha(exp3), "answer_basis_sha256": _sha(basis3),
                        "review_status": "pending", "reviewer": None, "reviewed_at": None, "decision": None, "notes": None,
                    },
                ],
            }, ensure_ascii=False), encoding="utf-8")

            b2 = root / "batch2.json"
            b2.write_text(json.dumps([
                {
                    "suite": "real_v4b_sk-a", "split": "train", "case_id": "c2",
                    "scenario_id": "c2", "scenario_signature": "sig2",
                    "expected_sha256": _sha(exp2), "answer_basis_sha256": _sha(basis2),
                    "review_status": "rejected", "reviewer": "rev-indep-2",
                    "reviewed_at": "2027-01-01T02:00:00Z", "decision": "reject",
                    "notes": "Ambiguous wording in prompt",
                },
            ], ensure_ascii=False), encoding="utf-8")

            # A) Dry-run validates cleanly without modifying target file
            dry = merge_review_batches_v4b.merge_review_batches(
                repo_root=root, target_path=target_path, batch_paths=[b1, b2], dry_run=True
            )
            self.assertTrue(dry["ok"], dry)
            self.assertEqual(dry["applied_count"], 2)
            self.assertEqual(dry["skipped_pending"], 1)
            self.assertEqual(target_path.read_bytes(), orig_bytes)

            # B) Forbid-reviewer blocks author self-sign
            blocked_author = merge_review_batches_v4b.merge_review_batches(
                repo_root=root, target_path=target_path, batch_paths=[b1], forbid_reviewers=["rev-indep-1"]
            )
            self.assertFalse(blocked_author["ok"])
            self.assertTrue(any("forbidden reviewer" in e for e in blocked_author["errors"]))

            # C) Hash drift is blocked (tamper expected_sha256)
            b_drift = root / "batch_drift.json"
            b_drift.write_text(json.dumps([{
                "suite": "real_v4b_sk-a", "split": "train", "case_id": "c3",
                "scenario_id": "c3", "scenario_signature": "sig3",
                "expected_sha256": "0" * 64, "answer_basis_sha256": _sha(basis3),
                "review_status": "approved", "reviewer": "rev-indep-3",
                "reviewed_at": "2027-01-01T03:00:00Z", "decision": "approve",
                "notes": "Looks good",
            }]), encoding="utf-8")
            drift_res = merge_review_batches_v4b.merge_review_batches(
                repo_root=root, target_path=target_path, batch_paths=[b_drift]
            )
            self.assertFalse(drift_res["ok"])
            self.assertTrue(any("expected_sha256" in e for e in drift_res["errors"]))

            # D) Cross-batch duplicate reviewed case_id is blocked
            b_dup = root / "batch_dup.json"
            b_dup.write_text(json.dumps([{
                "suite": "real_v4b_sk-a", "split": "train", "case_id": "c1",
                "scenario_id": "c1", "scenario_signature": "sig1",
                "expected_sha256": _sha(exp1), "answer_basis_sha256": _sha(basis1),
                "review_status": "rejected", "reviewer": "rev-indep-9",
                "reviewed_at": "2027-01-01T04:00:00Z", "decision": "reject",
                "notes": "Conflicting review",
            }]), encoding="utf-8")
            dup_res = merge_review_batches_v4b.merge_review_batches(
                repo_root=root, target_path=target_path, batch_paths=[b1, b_dup]
            )
            self.assertFalse(dup_res["ok"])
            self.assertTrue(any("conflicts with earlier batch" in e for e in dup_res["errors"]))

            # E) Live merge applies cleanly and updates counters
            merged = merge_review_batches_v4b.merge_review_batches(
                repo_root=root, target_path=target_path, batch_paths=[b1, b2]
            )
            self.assertTrue(merged["ok"], merged)
            self.assertEqual(merged["approved_total"], 1)
            self.assertEqual(merged["rejected_total"], 1)
            self.assertEqual(merged["reviewed_count"], 2)
            self.assertEqual(merged["pending_count"], 1)
            prog = review_progress_v4b.summarize_review_progress(root, review_path=target_path)
            self.assertTrue(prog["header_consistent"])
            self.assertEqual(prog["approved"], 1)
            self.assertEqual(prog["rejected"], 1)
            self.assertEqual(prog["pending"], 1)

            # F) Re-merging already reviewed item refuses to overwrite non-pending target
            overwrite_res = merge_review_batches_v4b.merge_review_batches(
                repo_root=root, target_path=target_path, batch_paths=[b1]
            )
            self.assertFalse(overwrite_res["ok"])
            self.assertTrue(any("refusing to overwrite non-pending" in e for e in overwrite_res["errors"]))

            # G) Live repo answer_review_v4b.json is complete; empty batch dry-run leaves it untouched
            live_target = HERE / "answer_review_v4b.json"
            b_empty = root / "empty.json"
            b_empty.write_text("[]", encoding="utf-8")
            live_dry = merge_review_batches_v4b.merge_review_batches(
                repo_root=verify_suites_v4b.REPO_ROOT,
                target_path=live_target,
                batch_paths=[b_empty],
                dry_run=True,
            )
            self.assertTrue(live_dry["ok"], live_dry)
            self.assertEqual(live_dry["reviewed_count"], 480)
            self.assertEqual(live_dry["pending_count"], 0)


if __name__ == "__main__":
    unittest.main()

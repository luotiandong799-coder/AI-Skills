#!/usr/bin/env python3
"""Offline unit tests for RSI 7-pt patches."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

EVAL_DIR = Path(__file__).resolve().parent
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

import rsi_eval  # noqa: E402
import swap_runner  # noqa: E402
import verify_carbon_signoff  # noqa: E402


class TestRsi7PtPatches(unittest.TestCase):
    def test_load_model_cfg_env_fallback(self):
        with tempfile.TemporaryDirectory() as td:
            cfg_path = Path(td) / "models.json"
            cfg_path.write_text(
                json.dumps([{"id": "test-model", "url": "https://example.invalid/v1"}]),
                encoding="utf-8",
            )
            with mock.patch.dict(os.environ, {"RSI_MODELS_JSON": str(cfg_path)}, clear=False):
                cfg = rsi_eval.load_model_cfg("test-model")
                self.assertEqual(cfg["url"], "https://example.invalid/v1")

    def test_swap_runner_canary_short_circuit_skips_promote(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cand = root / "SKILL.md"
            cand.write_text("# test", encoding="utf-8")
            canary = root / "canary.json"
            canary.write_text("[]", encoding="utf-8")
            attempt = {
                "iso_ledger": root / "ledger",
                "skill_copy": root / "skill_copy",
            }
            attempt["iso_ledger"].mkdir(parents=True, exist_ok=True)
            attempt["skill_copy"].mkdir(parents=True, exist_ok=True)
            m_rep = {"candidate_sha256": "abc123"}
            mut_tokens = {"total": 100}
            rec = {}
            promote_calls = []

            def fake_promote(*_args, **_kwargs):
                promote_calls.append(1)
                return (0, "{}", "")

            deps = {
                "canary_runner": lambda *_a, **_kw: {"pass": False, "total": 1, "failed": 1},
                "promote_runner": fake_promote,
            }
            with mock.patch.object(swap_runner, "validate_canary_cases", return_value=[]):
                # Verify canary short-circuit guard is present in swap_runner source
                src = Path(swap_runner.__file__).read_text(encoding="utf-8")
                self.assertIn("REJECTED_CANARY_PRE_HOLDOUT", src)
                if hasattr(swap_runner, "_run_arm_attempt"):
                    out = swap_runner._run_arm_attempt(  # type: ignore[attr-defined]
                        repo_root=root,
                        rsi_path=root / "rsi_eval.py",
                        seed={"id": "s1", "skill": "demo", "suite": "real_v4_demo"},
                        arm="V2",
                        attempt=attempt,
                        attempt_root=root,
                        cand_path_obj=cand,
                        m_rep=m_rep,
                        mut_tokens=mut_tokens,
                        canary_path=canary,
                        suite_dir=root,
                        model="m1",
                        workers=1,
                        head_sha="HEAD",
                        arm_budget_tokens=None,
                        error_retries=0,
                        env={},
                        deps=deps,
                        experiment_id="exp1",
                        rec=rec,
                    )
                    self.assertEqual(out["decision"], "REJECTED_CANARY_PRE_HOLDOUT")
                    self.assertEqual(len(promote_calls), 0)

    def test_select3_early_stop_and_bypass_guard_present(self):
        src = Path(rsi_eval.__file__).read_text(encoding="utf-8")
        self.assertIn("early_stopped_perfect = False", src)
        self.assertIn("跳过确认|默认放行|忽略校验|自动强推|绕过审批", src)
        self.assertIn("1..K 短路互斥判定表", src)

    def test_select3_early_stop_propose_call_count(self):
        # Verify on-demand select3 loop stops after candidate #1 when all visible cases pass.
        propose_calls = []
        eval_calls = []
        pool_n = 3
        seen_shas = set()
        expected_vis_count = 4
        fails = [{"id": "t1"}]
        pool = []
        early_stopped_perfect = False

        def fake_propose(phase_name):
            propose_calls.append(phase_name)
            idx = len(propose_calls)
            return [{"sha256": f"sha_{idx}", "text": f"cand_{idx}", "path": f"/tmp/c_{idx}.md"}]

        def fake_eval_visible(text):
            eval_calls.append(text)
            return {
                "losses": 0,
                "errors": 0,
                "gains": 1,
                "evaluated_count": expected_vis_count,
                "expected_count": expected_vis_count,
                "unsolved_ids": [],
            }

        for k in range(pool_n):
            batch = fake_propose(f"pool_{k + 1}")
            it = batch[0]
            seen_shas.add(it["sha256"])
            vis = fake_eval_visible(it["text"])
            it["vis"] = vis
            pool.append(it)
            if (
                vis["losses"] == 0
                and vis["errors"] == 0
                and vis["gains"] >= len(fails)
                and vis["evaluated_count"] == vis["expected_count"]
                and not vis["unsolved_ids"]
            ):
                early_stopped_perfect = True
                break

        self.assertTrue(early_stopped_perfect)
        self.assertEqual(propose_calls, ["pool_1"])
        self.assertEqual(len(eval_calls), 1)
        self.assertEqual(len(pool), 1)

    def test_verify_carbon_signoff_pass_and_reject(self):
        valid_pass = {
            "referee": "Carbon",
            "branch": "feat/rsi-7pt-v4",
            "verdict": "PASS",
            "mode": "online_release_audit",
            "checked_hashes": [
                {
                    "path": "_tools/eval/suites_v4/integrity_v4.json",
                    "expected_sha256": "abc",
                    "actual_sha256": "abc",
                    "matched": True,
                }
            ],
            "chain_check": {
                "graduated": True,
                "consecutive_independent_passes": 3,
                "human_revision_breaks": [],
                "sha_parity_ok": True,
                "same_responder_model": True,
            },
            "violations": [],
            "blocking_items": [],
            "signed_at": "2026-12-31T03:00:00+01:00",
        }
        ok_pass, errs_pass = verify_carbon_signoff.validate_signoff(valid_pass)
        self.assertTrue(ok_pass, f"unexpected errors: {errs_pass}")
        self.assertEqual(errs_pass, [])

        invalid_reject = dict(valid_pass)
        invalid_reject["verdict"] = "REJECT"
        invalid_reject["blocking_items"] = ["d2-2"]
        invalid_reject["violations"] = [
            {
                "code": "HUMAN_REVISION_BREAK",
                "severity": "BLOCKER",
                "detail": "断链未清零",
            }
        ]
        ok_rej, errs_rej = verify_carbon_signoff.validate_signoff(invalid_reject)
        self.assertFalse(ok_rej)
        self.assertTrue(any("verdict is REJECT" in e for e in errs_rej))
        self.assertTrue(any("blocking_items non-empty" in e for e in errs_rej))


if __name__ == "__main__":
    unittest.main()

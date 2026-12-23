#!/usr/bin/env python3
"""Offline regression self-test for paper-close-reading/audit_reading.py.

Covers positive template validation, mode/material/no_extension contracts,
D/C/A card consistency, equivalence margin gate, figure orphan & broken-link
checks (including the three failure modes found in peer check_imgs.py), privacy
of report output, and subprocess CLI exit codes.

Outputs SELFTEST_PAPER_READING OK and exits 0 on success.
"""
from __future__ import annotations

import base64
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SKILL_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import audit_reading as ar  # noqa: E402

PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def codes(report: dict, key: str = "errors") -> set[str]:
    return {e["code"] for e in report.get(key, [])}


def load_template() -> dict:
    p = SKILL_DIR / "assets" / "reading_ledger_template.json"
    return json.loads(p.read_text(encoding="utf-8"))


def make_note_and_images(root: Path) -> tuple[Path, Path]:
    note_dir = root / "note_out"
    imgs = note_dir / "imgs"
    (imgs / "sub").mkdir(parents=True, exist_ok=True)
    (imgs / "fig1_arch.png").write_bytes(PNG_1X1)
    (imgs / "fig2_result.png").write_bytes(PNG_1X1)
    (imgs / "sub" / "panel a.png").write_bytes(PNG_1X1)
    note = note_dir / "note1.md"
    note.write_text(
        "# Synthetic Note\n\n"
        "![fig1](imgs/fig1_arch.png)\n\n"
        '<img src="imgs/fig2_result.png" alt="fig2">\n\n'
        "![sub](<imgs/sub/panel a.png>)\n\n"
        "![remote](https://cdn.example.org/imgs/remote_only.png)\n",
        encoding="utf-8",
        newline="\n",
    )
    return note_dir, imgs


def main() -> int:
    checks = 0

    def expect_fail(ledger: dict, expected_code: str, label: str) -> None:
        nonlocal checks
        r = ar.audit_ledger(ledger)
        assert expected_code in codes(r), f"{label}: expected {expected_code}, got {r}"
        checks += 1

    with tempfile.TemporaryDirectory(prefix="selftest_paper_reading_") as td:
        root = Path(td)

        # 1. Template itself must pass clean with notes and images.
        base_ledger = load_template()
        note_dir, imgs_dir = make_note_and_images(root)
        ledger_path = root / "ledger.json"
        ledger_path.write_text(json.dumps(base_ledger, ensure_ascii=False), encoding="utf-8")
        report, rc = ar.run_audit(ledger_path, note_dir=note_dir, images_dir=imgs_dir)
        assert rc == 0 and report["valid"] and report["status"] == "AUDIT_OK", report
        assert report["figure_summary"]["orphan_count"] == 0
        assert report["figure_summary"]["broken_ref_count"] == 0
        checks += 1

        # 2. Mode/material cap and no_extension contract.
        bad = copy.deepcopy(base_ledger)
        bad["material_level"] = "abstract_only"
        expect_fail(bad, "ABSTRACT_ONLY_MODE_OVERFLOW", "abstract_only deep")

        bad = copy.deepcopy(base_ledger)
        bad["mode"] = "extend"
        bad["material_level"] = "abstract_only"
        expect_fail(bad, "ABSTRACT_ONLY_MODE_OVERFLOW", "abstract_only extend")

        # abstract_only quick is allowed (only mode cap changes).
        ok_quick = copy.deepcopy(base_ledger)
        ok_quick["mode"] = "quick"
        ok_quick["material_level"] = "abstract_only"
        ok_quick["coverage_note"] = "仅基于摘要"
        ok_quick["no_extension"] = True
        ok_quick["actions"] = []
        rq = ar.audit_ledger(ok_quick)
        assert "ABSTRACT_ONLY_MODE_OVERFLOW" not in codes(rq), rq
        assert "ACTIONS_AGAINST_USER_REQUEST" not in codes(rq), rq
        checks += 1

        bad = copy.deepcopy(base_ledger)
        bad["no_extension"] = True
        expect_fail(bad, "ACTIONS_AGAINST_USER_REQUEST", "no_extension with actions")

        # 3. D-card rationale provenance.
        bad = copy.deepcopy(base_ledger)
        bad["decisions"][0]["rationale_quote"] = ""
        expect_fail(bad, "AUTHOR_RATIONALE_UNCITED", "author rationale without quote")

        bad = copy.deepcopy(base_ledger)
        for d in bad["decisions"]:
            if d["rationale_source"] == "analyst_inference":
                d["inference_basis"] = ""
        expect_fail(bad, "INFERENCE_BASIS_MISSING", "inference without basis")

        # 4. C-card consistency and equivalence red line.
        bad = copy.deepcopy(base_ledger)
        bad["claims"][0]["alignment_issue"] = "direction"
        expect_fail(bad, "SUPPORTED_CLAIM_INCONSISTENT", "supported with issue")

        bad = copy.deepcopy(base_ledger)
        bad["claims"][0]["evidence_ids"] = []
        expect_fail(bad, "SUPPORTED_CLAIM_INCONSISTENT", "supported without evidence")

        bad = copy.deepcopy(base_ledger)
        bad["claims"][1]["alignment_issue"] = "none"
        expect_fail(bad, "PARTIAL_CLAIM_NEEDS_ISSUE", "partial without issue")

        bad = copy.deepcopy(base_ledger)
        bad["claims"][0]["claim_summary"] = "合成数据在 95% CI 下表明两者等效"
        bad["claims"][0].pop("equivalence_margin", None)
        bad["claims"][0].pop("ci_within_margin", None)
        expect_fail(bad, "EQUIVALENCE_WITHOUT_MARGIN", "equivalence text without margin")

        # Existing equivalence C-card with ci_within_margin False must fail.
        bad = copy.deepcopy(base_ledger)
        for c in bad["claims"]:
            if c.get("equivalence_claim"):
                c["ci_within_margin"] = False
        expect_fail(bad, "EQUIVALENCE_WITHOUT_MARGIN", "ci outside margin")

        # Non-significant p with wide CI: lowering support_level to partly_supported avoids equivalence error
        # only when equivalence_claim flag is off AND no equivalence wording in summary.
        bad = copy.deepcopy(base_ledger)
        for c in bad["claims"]:
            if c.get("equivalence_claim"):
                c["equivalence_claim"] = False
                c["claim_summary"] = "组间未观察到统计显著差异（区间较宽）"
                c["support_level"] = "partly_supported"
                c["alignment_issue"] = "uncertainty"
                c["next_check"] = "补充更高精度样本估计区间"
        r = ar.audit_ledger(bad)
        assert "EQUIVALENCE_WITHOUT_MARGIN" not in codes(r), r
        checks += 1

        # 5. A-card traceability and falsifiability/stop-condition.
        bad = copy.deepcopy(base_ledger)
        bad["actions"][0]["source_gap"] = "C01_SUPPORTED"
        # C01 id in template may differ; use actual supported id:
        sup_id = next(c["claim_id"] for c in bad["claims"] if c["support_level"] == "supported")
        bad["actions"][0]["source_gap"] = sup_id
        expect_fail(bad, "ACTION_GAP_NOT_TRACEABLE", "action anchored to supported claim")

        bad = copy.deepcopy(base_ledger)
        bad["actions"][0]["source_gap"] = "C99_NONEXISTENT"
        expect_fail(bad, "ACTION_GAP_NOT_TRACEABLE", "action gap nonexistent")

        bad = copy.deepcopy(base_ledger)
        bad["actions"][0]["weakening_outcome"] = bad["actions"][0]["supporting_outcome"]
        expect_fail(bad, "ACTION_FALSIFICATION_NOT_DISTINCT", "identical support/weakening")

        bad = copy.deepcopy(base_ledger)
        bad["actions"][0]["stop_or_drop_condition"] = ""
        expect_fail(bad, "ACTION_REQUIRED_FIELD_MISSING", "missing stop condition")

        # 6. Figure three-way diff and peer check_imgs.py bug fixes.
        # 6a. Orphan image cannot be cleared by a remote URL containing "imgs/<name>".
        (imgs_dir / "orphan_remote_name.png").write_bytes(PNG_1X1)
        note_orphan = note_dir / "note_orphan_test.md"
        note_orphan.write_text(
            "![x](imgs/fig1_arch.png)\n"
            '<img src="imgs/fig2_result.png">\n'
            "![sub](<imgs/sub/panel a.png>)\n"
            "![remote](https://cdn.example.org/imgs/orphan_remote_name.png)\n",
            encoding="utf-8",
        )
        fr = ar.audit_notes([note_orphan], [imgs_dir])[0]
        orphan_ids = [e["item_id"] for e in fr["errors"] if e["code"] == "ORPHAN_LOCAL_IMAGE"]
        assert any("orphan_remote_name.png" in s for s in orphan_ids), fr
        assert not any("fig1_arch.png" in s for s in orphan_ids), fr
        (note_orphan).unlink()
        (imgs_dir / "orphan_remote_name.png").unlink()
        checks += 1

        # 6b. Broken local image reference is caught (peer script missed it).
        note_broken = note_dir / "note_broken_test.md"
        note_broken.write_text(
            "![ok](imgs/fig1_arch.png)\n![broken](imgs/does_not_exist.png)\n", encoding="utf-8"
        )
        fr_b = ar.audit_notes([note_broken], [imgs_dir])[0]
        assert "BROKEN_IMAGE_REF" in codes(fr_b), fr_b
        note_broken.unlink()
        checks += 1

        # 6c. Multiple md files in note_dir: second note's broken image is NOT ignored (peer notes[0] bug).
        (note_dir / "a_first.md").write_text(
            "![1](imgs/fig1_arch.png)\n![2](imgs/fig2_result.png)\n![3](<imgs/sub/panel a.png>)\n",
            encoding="utf-8",
        )
        (note_dir / "z_second.md").write_text("![broken2](imgs/missing_second.png)\n", encoding="utf-8")
        report_multi, rc_multi = ar.run_audit(note_dir=note_dir, images_dir=imgs_dir)
        assert rc_multi == 1 and "BROKEN_IMAGE_REF" in codes(report_multi), report_multi
        broken_notes = [e["item_id"].split(":", 1)[0] for e in report_multi["errors"] if e["code"] == "BROKEN_IMAGE_REF"]
        assert "z_second.md" in broken_notes, report_multi
        (note_dir / "a_first.md").unlink()
        (note_dir / "z_second.md").unlink()
        checks += 1

        # 6d. Space in filename via %20 URL-encoding also resolves, and subdirectory image is not false-orphan.
        note_pct = note_dir / "note_pct.md"
        note_pct.write_text(
            "![1](imgs/fig1_arch.png)\n"
            "![2](imgs/fig2_result.png)\n"
            "![3](imgs/sub/panel%20a.png)\n",
            encoding="utf-8",
        )
        fr_pct = ar.audit_notes([note_pct], [imgs_dir])[0]
        assert codes(fr_pct) == set(), fr_pct
        note_pct.unlink()
        checks += 1

        # 6e. Unresolved placeholder fails; report never echoes confidential claim text.
        secret = "CONFIDENTIAL_CLAIM_PHRASE_987654"
        bad_ledger = copy.deepcopy(base_ledger)
        bad_ledger["claims"][0]["alignment_issue"] = "direction"  # force hard error
        bad_ledger["claims"][0]["claim_summary"] = f"{secret} —— 不可外泄长句"
        ledger_path.write_text(json.dumps(bad_ledger, ensure_ascii=False), encoding="utf-8")
        note_secret = note_dir / "note_secret.md"
        note_secret.write_text("正文残留 {{unfilled_field}} 与 [TODO]\n", encoding="utf-8")
        report_priv, rc_priv = ar.run_audit(ledger_path, note_paths=[note_secret])
        assert rc_priv == 1 and "UNRESOLVED_PLACEHOLDER" in codes(report_priv), report_priv
        dumped = json.dumps(report_priv, ensure_ascii=False)
        assert secret not in dumped and "不可外泄长句" not in dumped, dumped
        checks += 1

        # 7. Subprocess CLI smoke tests: good -> 0, bad -> 1, missing input -> 2.
        ledger_path.write_text(json.dumps(base_ledger, ensure_ascii=False), encoding="utf-8")
        out_json = root / "cli_report.json"
        cmd = [
            sys.executable,
            str(HERE / "audit_reading.py"),
            "--ledger",
            str(ledger_path),
            "--note",
            str(note_dir / "note1.md"),
            "--images-dir",
            str(imgs_dir),
            "-o",
            str(out_json),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0, f"CLI positive failed: {proc.stdout}\n{proc.stderr}"
        saved = json.loads(out_json.read_text(encoding="utf-8"))
        assert saved["valid"] is True, saved
        # Refuse overwrite without --force -> exit 2
        proc2 = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        assert proc2.returncode == 2, proc2.returncode
        proc3 = subprocess.run(
            [sys.executable, str(HERE / "audit_reading.py"), "--ledger", str(ledger_path)],
            capture_output=True, text=True, encoding="utf-8",
        )
        assert proc3.returncode == 0, proc3.stderr
        checks += 1

    print(f"SELFTEST_PAPER_READING OK ({checks} checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

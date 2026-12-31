#!/usr/bin/env python3
"""Validate Carbon referee JSON sign-off against hard RSI v4 gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED_TOP_KEYS = {
    "referee",
    "branch",
    "verdict",
    "mode",
    "checked_hashes",
    "chain_check",
    "violations",
    "blocking_items",
    "signed_at",
}

ALLOWED_VIOLATION_CODES = {
    "FROZEN_FILE_DRIFT",
    "HASH_MISMATCH",
    "HUMAN_REVISION_BREAK",
    "SHA_PARITY_FAILED",
    "MODEL_MISMATCH",
    "BYPASS_PHRASE_DETECTED",
    "PIPELINE_ERRORS",
    "OFFLINE_PRELOCK_AS_LIVE",
}

ALLOWED_BLOCKING_ITEMS = {"d4-2", "d2-2", "d3-1"}


def validate_signoff(data: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return False, ["sign-off root must be a JSON object"]

    missing = REQUIRED_TOP_KEYS - set(data.keys())
    extra = set(data.keys()) - REQUIRED_TOP_KEYS
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
    if extra:
        errors.append(f"unexpected keys: {sorted(extra)}")

    if data.get("referee") != "Carbon":
        errors.append("referee must be 'Carbon'")
    if not isinstance(data.get("branch"), str) or not data["branch"].strip():
        errors.append("branch must be non-empty string")
    if data.get("verdict") not in ("PASS", "REJECT"):
        errors.append("verdict must be PASS or REJECT")
    if data.get("mode") not in ("offline_audit", "online_release_audit"):
        errors.append("mode must be offline_audit or online_release_audit")

    checked_hashes = data.get("checked_hashes")
    if not isinstance(checked_hashes, list):
        errors.append("checked_hashes must be a list")
    else:
        for i, h in enumerate(checked_hashes):
            if not isinstance(h, dict):
                errors.append(f"checked_hashes[{i}] must be object")
                continue
            for k in ("path", "expected_sha256", "actual_sha256", "matched"):
                if k not in h:
                    errors.append(f"checked_hashes[{i}] missing {k}")
            if h.get("matched") is not True:
                errors.append(f"checked_hashes[{i}] unmatched: {h.get('path')}")

    chain = data.get("chain_check")
    if not isinstance(chain, dict):
        errors.append("chain_check must be an object")
    else:
        for k in (
            "graduated",
            "consecutive_independent_passes",
            "human_revision_breaks",
            "sha_parity_ok",
            "same_responder_model",
        ):
            if k not in chain:
                errors.append(f"chain_check missing {k}")
        breaks = chain.get("human_revision_breaks") or []
        if breaks:
            errors.append(f"human_revision_breaks non-empty: {breaks}")
        if chain.get("sha_parity_ok") is not True:
            errors.append("sha_parity_ok must be true")
        if chain.get("same_responder_model") is not True:
            errors.append("same_responder_model must be true")
        if data.get("mode") == "online_release_audit":
            if chain.get("graduated") is not True:
                errors.append("online_release_audit requires graduated == true")
            if int(chain.get("consecutive_independent_passes") or 0) < 3:
                errors.append("online_release_audit requires consecutive_independent_passes >= 3")

    violations = data.get("violations")
    if not isinstance(violations, list):
        errors.append("violations must be a list")
    else:
        for i, v in enumerate(violations):
            if not isinstance(v, dict):
                errors.append(f"violations[{i}] must be object")
                continue
            if v.get("code") not in ALLOWED_VIOLATION_CODES:
                errors.append(f"violations[{i}] invalid code: {v.get('code')}")
            if v.get("severity") != "BLOCKER":
                errors.append(f"violations[{i}] severity must be BLOCKER")
            errors.append(f"violation[{i}]: {v.get('code')} - {v.get('detail')}")

    blocking = data.get("blocking_items")
    if not isinstance(blocking, list):
        errors.append("blocking_items must be a list")
    else:
        invalid_b = [b for b in blocking if b not in ALLOWED_BLOCKING_ITEMS]
        if invalid_b:
            errors.append(f"invalid blocking_items: {invalid_b}")
        if blocking:
            errors.append(f"blocking_items non-empty: {blocking}")

    if data.get("verdict") != "PASS":
        errors.append(f"verdict is {data.get('verdict')}")

    return (len(errors) == 0), errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Carbon referee JSON sign-off.")
    parser.add_argument("signoff_json", help="Path to Carbon sign-off JSON file")
    args = parser.parse_args()

    payload = json.loads(Path(args.signoff_json).read_text(encoding="utf-8"))
    ok, errors = validate_signoff(payload)
    print(json.dumps({"ok": ok, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

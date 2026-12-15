#!/usr/bin/env python3
"""Classify namecode daily outcomes without exposing tokens or claiming publication."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


_CODE_RE = re.compile(r"(?:code|error\s*code)[^0-9]{0,12}(\d+)", re.I)
_SUBCODE_RE = re.compile(r"(?:subcode|sub\s*code)[^0-9]{0,12}(\d+)", re.I)


def _read(path: str | None) -> str:
    if not path:
        return ""
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def classify(text: str, *, channel: str = "", event: str = "", approved: bool = False,
             outcome: str = "", token_present: bool = True) -> dict:
    """Return a stable state, reason and safe evidence for one channel/job."""
    raw = text or ""
    lower = raw.lower()
    code_match = _CODE_RE.search(raw)
    subcode_match = _SUBCODE_RE.search(raw)
    code = int(code_match.group(1)) if code_match else None
    subcode = int(subcode_match.group(1)) if subcode_match else None

    if event == "schedule" and not approved:
        return {"state": "held", "reason": "manual_publish_approval_required",
                "evidence": "scheduled run is generation/archive only"}
    if not approved:
        return {"state": "held", "reason": "manual_publish_approval_required",
                "evidence": "publish input was not true"}
    if not token_present:
        return {"state": "unavailable", "reason": "token_not_configured",
                "evidence": "required channel secret was empty"}
    if (code == 25 and subcode == 2207050) or "user access is restricted" in lower:
        return {"state": "blocked", "reason": "instagram_user_access_restricted",
                "evidence": "Meta returned OAuthException code 25/subcode 2207050"}
    if code == 190 or subcode == 460 or "invalid oauth" in lower or "session has expired" in lower:
        return {"state": "unavailable", "reason": "meta_token_invalid_or_expired",
                "evidence": "Meta returned OAuthException code 190/subcode 460"}
    if ("not ready" in lower or "timed out" in lower or "timeout" in lower or
            "status poll" in lower or "processing" in lower and "pending" in lower):
        return {"state": "pending", "reason": "remote_processing_or_poll_timeout",
                "evidence": "remote container did not reach a terminal state"}
    if "existing artwork" in lower or "publishing skipped" in lower or outcome == "skipped":
        return {"state": "skipped", "reason": "existing_artifact_preserved",
                "evidence": "duplicate guard preserved the existing dated artifact"}
    if outcome == "success" or "[ok] published" in lower or "permalink:" in lower:
        return {"state": "accepted", "reason": "provider_accepted_request",
                "evidence": "provider returned a publish id/permalink; live visibility still requires verification"}
    if outcome in {"failure", "cancelled", "timed_out"} or raw.strip():
        return {"state": "failed", "reason": "unclassified_publish_failure",
                "evidence": "inspect the channel log for the provider response"}
    return {"state": "not_run", "reason": "channel_step_not_run", "evidence": "no channel step output"}


def build_status(args: argparse.Namespace) -> dict:
    date = args.date or "unknown"
    approved = args.publish_approved.lower() == "true"
    result = {
        "schema": 1,
        "date": date,
        "event": args.event,
        "run_id": args.run_id or None,
        "publish_approved": approved,
        "generation": {
            "state": "generated" if args.gen_fresh.lower() == "true" and args.gen_outcome == "success" else
                     ("skipped" if args.gen_fresh.lower() == "false" else args.gen_outcome or "unknown"),
            "outcome": args.gen_outcome or "unknown",
        },
        "channels": {},
        "note": "accepted means provider acceptance only; it is not live-publication proof",
    }
    result["channels"]["instagram"] = classify(
        _read(args.ig_log), channel="instagram", event=args.event, approved=approved,
        outcome=args.ig_outcome, token_present=args.ig_token_present.lower() == "true")
    result["channels"]["facebook"] = classify(
        _read(args.fb_log), channel="facebook", event=args.event, approved=approved,
        outcome=args.fb_outcome, token_present=args.fb_token_present.lower() == "true")
    return result


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--output", required=True)
    p.add_argument("--date", default="")
    p.add_argument("--event", default="")
    p.add_argument("--run-id", default="")
    p.add_argument("--publish-approved", default="false")
    p.add_argument("--gen-outcome", default="")
    p.add_argument("--gen-fresh", default="")
    p.add_argument("--ig-outcome", default="")
    p.add_argument("--fb-outcome", default="")
    p.add_argument("--ig-log", default="")
    p.add_argument("--fb-log", default="")
    p.add_argument("--ig-token-present", default="false")
    p.add_argument("--fb-token-present", default="false")
    args = p.parse_args()
    payload = build_status(args)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

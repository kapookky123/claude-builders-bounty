#!/usr/bin/env python3
"""STRUCTURAL check for the weekly-dev-summary n8n workflow.

IMPORTANT: this validates the exported workflow's *structure* only — valid JSON,
required node types, cron trigger, Claude model, delivery webhook, and configurable
variables. It does NOT execute the workflow on a real n8n instance. The bounty's
"tested on a real n8n instance (screenshot)" criterion must be completed by the
Owner by importing and running it. A structural pass here is necessary but NOT
sufficient for acceptance.

Run from the repo root:  python weekly-dev-summary/validate_workflow.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WF = HERE / "weekly_dev_summary.workflow.json"
REQUIRED_FILES = ["weekly_dev_summary.workflow.json", "README.md"]


def fail(msg: str) -> int:
    print(f"STRUCTURE_FAILED: {msg}")
    return 1


def main() -> int:
    for rel in REQUIRED_FILES:
        p = HERE / rel
        if not p.is_file() or p.stat().st_size < 20:
            return fail(f"missing/empty deliverable: {rel}")

    try:
        wf = json.loads(WF.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return fail(f"workflow is not valid JSON: {exc}")

    nodes = wf.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        return fail("workflow has no nodes")
    if not isinstance(wf.get("connections"), dict) or not wf["connections"]:
        return fail("workflow has no connections")

    types = [n.get("type", "") for n in nodes]
    blob = json.dumps(wf)

    checks = {
        "weekly schedule trigger": any("scheduleTrigger" in t for t in types) and '"weeks"' in blob,
        "friday 17:00": '"triggerAtDay": [5]' in blob and '"triggerAtHour": 17' in blob,
        ">=3 GitHub HTTP calls": sum(1 for n in nodes
                                     if n.get("type", "").endswith("httpRequest")
                                     and "api.github.com" in json.dumps(n)) >= 3,
        "fetches commits": "/commits" in blob,
        "fetches closed issues": "issues?state=closed" in blob,
        "fetches merged PRs": "pulls?state=closed" in blob,
        "calls Claude model": "claude-sonnet-4-20250514" in blob and "api.anthropic.com" in blob,
        "delivers via webhook": "DISCORD_WEBHOOK_URL" in blob or "webhook" in blob.lower(),
        "configurable repo": '"name": "repo"' in blob,
        "configurable language EN/FR": "'FR'" in blob or '"FR"' in blob,
        "a code/aggregate node": any(t.endswith(".code") for t in types),
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        return fail("missing required structure: " + ", ".join(failed))

    readme = (HERE / "README.md").read_text(encoding="utf-8")
    steps = [ln for ln in readme.splitlines() if ln.strip()[:2] in {f"{i}." for i in range(1, 10)}]
    if len([s for s in steps if s.strip()[0] in "12345"]) < 3:
        return fail("README does not present numbered setup steps")

    print("STRUCTURE_OK: valid n8n workflow JSON with weekly cron, 3 GitHub fetches, "
          "Claude (claude-sonnet-4-20250514), webhook delivery, and configurable repo/language. "
          "NOTE: real n8n execution + screenshot still required by the Owner for acceptance.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

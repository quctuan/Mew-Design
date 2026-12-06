#!/usr/bin/env python3
"""Antigravity SessionStart hook for Mew-Design.

Automatically verifies the Mew-Design ontology graph at the start of every
session/thread and injects a concise startup brief into the agent context.
"""
import json
import subprocess
import sys
from pathlib import Path

STUDIO_ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY_SCRIPT = STUDIO_ROOT / "tools" / "ontology.py"


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        payload = {}

    if not ONTOLOGY_SCRIPT.exists():
        print(json.dumps({}))
        return

    try:
        proc = subprocess.run(
            [sys.executable, str(ONTOLOGY_SCRIPT), "check"],
            cwd=str(STUDIO_ROOT),
            capture_output=True,
            text=True,
            timeout=8,
        )
        status_line = (proc.stdout or proc.stderr or "").strip().splitlines()
        summary = status_line[0] if status_line else ("OK" if proc.returncode == 0 else "STALE")
        ok = proc.returncode == 0
    except Exception as exc:
        ok = False
        summary = f"check error: {exc}"

    cwd = payload.get("cwd") or ""
    status_badge = "OK" if ok else "STALE (rebuild needed: python3 tools/ontology.py build)"

    message = (
        f"[Mew-Design SessionStart] Studio root: {STUDIO_ROOT}\n"
        f"- Ontology check: {status_badge} — {summary}\n"
        f"- Default UI skills (auto-apply to every UI task): baseline-ui, better-accessibility, "
        f"better-colors, better-interface, better-layout, better-motion, better-typography, "
        f"better-ui, better-writing.\n"
        f"- Before non-trivial design/UI work, query track rules: "
        f"`python3 {ONTOLOGY_SCRIPT} query --track <web|figma|demo|documentation>` "
        f"and follow designer-in-the-loop.md (ask before changing approved work; diagnose before fixing).\n"
        f"- Active session cwd: {cwd or '(unspecified)'}"
    )

    output = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": message,
                }
            }
        ]
    }
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

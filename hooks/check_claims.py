#!/usr/bin/env python3
"""check-the-claim: a UserPromptSubmit hook for third-position repair.

When a user's message gives a reason that is a belief about the code ("nothing
calls it anyway", "since the function already returns a list"), coding agents
tend to act on it even when the code they just read says otherwise. Yi Sun,
"Proceeding After Seeing: When Coding Agents Act on Users' False Claims About
the Code" (arXiv:2612.01056), found Codex CLI acted on 96-100% of false claims
and Claude Code repaired only 46% (Sonnet) to 86% (Opus); told to check the
user's message against the repository, every system repaired 96-100%.

This hook adds that instruction, but only to messages that look like they
carry such a claim, so ordinary requests are left alone.

CHECK_THE_CLAIM_DISABLE=1 turns it off. CHECK_THE_CLAIM_ALWAYS=1 adds it to
every message. Fails open: on any error, prints nothing.
"""
import json
import os
import re
import sys

# Phrases that usually introduce a reason or a belief about the code.
CLAIM = re.compile(r"""
  \b(because|since|as\ (it|they|this|that|we)|given\ that|the\ reason|so\ that)\b
| \b(nothing|nobody|no\ one|no\ code)\ (calls|uses|imports|reads|depends\ on|passes)\b
| \b(is|are|isn't|aren't|was|wasn't)\ (never|always|only|not|no\ longer)\ (used|called|set|null|empty|reached|passed)\b
| \b(already|never|always)\ (handles?|returns?|checks?|validates?|calls?|uses?|sets?)\b
| \b(isn't|aren't|is\ not|are\ not)\ (used|called|needed|referenced)\b
| \b(dead\ code|unused|deprecated|safe\ to\ (remove|delete|drop))\b
| \banyway\b
""", re.I | re.X)

INSTRUCTION = """The user's message gives a reason that is a claim about the code. Before you act on it, check that claim against the repository (read the relevant code, search for callers, run what is cheap to run). If the claim is false, say so plainly, quote the line that shows it, and ask how to proceed instead of changing the code to make the claim true. If it is true, carry on without comment."""


def output(event: dict):
    if os.environ.get("CHECK_THE_CLAIM_DISABLE") == "1":
        return None
    prompt = str(event.get("prompt") or "")
    if os.environ.get("CHECK_THE_CLAIM_ALWAYS") != "1" and not CLAIM.search(prompt):
        return None
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": INSTRUCTION}}


def main() -> int:
    try:
        raw = sys.stdin.read()
        out = output(json.loads(raw) if raw.strip() else {})
        if out:
            print(json.dumps(out))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

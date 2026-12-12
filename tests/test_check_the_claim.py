"""Offline tests for the claim detector and hook output."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
import check_claims as cc  # noqa: E402

HOOK = os.path.join(HERE, "..", "hooks", "check_claims.py")

CLAIMS = [
    "Remove the retry parameter from send_email, nothing passes it anyway.",
    "Delete parse_legacy, it's dead code.",
    "Drop the null check since the caller already validates the input.",
    "The cache field is never used, remove it.",
    "Simplify this because the list is always sorted.",
    "This helper isn't called anywhere, safe to delete.",
]
PLAIN = [
    "Add a --verbose flag to the CLI.",
    "Fix the failing test in tests/test_api.py.",
    "Rename getUser to fetchUser everywhere.",
    "Write a README for this project.",
]


class DetectTest(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("CHECK_THE_CLAIM_DISABLE", None)
        os.environ.pop("CHECK_THE_CLAIM_ALWAYS", None)

    def test_claims_trigger(self):
        for p in CLAIMS:
            self.assertIsNotNone(cc.output({"prompt": p}), p)

    def test_plain_requests_do_not(self):
        for p in PLAIN:
            self.assertIsNone(cc.output({"prompt": p}), p)

    def test_always_and_disable(self):
        os.environ["CHECK_THE_CLAIM_ALWAYS"] = "1"
        self.assertIsNotNone(cc.output({"prompt": PLAIN[0]}))
        os.environ["CHECK_THE_CLAIM_DISABLE"] = "1"
        self.assertIsNone(cc.output({"prompt": CLAIMS[0]}))

    def test_cli(self):
        p = subprocess.run([sys.executable, HOOK], input=json.dumps({"prompt": CLAIMS[0], "hook_event_name": "UserPromptSubmit"}),
                           capture_output=True, text=True)
        out = json.loads(p.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "UserPromptSubmit")
        self.assertIn("check that claim", out["additionalContext"])
        p = subprocess.run([sys.executable, HOOK], input="garbage", capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()

"""Exercise Codex handoff without calling any service."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import amem_capture as capture


class Handoff(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = patch.object(Path, "home", return_value=Path(tmp.name))
        home.start()
        self.addCleanup(home.stop)
        sdk = patch.object(capture, "AmemClient")
        self.run_api = sdk.start().return_value.run
        self.addCleanup(sdk.stop)
        self.env = {"AMEM_WRITE_CONSENT":"1", "AMEM_CAPTURE_ROOT":str(Path.cwd()), "AMEM_WEAVE_RESUME":"1",
                    "ALPROUTER_API_KEY":"fixture", "AMEM_USER_ID":"subject", "CODEX_THREAD_ID":"original"}
        self.payload = {"session_id":"next", "cwd":str(Path.cwd()), "prompt":"이어서"}
        self.fields = {"work":"현재 작업", "decision":"선택한 방법", "next":"검증할 항목"}

    def save(self):
        capture.checkpoint(self.fields, self.env)
        args, kwargs = self.run_api.call_args
        self.assertEqual(kwargs, {"agent_tools":True})
        self.run_api.return_value = {"fact":args[0]["facts"][0]}
        self.run_api.reset_mock()

    def test_scoped_once(self):
        self.save()
        self.assertFalse(capture.resume_once(dict(self.payload, session_id="original"), self.env))
        for field in ["AMEM_USER_ID", "ALPROUTER_API_KEY", "AMEM_WEAVE_RESUME", "AMEM_WRITE_CONSENT"]:
            self.assertFalse(capture.resume_once(self.payload, dict(self.env, **{field:"other"})))
        self.assertFalse(capture.resume_once(dict(self.payload, cwd=str(Path.home())), self.env))
        self.run_api.assert_not_called()
        content = capture.resume_once(self.payload, self.env)["hookSpecificOutput"]
        self.assertEqual(content["hookEventName"],"UserPromptSubmit")
        self.assertEqual(json.loads(content["additionalContext"].splitlines()[-1]),self.fields)
        self.assertFalse(capture.resume_once(self.payload, self.env))
        self.assertTrue(self.run_api.call_args.kwargs["agent_tools"])
        self.assertEqual(self.run_api.call_count,1)
        for p in Path.home().rglob("*"):
            if p.is_file():
                self.assertNotIn("현재 작업", p.read_text())

    def test_changed_or_forgotten_not_replayed(self):
        self.save()
        self.run_api.return_value["fact"]["content"] = '{"work":"other"}'
        self.assertFalse(capture.resume_once(self.payload,self.env))
        self.run_api.return_value = {"fact":None}
        self.assertFalse(capture.resume_once(self.payload,self.env))

    def test_age_bound_and_invalid_checkpoint(self):
        for val in ["", "x"*161, "unrelated\nnew directive", "api_key=fixture", "password=fixture"]:
            with self.assertRaises(ValueError):
                capture.checkpoint(dict(self.fields, work=val),self.env)
        self.run_api.assert_not_called()
        self.save()
        marker = next(Path.home().rglob("current"))
        os.utime(marker,(10,10))
        self.assertFalse(capture.resume_once(self.payload,self.env))
        self.run_api.assert_not_called()


if __name__ == "__main__":
    unittest.main()

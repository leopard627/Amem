"""Exercise plugin protocols with synthetic events and an isolated home."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import amem_activity as ui
import amem_capture


class ActivityTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.event = {"cwd": str(self.root), "session_id": "a-session", "prompt": "synthetic question"}
        env = patch.dict(os.environ, {"HOME": str(self.root), "AMEM_CAPTURE_ROOT": str(self.root),
                                     "AMEM_WRITE_CONSENT": "1", "AMEM_ACTIVITY_LANG": "ko",
                                     "AMEM_ACTIVITY": "messages", "AMEM_USER_ID": "fixture",
                                     "ALPROUTER_API_KEY": "fixture"}, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def capture(self, reply, event=None, host="codex", role="user"):
        stdin = io.TextIOWrapper(io.BytesIO(json.dumps(event or self.event).encode()))
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, "stdin", stdin), patch.object(sys, "argv", ["amem-capture", host, role]), \
                patch("amem_capture.AmemClient") as constructor, \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            mock = constructor.return_value.run
            if isinstance(reply, Exception):
                mock.side_effect = reply
            else:
                mock.return_value = reply
            amem_capture.main()
        self.assertNotIn("synthetic", stdout.getvalue() + stderr.getvalue())
        return json.loads(stdout.getvalue()), mock

    def test_handoff_and_activity_survive_together(self):
        note = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "Reviewed note"}}
        with patch("amem_capture.resume_once", return_value=note):
            result, _ = self.capture({"inserted": 1})
        self.assertEqual(result["hookSpecificOutput"], note["hookSpecificOutput"])
        self.assertIn("저장됨", result["systemMessage"])

    def test_confirmed_by_server(self):
        for value, label in [(1, "저장됨"), (0, "기존 기록 유지"), (True, "저장 미확인"), (None, "저장 미확인")]:
            result, mock = self.capture({"inserted": value, "topics": ["synthetic"]})
            self.assertEqual(result, {"systemMessage": "Amem · AlpRouter · 질문 " + label})
            mock.assert_called_once()
        result, mock = self.capture(TimeoutError("synthetic timeout"))
        self.assertIn("미확인", result["systemMessage"])
        mock.assert_called_once()
        self.assertFalse((self.root / ".amem-activity").exists())

    def test_skip_or_silent(self):
        for prompt in ("password=fixture", "a" * 2049):
            result, mock = self.capture(None, {**self.event, "prompt": prompt})
            mock.assert_not_called()
            self.assertIn("저장 제외", result["systemMessage"])
        output, mock = self.capture(None, {**self.event, "workspace_roots": [str(self.root), "/"]})
        self.assertEqual(output, {})
        mock.assert_not_called()
        del os.environ["AMEM_WRITE_CONSENT"]
        output, mock = self.capture(None)
        self.assertEqual(output, {})
        mock.assert_not_called()

    def test_no_change_by_default_or_for_other_hosts(self):
        self.assertEqual(self.capture({"inserted": 1}, host="cursor")[0], {"continue": True})
        del os.environ["AMEM_ACTIVITY"]
        self.assertEqual(self.capture({"inserted": 1})[0], {})
        self.assertEqual(ui.observe("codex", self.tool()), {})

    def test_local_is_explicit(self):
        os.environ["AMEM_BASE_URL"] = "http://127.0.0.1:8080/api/v1"
        result, _ = self.capture({"inserted": 1}, {**self.event, "last_assistant_message": "synthetic reply"},
                                 host="claude-code", role="assistant")
        self.assertEqual(result["systemMessage"], "Amem · 로컬 · 답변 저장됨")
        self.assertEqual(ui.destination("https://localhost.example.org"), "custom")

    def tool(self):
        return {**self.event, "hook_event_name": "PostToolUse", "tool_name": "mcp__amem__search_memory",
                "tool_response": {"content": [{"type": "text", "text": '{"results":[{"content":"synthetic"}]}'}]}}

    def test_mcp_result_is_local_and_scoped(self):
        del os.environ["AMEM_WRITE_CONSENT"]
        event = self.tool()
        with patch("amem_capture.AmemClient") as constructor:
            self.assertEqual(ui.observe("codex", event), {"systemMessage": "Amem · MCP · 검색 1건"})
            self.assertEqual(ui.observe("codex", {**event, "cwd": "/"}), {})
            self.assertEqual(ui.observe("codex", {**event, "tool_name": "mcp__other__search_memory"}), {})
            constructor.assert_not_called()
        for reply, expected in [({"isError": True, "results": []}, "unknown"), ("bad", "unknown"),
                                ({"structuredContent": {"results": []}}, 0)]:
            self.assertEqual(ui.observation({**event, "tool_response": reply}), ("search", expected))
        self.assertEqual(ui.observation({**event, "hook_event_name": "PostToolUseFailure"}), ("search", "unknown"))
        self.assertEqual(ui.observation({**event, "tool_name": "mcp__plugin_amem_amem__remember_fact",
                                         "tool_response": {"inserted": 1}}), ("fact", "save"))
        self.assertEqual(ui.observation({**event, "tool_name": "mcp__amem__read_memory",
                                         "tool_response": {"fact": None}}), ("read", 0))

    def test_file_minimization_isolation_and_expiry(self):
        os.environ["AMEM_ACTIVITY"] = "statusline"
        self.assertEqual(ui.observe("codex", self.tool()), {})
        path = ui.location("codex", self.event["session_id"])
        self.assertNotIn(self.event["session_id"], path.name)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(path.parent.stat().st_mode & 0o777, 0o700)
        self.assertEqual(json.loads(path.read_bytes())[1:], ["search", 1, "mcp"])
        self.assertIn("검색 1건", ui.recent("codex", "a-session")[0])
        for host, session in [("codex", "b-session"), ("claude-code", "a-session")]:
            self.assertEqual(ui.recent(host, session)[0], "최근 활동 없음")
        with patch.object(ui.time, "time", return_value=time.time()+901):
            self.assertEqual(ui.recent("codex", "a-session")[0], "최근 활동 없음")
        path.write_text(json.dumps([int(time.time()), "search", "synthetic", "mcp"]))
        self.assertNotIn("synthetic", ui.recent("codex", "a-session")[0])

    def test_bad_cache_cannot_block_capture(self):
        os.environ["AMEM_ACTIVITY"] = "statusline"
        (self.root / ".amem-activity").symlink_to(self.root)
        reply, mock = self.capture({"inserted": 1})
        mock.assert_called_once()
        self.assertEqual(reply, {})
        self.assertEqual(list(self.root.glob("*.json")), [])

    def test_clear_preserves_unrelated_files(self):
        os.environ["AMEM_ACTIVITY"] = "statusline"
        self.capture({"inserted": 1})
        path = ui.location("codex", "a-session")
        neighbor = path.parent / "other.json"
        neighbor.touch()
        ui.clear()
        self.assertFalse(path.exists())
        self.assertTrue(neighbor.exists())

    def test_codex_protocol(self):
        os.environ["AMEM_ACTIVITY"] = "statusline"
        self.capture({"inserted": 1})
        tool = ui.respond("tools/list", {})["tools"][0]
        entry = tool["_meta"]["openai/ui"]["entrypoints"][0]
        params = {"uri": entry["resourceUri"], "_meta": {"com.openai/codex-statusline-state": {
            "thread": {"id": "a-session", "name": "synthetic"}}}}
        result = ui.respond("resources/read", params)["contents"][0]
        tree = json.loads(result["text"])
        self.assertEqual(tree["children"][0]["props"]["color"], "success")
        self.assertIn("저장됨", tree["children"][1]["children"][0])
        self.assertNotIn("synthetic", result["text"])


if __name__ == "__main__":
    unittest.main()

"""The editor hook and stdio server have independent consent switches."""
from pathlib import Path
import os
import runpy
import sys
import unittest
from unittest.mock import patch
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]


class StdioTools(unittest.TestCase):
    def tools(self, extra):
        names = []
        class FakeMCP:
            def __init__(self, name):
                pass

            def tool(self):
                return lambda fn: names.append(fn.__name__)

        fake = ModuleType("mcp.server.fastmcp")
        fake.FastMCP = FakeMCP
        env = {"ALPROUTER_API_KEY": "fixture", "AMEM_SUBJECT_ID": "fixture", **extra}
        with patch.dict(os.environ, env, clear=True), patch.dict(sys.modules, {"mcp.server.fastmcp": fake}):
            runpy.run_path(str(ROOT / "mcp_server.py"))
        return names

    def test_capture_does_not_grant_stdio_permissions(self):
        for env in ({}, {"AMEM_WRITE_CONSENT": "1"}):
            self.assertEqual(self.tools(env), ["search_memory", "read_memory"])

    def test_opt_in_grants_write_and_preview_only(self):
        self.assertEqual(self.tools({"AMEM_MCP_WRITE_CONSENT": "1"}),
                         ["search_memory", "read_memory", "remember_fact", "preview_forget"])

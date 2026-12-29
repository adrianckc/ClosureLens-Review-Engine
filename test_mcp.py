"""Exercise the installed optional MCP server using the official stdio client."""

import json
import sys
from copy import deepcopy
from pathlib import Path
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from closurelens_review import analyze, __version__
from closurelens_review.mcp_server import DEMO_NAMES, evaluate, _demo_cases
from closurelens_review.reader import LIMIT

ROOT = Path(__file__).resolve().parent
EXPECTED_TOOLS = {"list_demo_cases", "review_case", "compare_cutoffs", "list_blockers", "verify_citations"}


def assert_structured(test, result):
    test.assertFalse(result.isError, result.content)
    test.assertIsInstance(result.structuredContent, dict)
    return result.structuredContent


class AdapterBoundaries(TestCase):
    def test_demo_bundle_equals_original_examples(self):
        cases = _demo_cases()
        self.assertEqual(set(cases), set(DEMO_NAMES))
        for key, name in DEMO_NAMES.items():
            self.assertEqual(cases[key], json.loads((ROOT / "examples" / name).read_text(encoding="utf-8")))

    def test_adapter_does_not_mutate_or_autoapprove(self):
        data = _demo_cases()["late-evidence"]
        old = deepcopy(data)
        for op in EXPECTED_TOOLS - {"list_demo_cases"}:
            result = evaluate(op, case=data, allow_case_json=True)
            self.assertTrue(result["human_approval_required"])
            self.assertFalse(result["operational_approval_granted"])
        self.assertEqual(data, old)

    def test_payload_and_output_limits(self):
        with self.assertRaisesRegex(ValueError, "Case object"):
            evaluate("review_case", case={"x": "A" * LIMIT}, allow_case_json=True)
        with patch("closurelens_review.mcp_server.OUTPUT_LIMIT", 10):
            with self.assertRaisesRegex(ValueError, "output limits"):
                evaluate("verify_citations", example="late-evidence")

    def test_reject_unknown_demo_and_duplicate_choice(self):
        for name in ("../README.md", "C:/Users/test", "https://example.invalid"):
            with self.assertRaisesRegex(ValueError, "Unknown synthetic"):
                evaluate("review_case", example=name)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            evaluate("review_case", example="late-evidence", case={})


class StdioProtocol(IsolatedAsyncioTestCase):
    async def test_installed_default_end_to_end(self):
        params = StdioServerParameters(command=sys.executable, args=["-I", "-m", "closurelens_review.mcp_server"])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                init = await session.initialize()
                self.assertEqual(init.serverInfo.name, "closurelens-review")
                tools = (await session.list_tools()).tools
                self.assertEqual({t.name for t in tools}, EXPECTED_TOOLS)
                for t in tools:
                    self.assertTrue(t.annotations.readOnlyHint)
                    self.assertTrue(t.annotations.idempotentHint)
                    self.assertFalse(t.annotations.destructiveHint)
                    self.assertFalse(t.annotations.openWorldHint)
                    self.assertNotIn("path", t.inputSchema.get("properties", {}))
                    self.assertIsNotNone(t.outputSchema)
                self.assertFalse((await session.list_resources()).resources)
                listing = assert_structured(self, await session.call_tool("list_demo_cases"))
                self.assertFalse(listing["case_json_enabled"])
                self.assertEqual({c["id"] for c in listing["examples"]}, set(DEMO_NAMES))
                for key, name in DEMO_NAMES.items():
                    payload = json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))
                    expected = analyze(payload)
                    with self.subTest(example=key):
                        outputs = {}
                        for op in sorted(EXPECTED_TOOLS - {"list_demo_cases"}):
                            result = assert_structured(self, await session.call_tool(op, {"example": key}))
                            self.assertEqual(result["case_id"], expected["case_id"])
                            self.assertEqual(result["engine_release"], __version__)
                            self.assertTrue(result["human_approval_required"])
                            self.assertFalse(result["operational_approval_granted"])
                            outputs[op] = result["result"]
                        self.assertEqual(outputs["review_case"]["metrics"], expected["metrics"])
                        self.assertEqual(outputs["review_case"]["gates"], expected["gates"])
                        self.assertEqual(outputs["compare_cutoffs"]["changes"], expected["changes"])
                        self.assertEqual(outputs["compare_cutoffs"]["previous"]["claims"], expected["previous"]["claims"])
                        self.assertEqual(outputs["compare_cutoffs"]["current"]["claims"], expected["claims"])
                        self.assertEqual(outputs["list_blockers"]["current_blockers"], expected["blockers"])
                        self.assertEqual(outputs["list_blockers"]["holds"], expected["review"]["holds"])
                        self.assertEqual(outputs["verify_citations"]["judgments"], expected["trace"]["judgments"])
                        self.assertEqual(outputs["verify_citations"]["missing"], expected["trace"]["missing"])
                        self.assertEqual(outputs["verify_citations"]["facts"], expected["trace"]["facts"])
                default_denied = await session.call_tool("review_case", {"case": _demo_cases()["late-evidence"]})
                self.assertTrue(default_denied.isError)
                self.assertIn("disabled", default_denied.content[0].text)
                for arguments in ({}, {"example": "../README.md"}, {"example": "late-evidence", "case": {}}):
                    self.assertTrue((await session.call_tool("review_case", arguments)).isError)

    async def test_operator_enabled_explicit_case_and_redacted_error(self):
        params = StdioServerParameters(
            command=sys.executable, args=["-I", "-m", "closurelens_review.mcp_server", "--allow-case-json"]
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listing = assert_structured(self, await session.call_tool("list_demo_cases"))
                self.assertTrue(listing["case_json_enabled"])
                case = _demo_cases()["late-evidence"]
                result = assert_structured(self, await session.call_tool("review_case", {"case": case}))
                self.assertEqual(result["input_kind"], "operator-enabled-case")
                self.assertEqual(result["result"]["metrics"], {"Claims": 2, "Supported": 1, "Changed": 1, "Blockers": 2})
                self.assertFalse(result["operational_approval_granted"])
                invalid = await session.call_tool("review_case", {"case": {"secret": "TEST-DO-NOT-ECHO"}})
                self.assertTrue(invalid.isError)
                self.assertNotIn("TEST-DO-NOT-ECHO", invalid.content[0].text)
                subsequent = assert_structured(self, await session.call_tool("review_case", {"example": "clean-control"}))
                self.assertEqual(subsequent["input_kind"], "bundled-synthetic")


if __name__ == "__main__":
    import unittest
    unittest.main()

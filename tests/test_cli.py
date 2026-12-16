"""Unit tests for the CLI entrypoint."""

import contextlib
import io
import json
import unittest
from pathlib import Path

from patent_matchmaker.cli import main


class TestCli(unittest.TestCase):
    def test_demo_markdown_command(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["demo", "--format", "markdown"])
        self.assertEqual(code, 0)
        self.assertIn("ITB-PAT-2026-001", stdout.getvalue())

    def test_match_json_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([
                "match",
                "--query", "biodegradable palm oil hydraulic lubricant",
                "--top-k", "2",
                "--format", "json",
            ])
        self.assertEqual(code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertGreaterEqual(len(payload), 1)
        self.assertEqual(payload[0]["asset"]["id"], "UI-PAT-2026-004")

    def test_brief_from_need_file(self) -> None:
        need_path = Path(__file__).resolve().parent.parent / "data" / "sample_need.json"
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["brief", "--need-file", str(need_path), "--format", "json"])
        self.assertEqual(code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["need"]["company"], "PT Energi Hijau Nusantara")
        self.assertEqual(payload["matches"][0]["asset"]["id"], "ITB-PAT-2026-001")

    def test_catalog_list_filtered(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["catalog", "--type", "prototype", "--min-trl", "7"])
        self.assertEqual(code, 0)
        self.assertIn("ITB-RES-2026-003", stdout.getvalue())

    def test_missing_query_returns_error_code(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = main(["match"])
        self.assertEqual(code, 2)
        self.assertIn("Provide either --query or --need-file", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

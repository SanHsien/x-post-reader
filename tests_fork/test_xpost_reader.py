from __future__ import annotations

import argparse
import contextlib
import io
import json
import py_compile
import runpy
import sys
import tempfile
import types
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scripts"))

import check_divergence
import check_links
import xpost


class XPostReaderTests(unittest.TestCase):
    def test_parse_ref_variants(self) -> None:
        self.assertEqual(xpost.parse_ref("https://x.com/openai/status/1234567890123"), ("openai", "1234567890123"))
        self.assertEqual(xpost.parse_ref("https://mobile.twitter.com/foo/status/9876543210987"), ("foo", "9876543210987"))
        self.assertEqual(xpost.parse_ref("1234567890123"), (None, "1234567890123"))
        self.assertEqual(xpost.parse_ref("not-a-tweet"), (None, None))

    def test_validate_api_url_blocks_disallowed_schemes_and_hosts(self) -> None:
        self.assertEqual(
            xpost._validate_api_url("https://api.fxtwitter.com/i/status/1234567890123"),
            "https://api.fxtwitter.com/i/status/1234567890123",
        )
        for bad in (
            "http://api.fxtwitter.com/i/status/1234567890123",
            "file:///etc/passwd",
            "https://127.0.0.1/admin",
            "https://evil.example/api.fxtwitter.com",
        ):
            with self.subTest(url=bad), self.assertRaises(urllib.error.URLError):
                xpost._validate_api_url(bad)

    def test_redirect_handler_blocks_off_allowlist_target(self) -> None:
        handler = xpost._AllowlistedRedirectHandler()
        req = urllib.request.Request("https://api.fxtwitter.com/i/status/1234567890123")
        with self.assertRaises(urllib.error.URLError):
            handler.redirect_request(req, None, 302, "Found", {}, "https://127.0.0.1/secret")
        redirected = handler.redirect_request(
            req, None, 302, "Found", {}, "https://api.vxtwitter.com/i/status/1234567890123"
        )
        self.assertEqual(redirected.full_url, "https://api.vxtwitter.com/i/status/1234567890123")

    def test_encode_handle_prevents_path_injection(self) -> None:
        self.assertEqual(xpost._encode_handle("@foo/bar?x=1"), "foo%2Fbar%3Fx%3D1")

    def test_v1_tweet_falls_back_to_vxtwitter(self) -> None:
        calls: list[str] = []

        def fake_get_json(url: str, timeout: int = 30) -> dict:
            calls.append(url)
            if urllib.parse.urlsplit(url).hostname == "api.fxtwitter.com":
                raise urllib.error.URLError("fx down")
            return {"tweet": {"id": "1234567890123", "text": "hello"}}

        with mock.patch.object(xpost, "get_json", side_effect=fake_get_json):
            src, tweet = xpost.v1_tweet("https://x.com/test/status/1234567890123")
        self.assertEqual(src, "vxtwitter")
        self.assertEqual(tweet["text"], "hello")
        self.assertEqual(len(calls), 2)

    def test_api_errors_are_one_line_with_the_reason(self) -> None:
        body = io.BytesIO(b'{"code":503,"message":"search is unavailable"}')
        error = urllib.error.HTTPError(xpost.V2, 503, "Service Unavailable", {}, body)
        with mock.patch.object(xpost._OPENER, "open", side_effect=error), self.assertRaises(SystemExit) as caught:
            xpost.main(["search", "x"])
        self.assertEqual(str(caught.exception), "error: HTTP 503 Service Unavailable: search is unavailable")
        for failure in (urllib.error.URLError("no route"), TimeoutError("timed out")):
            with mock.patch.object(xpost._OPENER, "open", side_effect=failure), self.assertRaises(SystemExit) as caught:
                xpost.main(["user", "x"])
            self.assertTrue(str(caught.exception).startswith("error: "))

    def test_mcp_tools_that_return_a_cursor_accept_it(self) -> None:
        class FakeMCP:
            def __init__(self, _name: str) -> None: ...

            def tool(self):
                return lambda function: function

        fastmcp = types.SimpleNamespace(FastMCP=FakeMCP)
        fakes = {"mcp": types.ModuleType("mcp"), "mcp.server": types.ModuleType("mcp.server"), "mcp.server.fastmcp": fastmcp}
        with mock.patch.dict(sys.modules, fakes):
            server = runpy.run_path(str(ROOT / "mcp" / "server.py"))
        for name, ref in (("get_replies", "1234567890123"), ("get_timeline", "a"), ("get_followers", "a"),
                          ("get_following", "a"), ("search", "q"), ("search_users", "q")):
            with self.subTest(tool=name), mock.patch.object(xpost, "get_json", return_value={}) as api:
                server[name](ref, cursor="A|b=")
                self.assertIn("cursor=A%7Cb%3D", api.call_args.args[0])

    def test_error_without_a_readable_body_keeps_the_status(self) -> None:
        for body in (b"<html>", b"[]", b'{"message": 5}'):
            error = urllib.error.HTTPError(xpost.V2, 500, "Oops", {}, io.BytesIO(body))
            with mock.patch.object(xpost._OPENER, "open", side_effect=error), \
                    self.assertRaises(urllib.error.HTTPError) as caught:
                xpost.get(xpost.V2)
            self.assertEqual((caught.exception.code, caught.exception.reason), (500, "Oops"))

    def test_every_command_that_prints_a_cursor_accepts_it(self) -> None:
        for argv in (["replies", "1234567890123"], ["timeline", "a"], ["media", "a"], ["followers", "a"],
                     ["following", "a"], ["search", "q"], ["search-users", "q"]):
            page = {"cursor": {"bottom": "A|b="}}
            with self.subTest(command=argv[0]), mock.patch.object(xpost, "get_json", return_value=page) as api:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    xpost.main(argv)
                    self.assertNotIn("cursor=", api.call_args.args[0])
                    xpost.main([*argv, "--cursor", "A|b="])
                self.assertIn("--cursor A|b=", out.getvalue())
                self.assertIn("cursor=A%7Cb%3D", api.call_args.args[0])

    def test_cmd_replies_handles_missing_root_status(self) -> None:
        buf = io.StringIO()
        with (
            mock.patch.object(xpost, "get_json", return_value={"status": None, "thread": [], "replies": []}),
            contextlib.redirect_stdout(buf),
        ):
            xpost.cmd_replies(argparse.Namespace(ref="1234567890123", count=5, cursor=None))
        self.assertIn("(unavailable)", buf.getvalue())

    def test_cmd_batch_closes_file_and_handles_invalid_ref(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "urls.txt"
            p.write_text("bad-ref\n", encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                xpost.cmd_batch(argparse.Namespace(file=str(p)))
        self.assertIn("[bad-ref]", buf.getvalue())

    def test_python_files_compile_cleanly(self) -> None:
        for rel in ("scripts/xpost.py", "mcp/server.py"):
            with self.subTest(file=rel):
                py_compile.compile(str(ROOT / rel), doraise=True)

    def test_upstream_baseline_and_skill_frontmatter(self) -> None:
        data = json.loads((ROOT / "tools" / "upstream_baseline.json").read_text(encoding="utf-8"))
        self.assertTrue(data["repo"].startswith("https://github.com/"))
        self.assertTrue(data["repo"].endswith(".git"))
        self.assertEqual(len(data["reviewed_through"]), 40)
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---"))
        self.assertIn("name: x-post-reader", skill)

    def test_check_links_and_divergence_pass(self) -> None:
        self.assertEqual(check_links.main(ROOT), 0)
        with mock.patch.object(sys, "argv", ["check_divergence.py"]):
            self.assertEqual(check_divergence.main(), 0)


if __name__ == "__main__":
    unittest.main()

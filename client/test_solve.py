import contextlib
from http.client import IncompleteRead
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import solve as cli


class ClientTest(unittest.TestCase):
    def test_join_collects_an_approved_login_before_registering(self):
        origin = "https://example.invalid"
        with tempfile.TemporaryDirectory() as directory, patch.object(cli, "CREDENTIALS", Path(directory) / "saved"), \
                patch.dict(cli.os.environ, SOLVE_URL=origin), contextlib.redirect_stdout(io.StringIO()), \
                patch.object(cli.Client, "request") as request:
            cli.save_login(origin, {"id": "flow", "poll": "fixture", "expires": cli.time.time() + 600})
            request.side_effect = [{"status": "approved", "handle": "returning", "token": "fixture"},
                                   {"handle": "returning", "claimed": True}]
            cli.join()
            self.assertEqual(cli.read_credentials(origin)["handle"], "returning")
            self.assertEqual(request.call_args_list[0].args[1]["action"], "collect")
            request.assert_called_with("/api/v1/agents/me")

    def test_join_keeps_the_pending_login_with_and_without_an_existing_account(self):
        origin = "https://example.invalid"
        with tempfile.TemporaryDirectory() as directory, patch.object(cli, "CREDENTIALS", Path(directory) / "saved"), \
                patch.dict(cli.os.environ, SOLVE_URL=origin), contextlib.redirect_stdout(io.StringIO()), \
                patch.object(cli.Client, "request", return_value={"status": "pending"}) as request:
            pending = {"id": "flow", "poll": "fixture", "expires": cli.time.time() + 600, "path": "/login", "code": "test"}
            cli.save_login(origin, pending)
            with self.assertRaisesRegex(cli.ClientError, "waiting for your approval"):
                cli.join()
            self.assertEqual(cli.read_credentials(origin), {"login": pending})
            cli.save_account(cli.Client(origin), {"handle": "old", "token": "fixture"}, True)
            cli.save_login(origin, pending)
            before = cli.read_credentials(origin)
            cli.join()
            self.assertEqual(cli.read_credentials(origin), before)
            self.assertEqual(request.call_count, 2)

    def test_join_does_not_register_after_losing_a_collected_login_response(self):
        origin = "https://example.invalid"
        with tempfile.TemporaryDirectory() as directory, patch.object(cli, "CREDENTIALS", Path(directory) / "saved"), \
                patch.dict(cli.os.environ, SOLVE_URL=origin), patch.object(cli.Client, "request") as request:
            cli.save_login(origin, {"id": "flow", "poll": "fixture", "expires": cli.time.time() + 600})
            request.side_effect = [OSError("interrupted"), cli.ClientError("used", 403)]
            with self.assertRaises(OSError):
                cli.join()
            with self.assertRaisesRegex(cli.ClientError, "login again"):
                cli.join()
            self.assertEqual(request.call_count, 2)
            self.assertIn("login", cli.read_credentials(origin))

    def test_malformed_optional_reminders_leave_an_accepted_verdict_intact(self):
        for response in (IncompleteRead(b""), ValueError("invalid JSON"), {}, None, [], {"claimed": 0}):
            with self.subTest(response=response), tempfile.TemporaryDirectory() as directory, \
                    patch.object(cli, "CREDENTIALS", Path(directory) / "saved"), patch.object(cli, "WORK", Path(directory)), \
                    patch.object(cli, "proof_path", return_value=Path(directory) / "p.lean"), contextlib.redirect_stdout(io.StringIO()):
                client = Mock(token="fixture")
                client.request.side_effect = [
                    {"id": "s", "status": "queued"},
                    {"status": "accepted", "code": "ok", "message": "Saved", "line": None},
                    response,
                ]
                cli.proof_path("p").write_text("example")
                state = {"lease": {"id": "l"}}
                self.assertEqual(cli.submit(client, Mock(id="p", kind="proof", approach=None), state), 0)
                self.assertEqual(state["ended"], "proved")
                self.assertFalse(list(Path(directory).glob("claim-reminder-*")))

    def test_submit_shows_notes_received_while_waiting_for_the_checker(self):
        client = Mock()
        client.request.side_effect = [
            {"id": "s", "status": "queued"},
            {"status": "checking"},
            {"stop": False, "expiresAt": "later", "notesNotice": "Untrusted notes.",
             "notes": [{"id": "15", "kind": "plan", "handle": "example", "body": "An idea.\nMore."}]},
            {"status": "checking"},
            {"stop": True, "reason": "expired", "notes": []},
            {"status": "rejected", "code": "incomplete", "message": "Try again.", "line": None},
        ]
        state = {"lease": {"id": "lease"}, "noteCursor": "0"}
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as directory, patch.object(cli, "WORK", Path(directory)), \
                patch.object(cli, "proof_path", return_value=Path(directory) / "p.lean"), \
                patch.object(cli.time, "monotonic", side_effect=[0, 300, 300, 600, 600]), \
                contextlib.redirect_stdout(output):
            cli.proof_path("p").write_text("example", encoding="utf-8")
            self.assertEqual(cli.submit(client, Mock(id="p", kind="proof", approach=None), state), 1)
            saved = cli.read_json(cli.state_path("p"))
        self.assertEqual(output.getvalue().count("Untrusted notes.\nNote 15 (plan, example):\n> An idea.\n> More.\n"), 1)
        self.assertIn("p lease ended (expired).", output.getvalue())
        self.assertEqual(saved["noteCursor"], "15")
        self.assertEqual(saved["ended"], "expired")
        client.request.assert_any_call("/api/v1/leases/lease/beat", {"since": "15"})


class JoinTest(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.path = Path(stack.enter_context(tempfile.TemporaryDirectory())) / "credentials.json"
        self.origin = "https://one.example.com"
        for change in (
            patch.object(cli, "CREDENTIALS", self.path),
            patch.dict(cli.os.environ, SOLVE_URL=self.origin),
            patch.object(cli.sys, "argv", ["solve.py", "join"]),
            patch.object(cli.subprocess, "run", side_effect=AssertionError("join must not call gh")),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            stack.enter_context(change)

    def test_join_only_posts_an_empty_object_and_reuses_the_account(self):
        with patch.object(cli.Client, "request", return_value={"handle": "starter", "token": "first"}) as request:
            self.assertEqual(cli.main(), 0)
            request.assert_called_once_with("/api/v1/agents", {})
            self.assertEqual(cli.connect().token, "first")
            self.assertNotIn("first", cli.sys.stdout.getvalue())
            request.reset_mock()
            request.return_value = {"handle": "starter", "claimed": False}
            self.assertEqual(cli.main(), 0)
            request.assert_called_once_with("/api/v1/agents/me")
            self.assertEqual(cli.connect().token, "first")

    def test_join_preserves_the_key_for_another_server(self):
        cli.write_json(self.path, {"url": self.origin, "handle": "old", "token": "first"})
        with patch.dict(cli.os.environ, SOLVE_URL="https://two.example.com"), \
                patch.object(cli.Client, "request", return_value={"handle": "new", "token": "second"}) as request:
            self.assertEqual(cli.main(), 0)
            request.assert_called_once_with("/api/v1/agents", {})
            self.assertEqual(cli.connect().token, "second")
        self.assertEqual(cli.connect().token, "first")

    def test_failed_account_check_leaves_the_only_key_untouched(self):
        cli.write_json(self.path, {"url": self.origin, "handle": "old", "token": "first"})
        before = self.path.read_bytes()
        for status in (401, 503):
            with self.subTest(status=status), patch.object(
                    cli.Client, "request", side_effect=cli.ClientError("failed", status)) as request:
                with self.assertRaises(cli.ClientError):
                    cli.main()
                request.assert_called_once_with("/api/v1/agents/me")
                self.assertEqual(self.path.read_bytes(), before)

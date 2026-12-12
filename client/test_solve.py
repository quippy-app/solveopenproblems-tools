import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import solve as cli


class ClientTest(unittest.TestCase):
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

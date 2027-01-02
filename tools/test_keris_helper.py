import unittest
from unittest.mock import patch
import keris_helper


@patch("keris_helper.subprocess.run")
class KerisTests(unittest.TestCase):
    def setUp(self):
        self.profile = {"mode": "ssh", "key": "/id.pub"}
        self.config = {"keris": "/keris", "subject": "github:123", "login": "dev",
                       "ssh_keygen": "/bin/ssh-keygen",
                       "services": {name + ".elide.dev": self.profile for name in ("rbc", "bes", "rdl", "rbe")}}

    def test_read(self, run):
        run.return_value.stdout = "a.b.c\n"
        result = keris_helper.credentials("https://rbc.elide.dev:443/service", self.config, 0)
        self.assertEqual(result["expires"], "1970-01-01T00:04:00Z")
        self.assertEqual(result["headers"]["Authorization"], ["Bearer a.b.c"])
        self.assertIn("https://rbc.elide.dev", run.call_args.args[0])

    def test_scoping(self, run):
        for uri in ("http://rbc.elide.dev", "https://rbc.elide.dev:444", "https://bes.elide.dev",
                    "https://rdl.elide.dev", "https://rbe.elide.dev", "https://rbc.elide.dev.evil",
                    "https://rbc.elide.dev@other", "https://other@rbc.elide.dev"):
            with self.assertRaises(ValueError):
                keris_helper.credentials(uri, self.config, 0)
        run.assert_not_called()

    def test_bound(self, run):
        self.profile.update(mode="device", certificate="/leaf.pem", key="/wrapped")
        run.return_value.stdout = "a.b.c"
        keris_helper.credentials("grpcs://bes.elide.dev", self.config, 0)
        self.assertIn("se:/wrapped", run.call_args.args[0])
        self.assertIn("--client-cert", run.call_args.args[0])
        run.return_value.stdout = "a.b.c\nx: injected"
        with self.assertRaises(ValueError):
            keris_helper.credentials("grpcs://bes.elide.dev", self.config, 0)

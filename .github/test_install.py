"""Exercise the action offline with a disposable installer and release pins."""

from contextlib import ExitStack
from hashlib import sha256
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import install  # noqa: E402

BAZEL = f"#!/bin/sh\necho bazel {install.VERSION}\n".encode()
RUNTIME = (
    b"""set -eu
test "$1" = --github-actions
test "$2" = --no-path
test "$3" = --no-telemetry
test "$4" = --prefix
test "$HOME" = "$TMPDIR"
test "$HOME" = "$PWD"
mkdir -p "$5/bin"
cat > "$5/bin/bazel" <<'EOF'
"""
    + BAZEL
    + b"""EOF
chmod +x "$5/bin/bazel"
"""
)


class SetupTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(
            stack.enter_context(TemporaryDirectory(prefix="banda test "))
        ).resolve()
        self.output = self.root / "output"
        self.path = self.root / "path"
        stack.enter_context(
            patch.dict(
                os.environ,
                {
                    "BANDA_VERSION": install.VERSION,
                    "BANDA_LIBC": "auto",
                    "RUNNER_TEMP": str(self.root),
                    "GITHUB_OUTPUT": str(self.output),
                    "GITHUB_PATH": str(self.path),
                },
            )
        )
        stack.enter_context(patch.object(install, "RELEASE", self.root))
        stack.enter_context(patch.object(install.sys, "platform", "linux"))
        stack.enter_context(
            patch.object(install.platform, "machine", return_value="x86_64")
        )
        self.installer = RUNTIME + b'test "$#" = 5\n'
        self.download = stack.enter_context(
            patch.object(
                install,
                "download",
                side_effect=lambda path, env: path.write_bytes(self.installer),
            )
        )
        self.pin()

    def pin(self, musl=False):
        assets = ["linux-x86_64", "linux-x86_64-musl"]
        checksums = [sha256(BAZEL).hexdigest(), "0" * 64]
        if musl:
            checksums.reverse()
        (self.root / "SHA256SUMS").write_text(
            sha256(self.installer).hexdigest()
            + "  banda-install.exe\n"
            + "".join(
                f"{digest}  bazel-9.4.0-trufflestar-native-{target}\n"
                for digest, target in zip(checksums, assets)
            )
        )

    def test_setup_in_isolated_prefix(self):
        install.install()
        bin_dir = Path(self.path.read_text().strip())
        self.assertIn(self.root, bin_dir.parents)
        self.assertEqual((bin_dir / "bazel").read_bytes(), BAZEL)
        self.assertEqual(
            self.output.read_text().splitlines(),
            [
                f"path={bin_dir / 'bazel'}",
                f"version={install.VERSION}",
                f"sha256={sha256(BAZEL).hexdigest()}",
            ],
        )

    def test_static_requires_musl_bytes(self):
        os.environ.update(BANDA_VERSION="v" + install.VERSION, BANDA_LIBC="musl")
        self.installer = RUNTIME + b'test "$6" = --libc=musl\n'
        self.pin()
        with patch.object(install.subprocess, "check_output") as execute:
            with self.assertRaisesRegex(ValueError, "Installed bazel SHA-256"):
                install.install()
            execute.assert_not_called()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.output.exists())
        self.pin(musl=True)
        install.install()

    def test_reject_altered_installer_before_execution(self):
        self.installer += b"exit 1\n"
        with patch.object(install.subprocess, "run") as execute:
            with self.assertRaisesRegex(ValueError, "installer SHA-256"):
                install.install()
            execute.assert_not_called()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.output.exists())

    def test_reject_unsupported_inputs_before_fetch(self):
        for key, value in (
            ("BANDA_VERSION", "../other"),
            ("BANDA_LIBC", "musl\n--interactive"),
        ):
            with patch.dict(os.environ, {key: value}), self.assertRaises(ValueError):
                install.install()
        with patch.object(install.platform, "machine", return_value="aarch64"):
            self.assertEqual(install.targets(install.VERSION, "auto"), ["linux-arm64"])
            with self.assertRaises(ValueError):
                install.targets(install.VERSION, "musl")
        self.download.assert_not_called()

    def test_reject_symlink_and_duplicate_pin(self):
        sums = self.root / "SHA256SUMS"
        link = self.root / "bazel"
        link.symlink_to(sums)
        with self.assertRaises(ValueError):
            install.digest(link)
        sums.write_text(sums.read_text() * 2)
        with self.assertRaises(ValueError):
            install.install()
        self.download.assert_not_called()

    def test_action_and_download_use_the_same_release(self):
        config = Path(__file__).resolve().parents[1] / "action.yml"
        self.assertIn(f"    default: {install.VERSION}\n", config.read_text())
        self.assertEqual(
            install.URL,
            f"https://github.com/elide-dev/banda/releases/download/v{install.VERSION}/banda-install.exe",
        )


if __name__ == "__main__":
    unittest.main()

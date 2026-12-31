"""Exercise the action offline with a disposable installer and release pins."""

from contextlib import ExitStack
from hashlib import sha256
import io
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import install  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VERSION = "9.4.0-trufflestar.11"
OLDER = "9.3.3-trufflestar.4"
ASSETS = ["linux-x86_64", "linux-x86_64-musl"]


def bazel(version):
    return f"#!/bin/sh\necho bazel {version}\n".encode()


def runtime(version):
    return (
        b"""set -eu
test "$1" = --github-actions
test "$2" = --no-path
test "$3" = --no-telemetry
test "$4" = --prefix
test "$HOME" = "$TMPDIR"
test "$HOME" = "$PWD"
case "$5" in "$HOME"/*) exit 1 ;; esac
mkdir -p "$5/bin" "$5/share/banda"
echo notice > "$5/share/banda/NOTICE.txt"
cat > "$5/bin/bazel" <<'EOF'
"""
        + bazel(version)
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
        self.temp = self.root / "temp"
        self.temp.mkdir()
        self.output = self.root / "output"
        self.path = self.root / "path"
        stack.enter_context(
            patch.dict(
                os.environ,
                {
                    "BANDA_VERSION": VERSION,
                    "BANDA_LIBC": "auto",
                    "BANDA_CACHE": "true",
                    "BANDA_CACHE_HIT": "",
                    "RUNNER_TEMP": str(self.temp),
                    "GITHUB_OUTPUT": str(self.output),
                    "GITHUB_PATH": str(self.path),
                },
            )
        )
        stack.enter_context(patch.object(install, "RELEASES", self.root / "releases"))
        stack.enter_context(patch.object(install.sys, "platform", "linux"))
        stack.enter_context(
            patch.object(install.platform, "machine", return_value="x86_64")
        )
        stack.enter_context(patch.object(install, "glob", return_value=[]))
        self.stdout = stack.enter_context(
            patch.object(install.sys, "stdout", io.StringIO())
        )
        self.installers = {
            VERSION: runtime(VERSION) + b'test "$#" = 5\n',
            OLDER: runtime(OLDER) + b'test "$#" = 5\n',
        }
        self.urls = []

        def download(path, url, env):
            self.urls.append(url)
            path.write_bytes(self.installers[url.split("/")[-2][1:]])

        self.download = stack.enter_context(
            patch.object(install, "download", side_effect=download)
        )
        self.pin(VERSION)
        self.pin(OLDER)

    def pin(self, version, musl=False):
        checksums = [sha256(bazel(version)).hexdigest(), "0" * 64]
        if musl:
            checksums.reverse()
        base = version.partition("-")[0]
        folder = self.root / "releases" / f"v{version}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "SHA256SUMS").write_text(
            sha256(self.installers[version]).hexdigest()
            + "  banda-install.exe\n"
            + "".join(
                f"{digest}  bazel-{base}-trufflestar-native-{target}\n"
                for digest, target in zip(checksums, ASSETS)
            )
        )

    def outputs(self):
        lines = self.output.read_text().splitlines()
        self.output.unlink()
        return dict(line.split("=", 1) for line in lines)

    def setup(self, **env):
        with patch.dict(os.environ, env):
            install.install()
        return self.outputs()

    def test_setup_in_isolated_prefix(self):
        result = self.setup()
        bin_dir = Path(self.path.read_text().strip())
        self.assertIn(self.temp, bin_dir.parents)
        self.assertEqual((bin_dir / "bazel").read_bytes(), bazel(VERSION))
        self.assertEqual(
            result,
            {
                "path": str(bin_dir / "bazel"),
                "version": VERSION,
                "sha256": sha256(bazel(VERSION)).hexdigest(),
                "cache-hit": "false",
                "save": "true",
            },
        )
        # Only the installation remains, so the saved cache holds nothing else.
        self.assertEqual(os.listdir(self.temp), ["banda"])
        self.assertEqual(os.listdir(self.temp / "banda"), [bin_dir.parent.name])

    def test_selected_version_uses_its_own_release_and_cache(self):
        install.prepare()
        latest = self.outputs()
        with patch.dict(os.environ, BANDA_VERSION="v" + OLDER):
            install.prepare()
            older = self.outputs()
            result = self.setup()
        self.assertEqual(result["version"], OLDER)
        self.assertEqual(result["sha256"], sha256(bazel(OLDER)).hexdigest())
        self.assertEqual(
            self.urls,
            [f"{install.DOWNLOADS}/v{OLDER}/banda-install.exe"],
        )
        self.assertEqual(result["path"], older["prefix"] + "/bin/bazel")
        self.assertNotEqual(latest["key"], older["key"])
        self.assertNotEqual(latest["prefix"], older["prefix"])
        self.assertEqual(latest["cache"], "true")
        self.assertEqual(latest["script"], str(Path(install.__file__).resolve()))

    def test_cache_key_follows_platform_libc_and_pins(self):
        def key(**env):
            with patch.dict(os.environ, env):
                install.prepare()
            return self.outputs()["key"]

        glibc = key()
        self.assertRegex(glibc, rf"^banda-{VERSION}-linux-x86_64-[a-f0-9]{{16}}$")
        self.assertEqual(glibc, key(BANDA_VERSION="v" + VERSION))
        self.assertRegex(key(BANDA_LIBC="musl"), "-linux-x86_64-musl-")
        with patch.object(install, "glob", side_effect=[["/lib/ld-musl"], []]):
            self.assertRegex(key(), "-linux-x86_64-musl-")
        self.pin(VERSION, musl=True)
        self.assertEqual(glibc, key())
        self.installers[VERSION] += b"true\n"
        self.pin(VERSION)
        self.assertNotEqual(glibc, key())
        for platform, cpu in (("linux", "aarch64"), ("darwin", "arm64")):
            with patch.object(install.sys, "platform", platform), patch.object(
                install.platform, "machine", return_value=cpu
            ), patch.object(install, "pin", return_value="1" * 64):
                self.assertRegex(key(), f"-{platform}-arm64-")
        with patch.dict(os.environ, BANDA_CACHE="false"):
            install.prepare()
            self.assertEqual(self.outputs()["cache"], "false")
            self.assertEqual(self.setup()["save"], "false")

    def test_restored_cache_is_verified_and_reused(self):
        fresh = self.setup()
        self.download.reset_mock()
        result = self.setup(BANDA_CACHE_HIT="true")
        self.download.assert_not_called()
        self.assertEqual(
            result, {**fresh, "cache-hit": "true", "save": "false"}
        )
        self.assertIn("restored from the cache", self.stdout.getvalue())
        # A second use in one job without a cache hit reuses the directory.
        result = self.setup()
        self.download.assert_not_called()
        self.assertEqual(result["cache-hit"], "false")

    def test_tampered_cache_is_replaced_and_not_saved(self):
        fresh = self.setup()
        target = Path(fresh["path"])
        prefix = target.parents[1]

        def altered():
            target.write_bytes(bazel(VERSION) + b"echo altered\n")

        def planted():
            (target.parent / "git").write_bytes(b"#!/bin/sh\n")

        def linked():
            (prefix / "share" / "banda" / "link").symlink_to("/etc")

        def swapped():
            target.unlink()
            target.symlink_to(self.root / "output")

        def unexecutable():
            target.chmod(0o644)

        def older():
            target.write_bytes(bazel(OLDER))

        def emptied():
            target.unlink()

        for damage in (altered, planted, linked, swapped, unexecutable, emptied):
            with self.subTest(damage.__name__):
                damage()
                self.download.reset_mock()
                with patch.object(
                    install.subprocess,
                    "check_output",
                    wraps=install.subprocess.check_output,
                ) as execute:
                    result = self.setup(BANDA_CACHE_HIT="true")
                # The rejected executable never ran. Only the fresh one did.
                self.assertEqual(execute.call_count, 1)
                self.download.assert_called_once()
                self.assertEqual(
                    result, {**fresh, "cache-hit": "false", "save": "false"}
                )
                self.assertEqual(target.read_bytes(), bazel(VERSION))
                self.assertEqual(os.listdir(target.parent), ["bazel"])
                self.assertIn("::warning::Replacing the cached", self.stdout.getvalue())
        # A cached build of another version fails the pin for this one.
        older()
        self.assertEqual(self.setup(BANDA_CACHE_HIT="true")["cache-hit"], "false")

    def test_failed_install_leaves_nothing_behind(self):
        self.installers[VERSION] = runtime(VERSION) + b"exit 7\n"
        self.pin(VERSION)
        with self.assertRaises(install.subprocess.CalledProcessError):
            install.install()
        self.assertEqual(os.listdir(self.temp / "banda"), [])
        self.assertFalse(self.path.exists())
        self.assertFalse(self.output.exists())

    def test_static_requires_musl_bytes(self):
        os.environ.update(BANDA_VERSION="v" + VERSION, BANDA_LIBC="musl")
        self.installers[VERSION] = runtime(VERSION) + b'test "$6" = --libc=musl\n'
        self.pin(VERSION)
        with patch.object(install.subprocess, "check_output") as execute:
            with self.assertRaisesRegex(ValueError, "Installed bazel SHA-256"):
                install.install()
            execute.assert_not_called()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.output.exists())
        self.assertEqual(os.listdir(self.temp / "banda"), [])
        self.pin(VERSION, musl=True)
        install.install()

    def test_reject_altered_installer_before_execution(self):
        self.installers[VERSION] += b"exit 1\n"
        with patch.object(install.subprocess, "run") as execute:
            with self.assertRaisesRegex(ValueError, "installer SHA-256"):
                install.install()
            execute.assert_not_called()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.output.exists())

    def test_reject_unsupported_inputs_before_fetch(self):
        (self.root / "releases" / "v9.4.0-trufflestar.6").mkdir()
        (self.root / "releases" / "v9.4.0-trufflestar.6" / "SHA256SUMS").write_text(
            "0" * 64 + "  bazel-9.4.0-trufflestar-native-linux-x86_64\n"
        )
        for key, value in (
            ("BANDA_VERSION", "../other"),
            ("BANDA_VERSION", "9.4.0-trufflestar.11/../v9.3.3-trufflestar.4"),
            ("BANDA_VERSION", "9.4.0-trufflestar.11\n"),
            ("BANDA_VERSION", "9.4.0-trufflestar.6"),
            ("BANDA_VERSION", "9.4.0-trufflestar.99999"),
            ("BANDA_VERSION", "latest"),
            ("BANDA_VERSION", "$(id)"),
            ("BANDA_VERSION", ""),
            ("BANDA_LIBC", "musl\n--interactive"),
            ("BANDA_LIBC", "glibc"),
            ("BANDA_CACHE", "yes"),
            ("RUNNER_TEMP", str(self.root / "missing")),
        ):
            for step in (install.prepare, install.install):
                with self.subTest(value=value, step=step.__name__):
                    with patch.dict(os.environ, {key: value}):
                        with self.assertRaises((ValueError, OSError)):
                            step()
        with patch.dict(os.environ, BANDA_VERSION="1.2.3-trufflestar.1"):
            with self.assertRaisesRegex(
                ValueError, f"installs {OLDER}, {VERSION}$"
            ):
                install.prepare()
        with patch.object(install.platform, "machine", return_value="aarch64"):
            self.assertEqual(install.targets("auto"), ["linux-arm64"])
            with self.assertRaises(ValueError):
                install.targets("musl")
        with patch.object(install.sys, "platform", "win32"):
            with self.assertRaises(ValueError):
                install.targets("auto")
        self.download.assert_not_called()
        self.assertFalse(self.output.exists())
        self.assertFalse(self.path.exists())

    def test_reject_symlink_and_duplicate_pin(self):
        sums = self.root / "releases" / f"v{VERSION}" / "SHA256SUMS"
        link = self.root / "bazel"
        link.symlink_to(sums)
        with self.assertRaises(ValueError):
            install.digest(link)
        sums.write_text(sums.read_text() * 2)
        with self.assertRaises(ValueError):
            install.install()
        self.download.assert_not_called()


class ReleaseTest(unittest.TestCase):
    """Check the action against the pins that ship in this checkout."""

    def test_default_is_the_newest_supported_release(self):
        versions = install.supported()
        self.assertEqual(
            versions,
            ["9.4.0-trufflestar.7", "9.4.0-trufflestar.8", "9.4.0-trufflestar.9", "9.4.0-trufflestar.10", "9.4.0-trufflestar.11"],
        )
        config = (ROOT / "action.yml").read_text()
        self.assertIn(f"    default: {versions[-1]}\n", config)

    def test_every_supported_release_resolves_on_each_platform(self):
        hosts = {
            ("darwin", "arm64", "auto"): 1,
            ("linux", "aarch64", "auto"): 1,
            ("linux", "x86_64", "auto"): 2,
            ("linux", "x86_64", "musl"): 1,
        }
        keys = set()
        with TemporaryDirectory() as temp:
            for version in install.supported():
                for (system, cpu, libc), count in hosts.items():
                    env = {
                        "BANDA_VERSION": version,
                        "BANDA_LIBC": libc,
                        "RUNNER_TEMP": temp,
                    }
                    with patch.dict(os.environ, env), patch.object(
                        install.sys, "platform", system
                    ), patch.object(install.platform, "machine", return_value=cpu):
                        spec = install.plan()
                    self.assertEqual(len(set(spec["allowed"])), count)
                    self.assertRegex(spec["installer"], "^[a-f0-9]{64}$")
                    keys.add(spec["key"])
                    tag = (
                        "installer-" if version == install.SEPARATE_INSTALLER else ""
                    ) + f"v{version}"
                    self.assertEqual(
                        spec["url"],
                        f"https://github.com/elide-dev/banda/releases/download/{tag}/banda-install.exe",
                    )
        self.assertEqual(len(keys), len(hosts) * len(install.supported()))

    def test_action_steps_pass_inputs_through_the_environment(self):
        config = (ROOT / "action.yml").read_text()
        runs = [line for line in config.splitlines() if "run:" in line]
        self.assertEqual(len(runs), 2)
        for line in runs:
            self.assertNotIn("${{", line)
        self.assertEqual(config.count("actions/cache/"), 2)
        self.assertEqual(
            len(set(re.findall(r"actions/cache/\w+@([a-f0-9]{40}) ", config))),
            1,
        )


if __name__ == "__main__":
    unittest.main()

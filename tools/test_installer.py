"""Offline tests of the release packager and the pinned descriptor."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import installer


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.tag = "v9.4.0-trufflestar.10"
        self.pins = {}
        for key in [*installer.NOTICES, *installer.TARGETS]:
            name = (
                key
                if key in installer.NOTICES
                else "bazel-9.4.0-trufflestar-native-" + key
            )
            path = self.base / name
            path.write_bytes(key.encode())
            self.pins[name] = installer.digest(path)

    def build(self, directory):
        dest = self.base / directory
        dest.mkdir()
        return installer.descriptor(self.tag, self.base, dest, self.pins)

    def test_reproducible_archive_paths_modes_and_exact_binaries(self):
        text = self.build("one")
        self.assertEqual(text, self.build("two"))
        for key, target in installer.TARGETS.items():
            name = "banda-" + key + ".zip"
            path = self.base / "one" / name
            with ZipFile(path) as archive:
                self.assertEqual(archive.read("bin/bazel"), key.encode())
                self.assertEqual(
                    archive.getinfo("bin/bazel").external_attr >> 16, 0o100755
                )
                for notice in installer.NOTICES:
                    self.assertEqual(
                        archive.read("share/banda/" + notice), notice.encode()
                    )
                total = sum(f.file_size for f in archive.infolist())
            self.assertIn(
                f"{target} store {path.stat().st_size} {installer.digest(path)} "
                f"{installer.RELEASES}/{self.tag}/{name}\n"
                f"contents 8 {total} bin,share\n",
                text,
            )

    def test_changed_asset_and_incomplete_release_are_rejected(self):
        (self.base / "BAZEL-LICENSES.txt").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.build("tampered")
        self.pins.pop("BAZEL-LICENSES.txt")
        with self.assertRaisesRegex(ValueError, "platforms and notices"):
            self.build("missing")

    def test_unexpected_names_and_duplicate_pins(self):
        row = "f" * 64 + "  bazel\n"
        for bad in (row + row, row.replace("bazel", "../bazel"), row[1:]):
            with self.assertRaises(ValueError):
                installer.manifest(bad)

    def test_signed_source_and_distribution_select_identical_native_files(self):
        binaries = installer.native_assets(self.tag)
        source = {name + ".sbom.json" for name in binaries.values()} | {
            "trufflestar-0.1.2.vsix"
        }
        distribution = {f"banda-{key}.zip" for key in binaries} | {
            "banda.rhun",
            "banda-install.exe",
        }
        text = "".join(f"{sha}  {name}\n" for name, sha in self.pins.items())
        sums = self.base / "SHA256SUMS"
        for is_source, extra in [(True, source), (False, distribution)]:
            sums.write_text(text + "".join(f"{'e' * 64}  {name}\n" for name in extra))
            signed = f"{self.tag}\nSHA256SUMS digest {installer.digest(sums)}\n"
            with patch.object(
                subprocess, "check_output", return_value=signed
            ) as verify:
                pins = installer.signed_inputs(
                    self.base, self.tag, sums, source=is_source
                )
                self.assertEqual(pins, self.pins)
                args = verify.call_args.args[0]
                self.assertEqual(args[:2], ["git", "verify-tag"])
                self.assertEqual(args[-1], "refs/tags/" + self.tag)
                with self.assertRaisesRegex(ValueError, "signed SHA256SUMS"):
                    installer.signed_inputs(
                        self.base, self.tag + "0", sums, source=is_source
                    )
                with self.assertRaises(ValueError):
                    installer.signed_inputs(
                        self.base, self.tag, sums, source=not is_source
                    )
                sums.write_text(text)
                with self.assertRaisesRegex(ValueError, "signed SHA256SUMS"):
                    installer.signed_inputs(self.base, self.tag, sums, source=is_source)
        with (
            patch.object(
                subprocess,
                "check_output",
                side_effect=subprocess.CalledProcessError(1, "git"),
            ),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            installer.signed_inputs(self.base, self.tag, sums, source=True)

    def test_release_descriptors_match_their_manifests(self):
        for tag in (installer.SEPARATE_INSTALLER, "v9.4.0-trufflestar.8", "v9.4.0-trufflestar.9", self.tag):
            with self.subTest(tag=tag):
                self.check_release(tag)

    def check_release(self, tag):
        release = installer.ROOT / "releases" / tag
        legacy = tag == installer.SEPARATE_INSTALLER
        folder = release / "installer" if legacy else release
        download_tag = "installer-" + tag if legacy else tag
        assets = installer.manifest((folder / "SHA256SUMS").read_text())
        files = installer.manifest((release / "SHA256SUMS").read_text())
        descriptor = folder / "banda.rhun"
        installer.check(descriptor, assets["banda.rhun"])
        text = descriptor.read_text()
        self.assertTrue(text.startswith(f"Banda {tag[1:]} "))
        self.assertIn("banda-install.exe", assets)
        self.assertEqual(text.count("contents "), len(installer.TARGETS))
        for key, spec in installer.TARGETS.items():
            self.assertIn("bazel-9.4.0-trufflestar-native-" + key, files)
            name = f"banda-{key}.zip"
            (line,) = [v for v in text.splitlines() if v.endswith("/" + name)]
            self.assertTrue(line.startswith(spec + " store "))
            self.assertTrue(
                line.endswith(
                    f"{assets[name]} {installer.RELEASES}/{download_tag}/{name}"
                )
            )


if __name__ == "__main__":
    unittest.main()

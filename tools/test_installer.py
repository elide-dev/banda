"""Offline tests of the release packager and the pinned descriptor."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import installer


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.tag = "v9.4.0-trufflestar.7"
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
                f"{installer.RELEASES}/installer-{self.tag}/{name}\n"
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

    def test_release_descriptor_matches_both_manifests(self):
        release = installer.ROOT / "releases" / self.tag
        folder = release / "installer"
        assets = installer.manifest((folder / "SHA256SUMS").read_text())
        files = installer.manifest((release / "SHA256SUMS").read_text())
        descriptor = folder / "banda.rhun"
        installer.check(descriptor, assets["banda.rhun"])
        text = descriptor.read_text()
        self.assertEqual(text.count("contents "), len(installer.TARGETS))
        for key, spec in installer.TARGETS.items():
            self.assertIn("bazel-9.4.0-trufflestar-native-" + key, files)
            name = f"banda-{key}.zip"
            (line,) = [v for v in text.splitlines() if v.endswith("/" + name)]
            self.assertTrue(line.startswith(spec + " store "))
            self.assertTrue(
                line.endswith(
                    f"{assets[name]} {installer.RELEASES}/installer-{self.tag}/{name}"
                )
            )


if __name__ == "__main__":
    unittest.main()

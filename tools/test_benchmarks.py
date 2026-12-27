"""The release charts must only use matched, complete measurements."""

import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1] / "benchmarks"
sys.path.insert(0, str(HERE))

from fixtures import BASE, STOCK, GC_KEYS, check_gc, check_release  # noqa: E402


class PublishedBenchmarksTest(unittest.TestCase):
    def test_reject_incomplete_collection(self):
        path = HERE / "preview-8/macos-arm64-build.json"
        rows = json.loads(path.read_text())["observations"]
        sample = rows["Stock, daemon"][0]["retention"]
        for change in (
            {"gc_count_after": sample["gc_count_before"]},
            {"idle_ns": 11_999_999_999},
            {"rss_after_idle": 0},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_gc(sample | change)

    def test_reject_wrong_binary_or_revision(self):
        path = HERE / "preview-8/macos-arm64-build.json"
        meta = json.loads(path.read_text())["metadata"]
        version = meta["native_version"]
        with self.assertRaises(ValueError):
            check_release("darwin-arm64", version, "0" * 64, 8)
        with self.assertRaises(ValueError):
            check_release("darwin-arm64", version, meta["sha256"]["native"], 9)

    def test_fixtures_use_the_published_binaries_and_confirm_gc(self):
        for revision in (8, 9):
            with self.subTest(revision=revision):
                self.check_revision(revision)

    def check_revision(self, revision):
        directory = HERE / f"preview-{revision}"
        required_files = ["macos-arm64-build", "macos-arm64-edits"]
        if revision == 8:
            required_files += [
                "linux-amd64-glibc-build",
                "linux-amd64-musl-build",
                "macos-arm64-confirm-build",
                "macos-arm64-confirm-edits",
            ]
        for required in required_files:
            self.assertTrue((directory / f"{required}.json").is_file(), required)
        for path in sorted(directory.glob("*.json")):
            if path.name.endswith("-upstream.json"):
                continue
            with self.subTest(fixture=path.name):
                host = (
                    "darwin-arm64" if path.name.startswith("macos") else "linux-x86_64"
                )
                binary = host + "-musl" if "-musl-" in path.name else host
                data = json.loads(path.read_text())
                meta = data.get("metadata", data)
                pairs = meta["sha256"]
                self.assertEqual(meta["bazel"], BASE)
                self.assertEqual(pairs["stock"], STOCK[host])
                check_release(binary, meta["native_version"], pairs["native"], revision)
                self.assertEqual(meta["retention"]["info_keys"], GC_KEYS)
                self.assertEqual(meta["retention"]["idle_seconds"], 12)
                rows = data["observations"]
                if path.name.endswith("-edits.json"):
                    check_release(
                        binary,
                        meta["baseline_version"],
                        pairs["baseline"],
                        revision=revision - 1,
                    )
                    self.assertEqual(
                        set(rows),
                        {"stock", "default", "interp", "jit", "baseline"}
                        | ({"builtin"} if revision == 8 else set()),
                    )
                    for lane, phases in rows.items():
                        for phase in ("build_edit", "module_edit", "unchanged"):
                            self.assertEqual(len(phases[phase]), 30)
                        check_gc(meta["retention"]["samples"][lane])
                else:
                    self.assertTrue(meta["complete"])
                    self.assertEqual(meta["matrix"], "release")
                    count = 9
                    expected = {
                        "Stock, daemon",
                        "Banda, daemon",
                        "Banda built-in, daemon"
                        if revision == 8
                        else "Banda interpreter, daemon",
                    }
                    if "baseline-1" in pairs:
                        check_release(
                            binary,
                            meta["baseline_versions"]["baseline-1"],
                            pairs["baseline-1"],
                            revision=revision - 1,
                        )
                        count = 8
                        expected.add("Baseline 1, daemon")
                    self.assertEqual(set(rows), expected)
                    for series in rows.values():
                        self.assertEqual(len(series), count)
                        for row in series:
                            self.assertEqual(
                                row["cold"]["server"]["pid"],
                                row["warm"]["server"]["pid"],
                            )
                            check_gc(row["retention"])

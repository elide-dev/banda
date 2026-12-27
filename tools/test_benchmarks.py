"""The release charts must only use matched, complete measurements."""

import json
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parents[1] / "benchmarks/preview-8"
CHART = runpy.run_path(str(HERE / "render.py"))


class PublishedBenchmarksTest(unittest.TestCase):
    def test_fixtures_use_the_published_binaries_and_confirm_gc(self):
        for path in sorted(HERE.glob("*.json")):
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
                self.assertEqual(meta["bazel"], CHART["BASE"])
                self.assertEqual(pairs["stock"], CHART["STOCK"][host])
                CHART["check_release"](binary, meta["native_version"], pairs["native"])
                self.assertEqual(meta["retention"]["info_keys"], CHART["GC_KEYS"])
                self.assertEqual(meta["retention"]["idle_seconds"], 12)
                rows = data["observations"]
                if path.name.endswith("-edits.json"):
                    CHART["check_release"](
                        binary, meta["baseline_version"], pairs["baseline"], revision=7
                    )
                    self.assertEqual(
                        set(rows),
                        {"stock", "default", "builtin", "interp", "jit", "baseline"},
                    )
                    for lane, phases in rows.items():
                        for phase in ("build_edit", "module_edit", "unchanged"):
                            self.assertEqual(len(phases[phase]), 30)
                        CHART["check_gc"](meta["retention"]["samples"][lane])
                else:
                    self.assertTrue(meta["complete"])
                    self.assertEqual(meta["matrix"], "release")
                    count = 9
                    expected = {
                        "Stock, daemon",
                        "Banda, daemon",
                        "Banda built-in, daemon",
                    }
                    if "baseline-1" in pairs:
                        CHART["check_release"](
                            binary,
                            meta["baseline_versions"]["baseline-1"],
                            pairs["baseline-1"],
                            revision=7,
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
                            CHART["check_gc"](row["retention"])

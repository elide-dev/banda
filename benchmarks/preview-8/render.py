# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""Check the Preview 8 downloads and measurements, then draw the README charts."""

import argparse
import json
import os
from pathlib import Path
import sys
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from chart import (  # noqa: E402
    BASE,
    STOCK,
    comparison,
    panel,
    render,
    renderer,
)

REVISION = 8
GC_KEYS = [
    "server_pid",
    "used-heap-size",
    "committed-heap-size",
    "gc-count",
    "used-heap-size-after-gc",
    "gc-count",
    "committed-heap-size",
]


def check_release(host, version, checksum, revision=REVISION):
    label = f"{BASE}-trufflestar.{revision}"
    asset = f"bazel-{BASE}-trufflestar-native-{host}"
    sums = HERE.parents[1] / f"releases/v{label}/SHA256SUMS"
    pins = [
        h for h, name in map(str.split, sums.read_text().splitlines()) if name == asset
    ]
    if version != f"bazel {label}" or pins != [checksum]:
        raise ValueError(f"Unverified Banda binary on {host}")


def check_gc(record):
    if (
        not 0 <= record["gc_count_before"] < record["gc_count_after"]
        or record["idle_ns"] < 12_000_000_000
        or record["info_elapsed_ns"] <= 0
        or min(record[k] for k in ("rss_before_gc", "rss_after_gc", "rss_after_idle"))
        <= 0
    ):
        raise ValueError("Expected a confirmed GC and a full idle interval")


def measurements(cards, platform, host, label, count):
    data = json.loads((HERE / f"{platform}-build.json").read_text())
    meta = data["metadata"]
    check_release(host, meta["native_version"], meta["sha256"]["native"])
    if meta["sha256"]["stock"] != STOCK[host] or not meta["complete"]:
        raise ValueError(f"Unverified control on {host}")
    lanes = [data["observations"][name + ", daemon"] for name in ("Banda", "Stock")]
    for trials in lanes:
        if len(trials) != count:
            raise ValueError("Missing build trials")
        for trial in trials:
            check_gc(trial["retention"])
    rss = [
        [row["retention"]["rss_after_idle"] / 2**20 for row in trials]
        for trials in lanes
    ]
    cold = [[row["cold"] for row in trials] for trials in lanes]
    hot = [[row["warm"] for row in trials] for trials in lanes]
    return (
        label,
        f"{meta['cpu'].removesuffix(' 24-Cores')}   /   {count} trials",
        [
            comparison(cards, "Post-GC RSS", rss, True),
            panel(cards, "First build", cold),
            panel(cards, "Unchanged", hot),
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "truffledata", type=Path, help="elide-dev/truffledata v0.31.0 checkout"
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    os.environ["SOURCE_DATE_EPOCH"] = "1798329600"
    cards = renderer(args.truffledata)
    hosts = [
        measurements(
            cards, "linux-amd64-glibc", "linux-x86_64", "Linux  ·  x86-64  ·  glibc", 9
        ),
        measurements(
            cards, "macos-arm64", "darwin-arm64", "macOS  ·  Apple silicon", 8
        ),
    ]
    for theme in ("light", "dark"):
        svg = render(
            cards,
            theme,
            "Building a small C++ program",
            "A fresh Bazel server, one unchanged rebuild and a memory reading after garbage collection.",
            hosts,
            "Same GC request and 12 idle seconds for both servers. Linux ran on dedicated hardware. macOS ran on a development machine.",
            revision=REVISION,
        )
        ElementTree.fromstring(svg)
        path = HERE / f"build-{theme}.svg"
        if args.check:
            if path.read_text() != svg:
                raise SystemExit(f"Stale chart {path}")
        else:
            path.write_text(svg)


if __name__ == "__main__":
    main()

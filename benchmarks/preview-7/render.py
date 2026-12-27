# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""Render the checked-in trial data using TruffleData's benchmark typography."""

import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
from statistics import median, quantiles
import sys
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
PIN = "a6f35025f7ff5cbf3a4ca4726563af56db353bd2131d805d79754c6fc590387f"
BASE = "9.4.0"
WIDTH, PAD, GAP = 1104, 38, 39
STOCK = {
    "darwin-arm64": "e5c965578ee480a1f1ada75f8679db1e32a1b1a6740a5c11100b8f9cbc803266",
    "linux-x86_64": "f7d70d1e2a3d34957b5dfe9c6af5951d86067c3ae0da424bbd8418c01fad7685",
}


def renderer(checkout):
    path = checkout / "tools/bench/cards.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Use the TruffleData 0.30.0 renderer")
    spec = importlib.util.spec_from_file_location("cards", path)
    cards = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = cards
    spec.loader.exec_module(cards)
    return cards


def check_release(meta, host):
    name = f"bazel-{BASE}-trufflestar-native-{host}"
    sums = HERE.parents[1] / f"releases/v{BASE}-trufflestar.7/SHA256SUMS"
    (sha,) = [
        h for h, file in map(str.split, sums.read_text().splitlines()) if file == name
    ]
    if (
        meta["native_version"] != f"bazel {BASE}-trufflestar.7"
        or meta["bazel"] != BASE
        or meta["sha256"]["native"] != sha
        or meta["sha256"]["stock"] != STOCK[host]
    ):
        raise ValueError(f"Unverified binary pair for {host}")


def panel(cards, title, series, rss=False):
    values = [
        [
            s["server"]["peak_rss_bytes"] / 2**20 if rss else s["seconds"] * 1000
            for s in samples
        ]
        for samples in series
    ]
    return comparison(cards, title, values, rss)


def comparison(cards, title, series, rss):
    rows = []
    for label, values in zip(("Banda", "Bazel"), series, strict=True):
        if not all(math.isfinite(v) and v > 0 for v in values):
            raise ValueError(f"Invalid readings for {label}, {title}")
        lo, mid, hi = quantiles(values, n=4, method="inclusive")
        assert mid == median(values)
        rows.append(
            cards.Row(
                label,
                mid,
                lo,
                hi,
                label == "Banda",
                f"{mid:,.1f}" if rss else f"{mid:,.2f}",
            )
        )
    a, b = (r.value for r in rows)
    if rss:
        change = abs(a / b - 1)
        text = f"{change:.0%} {'less' if a < b else 'more'} memory"
    else:
        text = f"{b / a:.2f}× as fast" if a < b else f"{a / b:.2f}× the time"
    return cards.Panel(
        title, "MiB" if rss else "ms", rows, chip=(text, "good" if a < b else "bad")
    )


def build_row(cards, file, host, label, count):
    data = json.loads((HERE / file).read_text())
    meta = data["metadata"]
    check_release(meta, host)
    if not meta["complete"] or meta["matrix"] != "release":
        raise ValueError(f"Incomplete release comparison in {file}")
    pair = [data["observations"][k + ", daemon"] for k in ("Banda", "Stock")]
    if any(len(config) != count for config in pair):
        raise ValueError("Missing build trials")
    cold, warm = (
        [[v[phase] for v in config] for config in pair] for phase in ("cold", "warm")
    )
    return (
        label,
        f"{meta['cpu'].replace(' 24-Cores', '')}   /   {count} trials",
        [
            panel(cards, "First build", cold),
            panel(cards, "Unchanged rebuild", warm),
            panel(cards, "First build · peak RSS", cold, True),
        ],
    )


def edits_row(cards, file, host, label):
    data = json.loads((HERE / file).read_text())
    check_release(data, host)
    if data["revision"] != "b2d861b04420fa6640a98fe9a3390358fb4d76a7":
        raise ValueError("Unexpected TruffleCEL revision")

    def readings(key):
        pair = [data["observations"][k][key] for k in ("default", "stock")]
        if any(len(v) != 30 for v in pair):
            raise ValueError("Missing edit trials")
        return pair

    return (
        label,
        f"{data['cpu'].replace(' 24-Cores', '')}   /   30 cycles",
        [
            panel(cards, "BUILD edit", readings("build_edit")),
            panel(cards, ".bzl edit", readings("module_edit")),
            panel(cards, "BUILD edit · peak RSS", readings("build_edit"), True),
        ],
    )


def render(cards, theme, title, subtitle, groups, note, *, retained=False):
    svg = cards.Svg(theme)
    svg.text(PAD, 45, "BANDA   /   PREVIEW 7", 13, "mono", 600, "eyebrow")
    svg.text(PAD, 87, title, 34, "display", 650)
    svg.text(PAD, 117, subtitle, 15, "sans", 400, "ink2")
    for offset, color, legend in [
        (222, "ours", "Banda"),
        (123, "other", "Bazel 9.4.0"),
    ]:
        svg.rect(WIDTH - offset, 34, 12, 12, color, 3)
        svg.text(WIDTH - offset + 20, 45, legend, 13.5, "sans", 550, "ink2")
    y = 143
    description = []
    for host, detail, panels in groups:
        pw = (WIDTH - 2 * PAD - (len(panels) - 1) * GAP) / len(panels)
        svg.line(PAD, y, WIDTH - PAD, y, "border")
        svg.text(PAD, y + 33, host, 19, "display", 650, "eyebrow")
        svg.text(WIDTH - PAD, y + 33, detail, 12.5, "mono", 450, "muted", "end")
        description.append(host)
        for i, p in enumerate(panels):
            bottom = cards._panel(svg, p, PAD + i * (pw + GAP), y + 69, pw)
            description.append(
                p.title
                + " ( "
                + p.unit
                + " ) "
                + ", ".join(r.label + " " + r.text for r in p.rows)
            )
        y = bottom + 16
    svg.line(PAD, y, WIDTH - PAD, y, "border")
    svg.text(
        PAD,
        y + 26,
        "Bars show medians of ten target medians. Whiskers span the middle half of targets. Only the Bazel server is counted."
        if retained
        else "Bars show medians. Whiskers show the middle half of trials. RSS is sampled for the server process only.",
        13,
        "sans",
        450,
        "muted",
    )
    svg.text(PAD, y + 48, note, 13, "sans", 450, "ink2")
    height = int(y + 74)
    return finish(svg, height, title, description)


def finish(svg, height, title, description):
    svg.parts[:0] = [
        '<defs><linearGradient id="accent" x1="0" x2="1"><stop stop-color="#662d91"/><stop offset=".55" stop-color="#7c3aed"/><stop offset="1" stop-color="#e7008c"/></linearGradient></defs>',
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="16" fill="{svg.t["surface"]}" stroke="{svg.t["border"]}"/>',
        f'<rect x="13" width="{WIDTH - 26}" height="4" rx="2" fill="url(#accent)"/>',
    ]
    return svg.document(WIDTH, height, title, ". ".join(description) + ".")


JVM = {
    "guice": "Guice",
    "flogger": "Flogger",
    "flogger-checks": "Flogger checks",
    "closure-compiler": "Closure Compiler",
    "dagger": "Dagger · Hilt",
    "trufflecel": "TruffleCEL",
}
NATIVE = {
    "brotli": "Brotli encoder",
    "snappy": "Snappy",
    "re2": "RE2",
    "abseil-cpp": "Abseil Strings",
}


def upstream_samples(platform, host, suite):
    names = {"projects": JVM, "native": NATIVE}.get(suite, JVM | NATIVE)
    experiment = suite in ("threshold", "retained")
    suffix = "upstream" if suite == "projects" else suite
    lanes = ("stock", "banda", "elide") if suite == "projects" else ("stock", "banda")
    expected = {
        (project, lane, r) for project in names for lane in lanes for r in (1, 2, 3)
    }
    file = f"{platform}-{suffix}.json"
    data = json.loads((HERE / "ci" / file).read_text())
    config = data["config"]
    if (
        data["failures"]
        or config["rounds"] != 3
        or config.get("control") != "stock"
        or config.get("banda_first_tier_threshold") != (5000 if experiment else None)
        or config["jobs"] != 4
        or config["host"]["platform"] != host
        or config["projects"].keys() != names.keys()
    ):
        raise ValueError(f"Incomplete upstream comparison in {file}")
    check_release(
        {
            "native_version": data["banda"]["version"],
            "bazel": config["stock"]["version"].removeprefix("bazel "),
            "sha256": {
                "native": data["banda"]["sha256"],
                "stock": config["stock"]["sha256"],
            },
        },
        host,
    )
    samples = {(t["project"], t["lane"], t["round"]): t for t in data["trials"]}
    if len(samples) != len(data["trials"]) or samples.keys() != expected:
        raise ValueError(f"Duplicate or missing upstream trials in {file}")
    for project in names:
        unit, digest = (
            ("objects", "object_bytes")
            if project in NATIVE
            else ("classes", "class_bytes")
        )
        for r in (1, 2, 3):
            a, b = (samples[project, k, r]["output"] for k in ("stock", "banda"))
            if a != b or not a.get(unit) or not a.get(digest):
                raise ValueError(f"Unverified output for {project} in {file}")
    return names, config, samples


def memory_row(cards, platform, host, label):
    names, config, samples = upstream_samples(platform, host, "retained")
    if (
        config["retention"]["idle_seconds"] != 12
        or config["rss_scope"] != "bazel-server"
    ):
        raise ValueError(f"Unexpected RSS measurement protocol for {host}")
    for t in samples.values():
        record = t["retention"]
        if (
            not 0 <= record["gc_count_before"] < record["gc_count_after"]
            or record["idle_ns"] < 12_000_000_000
            or set(t["phases"]) != {"cold", "warm", "hot"}
            or any(
                x["server_peak_rss"] <= 0 or x["samples"] <= 0
                for x in t["phases"].values()
            )
            or any(
                record[key] <= 0
                for key in ("rss_before_gc", "rss_after_gc", "rss_after_idle")
            )
        ):
            raise ValueError(f"Incomplete post-GC sample for {host}")

    def summarized(title, value):
        series = [
            [
                median(value(samples[project, lane, r]) for r in (1, 2, 3)) / 2**20
                for project in names
            ]
            for lane in ("banda", "stock")
        ]
        return comparison(cards, title, series, True)

    return (
        label,
        config["host"]["cpu"].replace(" 24-Cores", "") + "   /   3 rounds",
        [
            summarized("Post-GC RSS", lambda t: t["retention"]["rss_after_idle"]),
            summarized(
                "Peak RSS",
                lambda t: max(p["server_peak_rss"] for p in t["phases"].values()),
            ),
        ],
    )


def projects(cards, theme, hosts, suite):
    title = {
        "projects": "Java and Kotlin builds on six upstream targets",
        "native": "C and C++ builds on four upstream targets",
        "threshold": "Ten targets with the first-tier threshold set to 5,000",
    }[suite]
    experiment = suite == "threshold"
    label = "BANDA   /   PREVIEW 7"
    if experiment:
        label += "   /   STARTUP OPTION EXPERIMENT"
    svg = cards.Svg(theme)
    svg.text(PAD, 45, label, 13, "mono", 600, "eyebrow")
    svg.text(PAD, 87, title, 34, "display", 650)
    svg.text(
        PAD,
        117,
        "Same project, same compilers. Each cell compares Banda with stock Bazel 9.4.0. Higher speedups are better.",
        15,
        "sans",
        400,
        "ink2",
    )
    y = 143
    desc = []
    for platform, host, label in hosts:
        names, config, samples = upstream_samples(platform, host, suite)
        svg.line(PAD, y, WIDTH - PAD, y, "border")
        svg.text(PAD, y + 34, label, 19, "display", 650, "eyebrow")
        svg.text(
            WIDTH - PAD,
            y + 34,
            config["host"]["cpu"].replace(" 24-Cores", "") + "   /   3 rounds",
            12.5,
            "mono",
            450,
            "muted",
            "end",
        )
        desc.append(label)
        headers = ["First build", "Source edit", "Unchanged", "Peak RSS · repeat"]
        for i, h in enumerate(headers):
            svg.text(336 + i * 208, y + 70, h, 15, "sans", 600, "ink", "middle")
        y += 82
        for project, name in names.items():
            svg.text(PAD, y + 23, name, 15, "sans", 550, "ink2")
            desc.append(name)
            for i, phase in enumerate(["cold", "warm", "hot", "hot"]):
                rss = i == 3
                values = []
                for r in (1, 2, 3):
                    metric = "server_peak_rss" if rss else "elapsed_ns"
                    a, b = (
                        samples[project, k, r]["phases"][phase][metric]
                        for k in ("stock", "banda")
                    )
                    if not all(math.isfinite(v) and v > 0 for v in (a, b)):
                        raise ValueError(f"Invalid {metric} for {project} on {host}")
                    values.append(b / a if rss else a / b)
                ratio = median(values)
                value = f"{ratio - 1:+.0%}" if rss else f"{ratio:.2f}×"
                desc.append(headers[i] + " " + value)
                tone = "good" if (ratio < 1 if rss else ratio > 1) else "bad"
                x = 336 + i * 208
                svg.rect(x - 99, y, 198, 34, tone + "_bg", 6)
                svg.text(x, y + 23, value, 16, "mono", 600, tone, "middle")
            y += 40
        y += 16
    svg.line(PAD, y, WIDTH - PAD, y, "border")
    svg.text(
        PAD,
        y + 26,
        "Medians of paired ratios. First builds start a new server after fetch. An edit recompiles one source. Repeat builds change nothing.",
        13,
        "sans",
        450,
        "muted",
    )
    svg.text(
        PAD,
        y + 48,
        "Peak RSS covers only the Bazel server during the unchanged build. A positive change means more memory.",
        13,
        "sans",
        450,
        "ink2",
    )
    return finish(svg, y + 74, title, desc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "truffledata", type=Path, help="Checkout of elide-dev/truffledata v0.30.0"
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    # Keep timestamps in embedded WOFF2 subsets independent of the render date.
    os.environ["SOURCE_DATE_EPOCH"] = "1798329600"
    cards = renderer(args.truffledata)
    mac = "macOS  ·  Apple silicon"
    linux = "Linux  ·  x86-64  ·  glibc"
    specs = {
        "builds": (
            "C++ builds with a persistent Bazel server",
            "A fresh output base for each first build. The next command reuses its server without changing inputs.",
            [
                build_row(cards, "ci/linux-amd64-build.json", "linux-x86_64", linux, 8),
                build_row(cards, "ci/macos-arm64-build.json", "darwin-arm64", mac, 8),
            ],
            "The C++ fixture was used for PGO. One Linux Banda rebuild took 1,018 ms. See the full ranges in the report.",
        ),
        "edits": (
            "Incremental builds on TruffleCEL",
            "One rule in a held-out project. The harness checks the output and server identity after each change.",
            [
                edits_row(cards, "ci/linux-amd64-edits.json", "linux-x86_64", linux),
                edits_row(cards, "ci/macos-arm64-edits.json", "darwin-arm64", mac),
            ],
            "Each cycle repeats a build, edits a BUILD file, then changes a loaded Starlark module.",
        ),
    }
    hosts = [
        ("linux-amd64", "linux-x86_64", linux),
        ("macos-arm64", "darwin-arm64", mac),
    ]
    specs["retained"] = (
        "Bazel server memory across ten targets",
        "Preview 7 with the first-tier threshold set to 5,000. Both sides use the same Java, Kotlin, C and C++ compilers.",
        [memory_row(cards, *hosts[0])],
        "Post-GC RSS follows a confirmed collection and 12 seconds idle. Peak RSS spans the first build, source edit and unchanged build.",
    )
    specs["projects"] = None
    specs["native"] = None
    specs["threshold"] = None
    for slug, spec in specs.items():
        for theme in ("light", "dark"):
            path = HERE / f"{slug}-{theme}.svg"
            svg = (
                render(cards, theme, *spec, retained=slug == "retained")
                if spec
                else projects(cards, theme, hosts, slug)
            )
            ElementTree.fromstring(svg)
            if args.check:
                if path.read_text() != svg:
                    raise SystemExit(f"Stale chart: {path}")
            else:
                path.write_text(svg)


if __name__ == "__main__":
    main()

"""Banda release comparison panels built with TruffleData’s pinned renderer."""

import hashlib
import importlib.util
import math
from statistics import median, quantiles
import sys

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
        raise ValueError("Use the pinned TruffleData 0.30.0 or 0.31.0 renderer")
    spec = importlib.util.spec_from_file_location("cards", path)
    cards = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = cards
    spec.loader.exec_module(cards)
    return cards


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


def render(cards, theme, title, subtitle, groups, note, *, revision, retained=False):
    svg = cards.Svg(theme)
    svg.text(PAD, 45, f"BANDA   /   PREVIEW {revision}", 13, "mono", 600, "eyebrow")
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

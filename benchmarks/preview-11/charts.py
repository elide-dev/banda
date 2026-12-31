# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1", "resvg-py==0.2.6"]
# ///
"""Draw the Preview 11 benchmark charts from the samples in this directory.

    uv run benchmarks/preview-11/charts.py            # write every figure
    uv run benchmarks/preview-11/charts.py --check    # fail if a figure is stale

Five charts are drawn for a desktop column and a phone column, each in a light
and a dark theme: timings, memory, workers, edits and heap-512. Each is written as
an SVG with its fonts embedded, for a README, and as a PNG at twice that size with
the text drawn as outlines, for a GitHub comment.

The measured Banda server is the released Preview 10 binary started with
--host_jvm_args=-Xmx512m --host_jvm_args=-XX:ShenandoahGCHeuristics=compact, the
garbage collector settings proposed for Preview 11. No Preview 11 binary was
measured, and the charts say so. See README.md for the method.

The palette, type and checks come from ../evidence.py, ../fixtures.py and
../chart.py. Every figure is computed here from the JSON samples and compared
with the summary published in README.md before anything is drawn.
"""

import argparse
import functools
import json
import math
import os
from pathlib import Path
from statistics import geometric_mean, median
import sys
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # write nothing outside this directory
sys.path.insert(0, str(HERE.parent))

from chart import BASE, JVM, NATIVE, STOCK  # noqa: E402
from evidence import FONTS, ROLES, Canvas, _font, oklch, swarm, width, wrap  # noqa: E402
from fixtures import GC_KEYS, check_gc, check_release  # noqa: E402

BINARY = 10  # the released binary that was measured
SETTINGS = 11  # the preview whose garbage collector settings it ran with
FLAGS = ("-Xmx512m", "-XX:ShenandoahGCHeuristics=compact")
EPOCH = "1798588800"  # 30 December 2026, the day of the measurements
WIDE, PHONE, ZOOM = 776, 390, 2
CONFIG = (
    f"Banda is the Preview {BINARY} binary run with the Preview {SETTINGS} "
    f"GC flags {FLAGS[0]} and {FLAGS[1]}."
)
PHASES = (("First build", "cold"), ("Source edit", "warm"), ("Unchanged", "hot"))
EDITS = (("Unchanged", "unchanged"), ("BUILD edit", "build_edit"), (".bzl edit", "module_edit"))

# Colours beside the tokens of evidence.py: lightness in percent, chroma and hue.
EXTRA = {
    "light": {
        "banda": (58, 0.075, 195),
        "banda_quiet": (76, 0.05, 195),
        "good_bg": (91, 0.05, 155),
        "bad_bg": (92, 0.06, 82),
        "good_line": (74, 0.11, 152),
    },
    "dark": {
        "banda": (63, 0.075, 195),
        "banda_quiet": (45, 0.05, 195),
        "good_bg": (34, 0.05, 158),
        "bad_bg": (36, 0.05, 80),
        "good_line": (55, 0.11, 152),
    },
}

# The summary in README.md. Samples that no longer reproduce it stop the run.
PUBLISHED = {
    "linux_rss": {"peak": (1008.1, 283.5), "post": (583.3, 196.4)},
    "linux_speedups": {"cold": 1.26, "warm": 1.28, "hot": 3.51},
    "linux_worker_speedups": {"cold": 1.19, "warm": 2.07, "hot": 3.27},
    "mac_edits": {
        "stock": (40.02, 44.65, 45.31),
        "baseline": (15.23, 17.41, 17.10),
        "default": (16.51, 18.42, 18.41),
    },
    "mac_heap": (457, 124),
}


# --- Drawing ---------------------------------------------------------------------------


@functools.cache
def _face(role, weight):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    cmap, hmtx, upem, tabular = _font(role, weight)  # also checks the font file
    font = instancer.instantiateVariableFont(TTFont(FONTS / ROLES[role][1]), {"wght": weight})
    return font.getGlyphSet(), cmap, hmtx, upem, tabular


def outline(x, y, s, size, role, weight, anchor):
    """The text as one path, set exactly as evidence.width() measures it."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    glyphs, cmap, hmtx, upem, tabular = _face(role, weight)
    k = size / upem
    if anchor != "start":
        x -= width(s, size, role, weight) / (1 if anchor == "end" else 2)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for ch in s:
        name = tabular.get(cmap[ord(ch)], cmap[ord(ch)])
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += hmtx[name][0] * k
    return pen.getCommands()


class Card(Canvas):
    """A canvas that refuses text outside its margins or over other text."""

    def __init__(self, theme, w):
        super().__init__(theme, w)
        self.t |= {name: oklch(*value) for name, value in EXTRA[theme].items()}
        self.pad = 16 if self.narrow else 27
        self.right = w - self.pad
        self.labels = {}
        self.boxes = []

    def text(self, x, y, s, size, role="text", weight=None, fill="ink", anchor="start"):
        weight = weight or self.body
        used = super().text(x, y, s, size, role, weight, fill, anchor)
        self.labels[len(self.parts) - 1] = (x, y, s, size, role, weight, fill, anchor)
        left = x - used * {"start": 0, "middle": 0.5, "end": 1}[anchor]
        box = (left, y - 0.74 * size, left + used, y + 0.22 * size, s)
        if box[0] < self.pad - 0.6 or box[2] > self.right + 0.6:
            raise ValueError(f"Text leaves the margins at {self.w} px: {s!r}")
        for other in self.boxes:
            if (
                min(box[2], other[2]) - max(box[0], other[0]) > 0.6
                and min(box[3], other[3]) - max(box[1], other[1]) > 0.6
            ):
                raise ValueError(f"Text overlaps at {self.w} px: {s!r} and {other[4]!r}")
        self.boxes.append(box)
        return used

    def outlined(self, height):
        """The same drawing with its text as paths, for a renderer without the fonts."""
        parts = []
        for i, part in enumerate(self.parts):
            if i in self.labels:
                x, y, s, size, role, weight, fill, anchor = self.labels[i]
                d = outline(x, y, s, size, role, weight, anchor)
                part = f'<path d="{d}" fill="{self.color(fill)}"/>' if d else ""
            parts.append(part)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{height:.0f}" '
            f'viewBox="0 0 {self.w} {height:.0f}">'
            f'<rect x=".5" y=".5" width="{self.w - 1}" height="{height - 1:.0f}" rx="8" '
            f'fill="{self.t["panel"]}" stroke="{self.t["line"]}"/>' + "".join(parts) + "</svg>"
        )


def head(cv, title, scope):
    """The title and what was measured. Returns the last baseline."""
    span = cv.right - cv.pad
    if cv.narrow:
        y = 14
        for part in wrap(title, 18, span, "display", 600):
            y += 24
            cv.text(cv.pad, y, part, 18, "display", 600)
        y += 4
        for part in wrap(scope, 13, span, "text", cv.body):
            y += 18
            cv.text(cv.pad, y, part, 13, "text", cv.body, "ink2")
        return y
    cv.text(cv.pad, 46, title, 21, "display", 600)
    cv.text(cv.pad, 69, scope, 13.5, "text", cv.body, "ink2")
    cv.said.append(f"{title}. {scope}.")
    return 69


def foot(cv, y, bold, rest, config=CONFIG):
    """A rule, the reading that matters, a hint and what Banda means here."""
    pad, span = cv.pad, cv.right - cv.pad
    cv.line(pad, y, cv.right, y, "line")
    cv.said += [bold, rest, config]
    if cv.narrow:
        y += 9
        for part in wrap(bold, 13.5, span, "text", 600):
            y += 19
            cv.text(pad, y, part, 13.5, "text", 600)
        y += 4
        for part in wrap(rest, 13, span, "text", cv.body):
            y += 18
            cv.text(pad, y, part, 13, "text", cv.body, "ink2")
        y += 5
        for part in wrap(config, 12, span, "text", cv.body):
            y += 17
            cv.text(pad, y, part, 12, "text", cv.body, "ink3")
        return y + 17
    y += 27
    used = cv.text(pad, y, bold, 12.5, "text", 600)
    if used + 14 + width(rest, 12.5, "text", cv.body) <= span:
        cv.text(pad + used + 14, y, rest, 12.5, "text", cv.body, "ink2")
    else:
        for part in wrap(rest, 12.5, span, "text", cv.body):
            y += 19
            cv.text(pad, y, part, 12.5, "text", cv.body, "ink2")
    for part in wrap(config, 12, span, "text", cv.body):
        y += 19
        cv.text(pad, y, part, 12, "text", cv.body, "ink3")
    return y + 21


def percent(change):
    value = abs(change) * 100
    return f"{value:.1f}%" if value >= 10 else f"{value:.2f}%"


def verdict(before, after):
    """Which way a reading moved, and the colours that say so."""
    if after < before:
        return "down", "improved_ink", "improved", "good_bg"
    return "up", "caution_ink", "caution", "bad_bg"


def qty(cv, x, y, figure, unit, size, weight, fill, anchor="end", unit_fill=None):
    """A figure in the value face and its unit in the text face. Returns the width."""
    small = max(size - 1.5, 12)
    gap = size * 0.24
    fw, uw = width(figure, size, "value", weight), width(unit, small, "text", cv.body)
    if anchor == "end":
        x -= fw + gap + uw
    cv.text(x, y, figure, size, "value", weight, fill)
    cv.text(x + fw + gap, y, unit, small, "text", cv.body, unit_fill or fill)
    return fw + gap + uw


def pill(cv, right, cy, before, after):
    """The change from stock, with an arrow as a second cue."""
    kind, ink, _, ground = verdict(before, after)
    label, size = percent(after / before - 1), 12.5
    tw = width(label, size, "value", 600)
    w = 8 + size * 0.48 + 5 + tw + 8
    cv.rect(right - w, cy - 11, w, 22, ground, 5)
    cv.arrow(right - w + 8, cy + 4.6, size, kind, ink)
    cv.text(right - 8, cy + 4.6, label, size, "value", 600, ink, "end")


def finish(cv, height, title):
    svg = cv.document(height, title)
    ElementTree.fromstring(svg)
    return svg, cv.outlined(height)


# --- Samples ---------------------------------------------------------------------------


def close(a, b, digits):
    return round(a, digits) == round(b, digits)


def upstream_samples(file, host):
    """Ten upstream targets, three paired rounds each, and worker runs for six of them."""
    data = json.loads(file.read_text())
    config = data["config"]
    names = JVM | NATIVE
    if (
        data["failures"]
        or config["rounds"] != 3
        or config.get("control") != "stock"
        or config["jobs"] != 4
        or config["host"]["platform"] != host
        or config["projects"].keys() != names.keys()
        or config["retention"] != {"info_keys": GC_KEYS, "idle_seconds": 12}
        or config["rss_scope"] != "bazel-server"
    ):
        raise ValueError(f"Incomplete upstream comparison in {file}")
    check_release(host, data["banda"]["version"], data["banda"]["sha256"], BINARY)
    if config["stock"] != {"version": f"bazel {BASE}", "sha256": STOCK[host]}:
        raise ValueError(f"Unverified control in {file}")
    rounds = (1, 2, 3)
    samples = {(t["project"], t["lane"], t["round"]): t for t in data["trials"]}
    expected = {(p, lane, r) for p in names for lane in ("stock", "banda") for r in rounds}
    expected |= {(p, "elide", r) for p in JVM for r in rounds}
    if len(samples) != len(data["trials"]) or samples.keys() != expected:
        raise ValueError(f"Duplicate or missing upstream trials in {file}")
    for trial in samples.values():
        check_gc(trial["retention"])
        if set(trial["phases"]) != {"cold", "warm", "hot"} or any(
            p["server_peak_rss"] <= 0 or p["samples"] <= 0 or p["elapsed_ns"] <= 0
            for p in trial["phases"].values()
        ):
            raise ValueError(f"Incomplete samples in {file}")

    def rss(project, lane):
        trials = [samples[project, lane, r] for r in rounds]
        return (
            median(max(p["server_peak_rss"] for p in t["phases"].values()) for t in trials)
            / 2**20,
            median(t["retention"]["rss_after_idle"] for t in trials) / 2**20,
        )

    def ratios(project, lane, phase):
        return [
            samples[project, "stock", r]["phases"][phase]["elapsed_ns"]
            / samples[project, lane, r]["phases"][phase]["elapsed_ns"]
            for r in rounds
        ]

    def elapsed(project, lane, phase):
        return median(samples[project, lane, r]["phases"][phase]["elapsed_ns"] for r in rounds) / 1e6

    targets = []
    for project in names:
        unit, digest = (
            ("objects", "object_bytes") if project in NATIVE else ("classes", "class_bytes")
        )
        for r in rounds:
            a, b = (samples[project, lane, r]["output"] for lane in ("stock", "banda"))
            if a != b or not a.get(unit) or not a.get(digest):
                raise ValueError(f"Unverified output for {project}")
        targets.append(
            {
                "stock": rss(project, "stock"),
                "banda": rss(project, "banda"),
                "speedups": {phase: ratios(project, "banda", phase) for _, phase in PHASES},
            }
        )
    workers = []
    for project, name in JVM.items():
        differs = False
        for r in rounds:
            a, b = (samples[project, lane, r]["output"] for lane in ("banda", "elide"))
            if a["classes"] != b["classes"] or a["class_names"] != b["class_names"]:
                raise ValueError(f"The workers built different classes for {project}")
            differs |= a["class_bytes"] != b["class_bytes"]
            for phase in samples[project, "elide", r]["phases"].values():
                if phase["target_routes"]["stock"] or phase["routes"]["stock"]:
                    raise ValueError(f"A compile fell back to the stock worker for {project}")
        if not any(
            samples[project, "elide", r]["phases"]["warm"]["target_routes"]["elide"]
            for r in rounds
        ):
            raise ValueError(f"No compile reached the Elide worker for {project}")
        workers.append(
            {
                "name": name,
                "kotlin": config["projects"][project].get("mnemonic") == "KotlinCompile",
                "differs": differs,
                "stock": elapsed(project, "banda", "warm"),
                "elide": elapsed(project, "elide", "warm"),
                "speedups": {
                    phase: median(ratios(project, "elide", phase)) for _, phase in PHASES
                },
            }
        )
    out = {
        "targets": targets,
        "workers": workers,
        "rss": {
            key: tuple(median(t[lane][i] for t in targets) for lane in ("stock", "banda"))
            for i, key in enumerate(("peak", "post"))
        },
        "phases": {},
    }
    for _, phase in PHASES:
        pairs = [v for t in targets for v in t["speedups"][phase]]
        medians = [median(t["speedups"][phase]) for t in targets]
        out["phases"][phase] = {
            "pairs": pairs,
            "faster": sum(v > 1 for v in pairs),
            "geomean": geometric_mean(medians),
            "range": (min(medians), max(medians)),
        }
    return out


def edit_samples(file, host):
    """Thirty edit cycles on TruffleCEL: stock, Preview 10 defaults and the new flags."""
    data = json.loads(file.read_text())
    check_release(host, data["native_version"], data["sha256"]["native"], BINARY)
    if (
        data["sha256"]["stock"] != STOCK[host]
        or data["bazel"] != BASE
        or data["sha256"]["baseline"] != data["sha256"]["native"]
        or data["baseline_version"] != data["native_version"]
        or data["retention"]["idle_seconds"] != 12
    ):
        raise ValueError("Unverified binaries for the edit loop")
    lanes = {}
    for lane in ("stock", "baseline", "default"):
        check_gc(data["retention"]["samples"][lane])
        lanes[lane] = {}
        for _, phase in EDITS:
            cycles = data["observations"][lane][phase]
            if len(cycles) != 30:
                raise ValueError("Expected 30 edit cycles")
            value = median(c["seconds"] * 1000 for c in cycles)
            if not math.isclose(data["summary"][lane][phase]["p50_ms"], value, rel_tol=1e-9):
                raise ValueError("The edit summary differs from its samples")
            lanes[lane][phase] = value
    return {"cpu": data["cpu"], "lanes": lanes}


def heap_samples(file, host):
    """Paired runs of the edit loop with the same heap limit on both servers."""
    data = json.loads(file.read_text())
    check_release(host, data["banda"]["version"], data["banda"]["sha256"], BINARY)
    if (
        data["stock"] != {"version": f"bazel {BASE}", "sha256": STOCK[host]}
        or data["heap"] != FLAGS[0]
        or data["cycles"] != 30
        or len(data["trials"]) != 3
    ):
        raise ValueError(f"Unverified heap limit comparison in {file}")
    lanes = {}
    for lane in ("stock", "banda"):
        for trial in data["trials"]:
            check_gc(trial[lane])
        lanes[lane] = [t[lane]["rss_after_idle"] / 2**20 for t in data["trials"]]
        if not math.isclose(median(lanes[lane]), data["median_hot_mib"][lane], rel_tol=1e-9):
            raise ValueError("The heap limit summary differs from its samples")
    for trial in data["trials"]:
        a, b = trial["stock"], trial["banda"]
        if a["outputs_sha256"] != b["outputs_sha256"] or a["max_heap"] != b["max_heap"]:
            raise ValueError("The two servers must match in output and heap limit")
    return lanes


def verify(linux, loop, limited):
    """The samples must still say what README.md says."""
    for key, readings in PUBLISHED["linux_rss"].items():
        if not all(close(a, b, 1) for a, b in zip(linux["rss"][key], readings, strict=True)):
            raise ValueError(f"Linux {key} RSS differs from README.md")
    for phase, value in PUBLISHED["linux_speedups"].items():
        if not close(linux["phases"][phase]["geomean"], value, 2):
            raise ValueError(f"Linux {phase} speedup differs from README.md")
    for phase, value in PUBLISHED["linux_worker_speedups"].items():
        if not close(geometric_mean(w["speedups"][phase] for w in linux["workers"]), value, 2):
            raise ValueError(f"Linux {phase} worker speedup differs from README.md")
    for lane, readings in PUBLISHED["mac_edits"].items():
        found = [loop["lanes"][lane][phase] for _, phase in EDITS]
        if not all(close(a, b, 2) for a, b in zip(found, readings, strict=True)):
            raise ValueError(f"The {lane} edit medians differ from README.md")
    found = [median(limited[lane]) for lane in ("stock", "banda")]
    if not all(close(a, b, 0) for a, b in zip(found, PUBLISHED["mac_heap"], strict=True)):
        raise ValueError("The heap limit medians differ from README.md")


# --- Charts ----------------------------------------------------------------------------


def timings(theme, data, w):
    cv = Card(theme, w)
    pad, right = cv.pad, cv.right
    y = head(
        cv,
        f"Bazel {BASE} vs. Banda with Preview {SETTINGS} GC settings",
        "Linux x86-64 · 10 targets · 3 rounds · Same compilers",
    )
    phases = data["phases"]
    top = max(v for p in phases.values() for v in p["pairs"])
    low = min(v for p in phases.values() for v in p["pairs"])
    if top >= 8 or low < 0.93:
        raise ValueError("A speedup leaves the axis")
    ticks = (1, 2, 4, 8)
    if cv.narrow:
        x0, x1, count_at, r = 34, right - 12, 292, 3.2
        hy = y + 32
        cv.text(pad, hy, "Build", 13, "text", cv.body, "ink2")
        cv.text(count_at, hy, "Banda faster", 13, "text", cv.body, "ink2", "end")
        cv.text(right, hy, "Geomean¹", 13, "text", cv.body, "ink2", "end")
        ty = hy + 24
        top_y, pitch = ty + 10, 126
    else:
        x0, x1, count_at, r = 160, 540, 648, 3
        hy = ty = y + 33
        cv.text(pad, hy, "Build", 13.5, "text", cv.body, "ink2")
        cv.text(count_at, hy, "Banda faster", 13.5, "text", cv.body, "ink2", "end")
        cv.text(right, hy, "Geomean¹", 13.5, "text", cv.body, "ink2", "end")
        top_y, pitch = hy + 11, 62

    def at(value):
        return x0 + math.log2(value) / math.log2(ticks[-1]) * (x1 - x0)

    for tick in ticks:
        cv.text(at(tick), ty, f"{tick}×", 13, "value", cv.body, "ink2", "middle")
    cv.line(pad, top_y, right, top_y, "line")
    for i, (name, phase) in enumerate(PHASES):
        p = phases[phase]
        rt = top_y + i * pitch
        count = f"{p['faster']}/{len(p['pairs'])}"
        mean = f"{p['geomean']:.2f}×"
        spread = f"{p['range'][0]:.2f}–{p['range'][1]:.2f}×"
        if cv.narrow:
            cv.text(pad, rt + 25, name, 14.5, "text", 550)
            cv.text(count_at, rt + 25, count, 14.5, "value", 600, "ink", "end")
            cv.text(right, rt + 25, mean, 14.5, "value", 600, "ink", "end")
            cv.text(right, rt + 42, spread, 12, "value", cv.body, "ink3", "end")
            a, b, cy, reach = rt + 52, rt + pitch - 8, rt + 85, 29
        else:
            cv.text(pad, rt + 36, name, 15, "text", 500)
            cv.text(count_at, rt + 36, count, 15, "value", 600, "ink", "end")
            cv.text(right, rt + 30, mean, 15, "value", 600, "ink", "end")
            cv.text(right, rt + 47, spread, 12, "value", cv.body, "ink3", "end")
            a, b, cy, reach = rt + 5, rt + pitch - 5, rt + 31, 23
        for tick in ticks:
            cv.line(at(tick), a, at(tick), b, "ink2" if tick == 1 else "line", 1.2 if tick == 1 else 1)
        xs = [at(v) for v in p["pairs"]]
        for x, dy in zip(xs, swarm(xs, r, reach), strict=True):
            cv.dot(x, cy + dy, r, "banda")
        cv.line(pad, rt + pitch, right, rt + pitch, "line")
        cv.said.append(
            f"{name}: Banda was faster in {p['faster']} of {len(p['pairs'])} paired builds, "
            f"geometric mean {mean}, target medians {spread}."
        )
    total = sum(len(p["pairs"]) for p in phases.values())
    faster = sum(p["faster"] for p in phases.values())
    lead = "All" if faster == total else f"{faster} of"
    height = foot(
        cv,
        top_y + len(PHASES) * pitch,
        f"Stock time ÷ Banda time. {lead} {total} timings favor Banda.",
        "¹ Of ten target medians, with their range · Log scale",
    )
    return finish(cv, height, f"Build times, Bazel {BASE} and Banda with Preview {SETTINGS} GC settings")


def bars(cv, y, groups, unit, digits, lane_w):
    """Groups of bars on one scale from zero, each with its change from stock."""
    pad, right = cv.pad, cv.right
    limit = max(value for _, lanes in groups for _, value, _ in lanes)
    for label, lanes in groups:
        before, after = lanes[-1][1], lanes[0][1]
        n = len(lanes)
        if cv.narrow:
            cv.text(pad, y + 18, label, 15, "mono" if label.startswith(".") else "text", 500)
            pill(cv, right, y + 13, before, after)
            x0, x1, value_at, first, pitch, h, size = pad + lane_w + 10, 280, right, y + 31, 20, 9, 13.5
            bottom = first + n * pitch + 6
        else:
            cy = y + n * 19 / 2 + 3
            cv.text(pad, cy + 5, label, 15, "mono" if label.startswith(".") else "text", 500)
            pill(cv, right, cy, before, after)
            lane_x = pad + 104
            x0, x1, value_at, first, pitch, h, size = lane_x + lane_w + 10, 572, 668, y + 3, 19, 9, 14
            bottom = y + n * pitch + 16
        for j, (lane, value, color) in enumerate(lanes):
            by = first + j * pitch
            lead = j == 0
            cv.text(
                pad if cv.narrow else pad + 104, by + 9.5, lane, 12.5, "text",
                550 if lead else cv.body, "ink" if lead else "ink2",
            )
            cv.rect(x0, by, x1 - x0, h, "sunk", 2)
            cv.rect(x0, by, (x1 - x0) * value / limit, h, color, 2)
            qty(
                cv, value_at, by + 10, f"{value:,.{digits}f}", unit, size,
                600 if lead else cv.body, "ink" if lead else "ink2",
            )
        cv.said.append(
            f"{label}: "
            + ", ".join(f"{lane} {value:,.{digits}f} {unit}" for lane, value, _ in lanes)
            + f", Banda {percent(after / before - 1)} {'lower' if after < before else 'higher'} than Bazel."
        )
        y = bottom
    return y


def memory(theme, data, w):
    cv = Card(theme, w)
    y = head(
        cv,
        "Server memory",
        f"Linux x86-64 · Median of ten target medians · Preview {SETTINGS} GC settings",
    )
    groups = [
        (label, [("Banda", data["rss"][key][1], "banda"), ("Bazel", data["rss"][key][0], "rest")])
        for label, key in (("Peak RSS", "peak"), ("Post-GC RSS", "post"))
    ]
    lower = [sum(t["banda"][i] < t["stock"][i] for t in data["targets"]) for i in (0, 1)]
    if lower != [len(data["targets"])] * 2:
        raise ValueError("Banda did not use less memory on every target")
    y = bars(cv, y + (16 if cv.narrow else 20), groups, "MiB", 1, width("Banda", 12.5, "text", 550))
    height = foot(
        cv,
        y,
        "Bazel server only. Lower on all ten targets.",
        "Peak over three timed builds. Post-GC after a confirmed GC and 12 idle seconds.",
    )
    return finish(cv, height, f"Server memory, Bazel {BASE} and Banda with Preview {SETTINGS} GC settings")


def edits(theme, data, w):
    cv = Card(theme, w)
    lanes = data["lanes"]
    y = head(cv, "Warm TruffleCEL builds", f"{data['cpu']} · Median command time · 30 cycles each")
    names = ("Banda", f"P{BINARY} defaults", "Bazel")
    groups = [
        (
            label,
            [
                (names[0], lanes["default"][phase], "banda"),
                (names[1], lanes["baseline"][phase], "banda_quiet"),
                (names[2], lanes["stock"][phase], "rest"),
            ],
        )
        for label, phase in EDITS
    ]
    lane_w = max(width(n, 12.5, "text", 550) for n in names)
    y = bars(cv, y + (16 if cv.narrow else 20), groups, "ms", 2, lane_w)
    cost = [lanes["default"][phase] - lanes["baseline"][phase] for _, phase in EDITS]
    if min(cost) <= 0:
        raise ValueError("The flags were expected to cost time against the defaults")
    height = foot(
        cv,
        y,
        f"The GC flags cost {min(cost):.1f} to {max(cost):.1f} ms per build.",
        f"P{BINARY} defaults is the same binary without the flags.",
    )
    return finish(cv, height, f"Warm builds of TruffleCEL, Bazel {BASE} and Banda with Preview {SETTINGS} GC settings")


def workers(theme, data, w):
    cv = Card(theme, w)
    pad, right = cv.pad, cv.right
    rows = data["workers"]
    y = head(
        cv,
        "Compiler workers on a source edit",
        f"Banda with Preview {SETTINGS} GC settings · Linux x86-64 · Median rebuild time",
    )
    changes = [r["elide"] / r["stock"] - 1 for r in rows]
    if cv.narrow:
        ax0, ax1, pitch = 268, right, 44
        hy = y + 31
        used = cv.text(pad, hy, "Stock workers", 12.5, "text", cv.body, "ink3")
        used += 7 + cv.arrow(pad + used + 7, hy, 12, "right", "ink3")
        cv.text(pad + used + 7, hy, "rules_elide", 12.5, "mono", cv.body, "ink3")
        first = hy + 36
    else:
        ax0, ax1, pitch = 432, right, 32
        hy = y + 35
        cv.text(182, hy, "Stock workers", 12.5, "text", cv.body, "ink3", "end")
        cv.text(210, hy, "rules_elide", 12.5, "mono", cv.body, "ink3")
        first = hy + 32
    base = ax0 + 0.76 * (ax1 - ax0)
    scale = (base - ax0 - 8) / max(-min(changes), 0.01)
    if base + max(changes) * scale > ax1 - 8:
        raise ValueError("A slower target leaves the axis")
    for i, (r, change) in enumerate(zip(rows, changes, strict=True)):
        ry = first + i * pitch
        kind, ink, mark, _ = verdict(r["stock"], r["elide"])
        before, after = f"{r['stock']:,.1f}", f"{r['elide']:,.1f}"
        cv.arrow(pad, ry, 15, kind, ink)
        if cv.narrow:
            cv.text(84, ry, percent(change), 14.5, "value", 600, ink, "end")
            cv.text(96, ry, r["name"], 14.5, "text", 500)
            used = qty(cv, 96, ry + 18, before, "ms", 12.5, cv.body, "ink2", "start")
            used += 6 + cv.arrow(96 + used + 6, ry + 18, 12, "right", "ink3")
            qty(cv, 96 + used + 6, ry + 18, after, "ms", 12.5, 600, "ink", "start", "ink2")
            cy, half = ry + 4, 15
        else:
            cv.text(98, ry, percent(change), 15, "value", 600, ink, "end")
            qty(cv, 182, ry, before, "ms", 13.5, cv.body, "ink2")
            cv.arrow(190, ry, 12.5, "right", "ink3")
            qty(cv, 208, ry, after, "ms", 13.5, 600, "ink", "start", "ink2")
            cv.text(296, ry, r["name"], 15, "text", 500)
            cy, half = ry - 5, 12
        x = base + change * scale
        cv.line(base, cy - half, base, cy + half, "ink2", 1.2)
        cv.line(base, cy, x, cy, "good_line" if kind == "down" else mark, 2)
        cv.dot(x, cy, 4.6, mark)
        cv.said.append(
            f"{r['name']}: {before} ms with stock workers, {after} ms with rules_elide, "
            f"{percent(change)} {'lower' if kind == 'down' else 'higher'}."
        )
    ay = first + (len(rows) - 1) * pitch + (32 if cv.narrow else 19)
    cv.line(ax0, ay, ax1, ay, "line")
    cv.text(ax0, ay + 16, "faster", 12, "text", cv.body, "ink3")
    cv.text(ax1, ay + 16, "slower", 12, "text", cv.body, "ink3", "end")
    slower = [r["name"] for r in rows if r["elide"] >= r["stock"]]
    bold = (
        f"{' and '.join(slower)} had a higher median."
        if slower
        else "Every target had a lower median."
    )
    if [(r["kotlin"], r["differs"]) for r in rows].count((True, True)) != 1 or any(
        r["differs"] != r["kotlin"] for r in rows
    ):
        raise ValueError("Expected only the Kotlin target to differ in class bytes")
    rest = "The Kotlin target, Hilt, kept its class names. Its class bytes differed."
    return finish(
        cv,
        foot(cv, ay + 32, bold, rest),
        f"Compiler workers on Banda with Preview {SETTINGS} GC settings",
    )


def heap(theme, lanes, w):
    cv = Card(theme, w)
    pad, right = cv.pad, cv.right
    runs = len(lanes["banda"])
    before, after = (median(lanes[k]) for k in ("stock", "banda"))
    if not all(b < a for a, b in zip(lanes["stock"], lanes["banda"], strict=True)):
        raise ValueError("Banda was expected to be lower in every paired run")
    y = head(
        cv,
        "TruffleCEL under a 512 MiB heap limit",
        f"macOS ARM64 · {runs} paired runs · 30 edit cycles per run",
    )
    lead, caption = percent(after / before - 1), "lower median post-GC RSS"
    rows = (("Banda", f"Preview {BINARY}", "banda", "banda"), ("Bazel", BASE, "stock", "rest"))
    limit = max(v for values in lanes.values() for v in values) * 1.02
    heads = ["Median"] + [f"Run {i + 1}" for i in range(runs)]
    if cv.narrow:
        used = cv.text(pad, y + 34, lead, 25, "headline", 500)
        cv.text(pad + used + 9, y + 34, caption, 13, "text", cv.body, "ink2")
        hy, columns, x0, x1, pitch = y + 66, [226, 276, 325, right], pad, right - 8, 92
    else:
        cv.text(right, 47, lead, 27, "headline", 500, "ink", "end")
        cv.text(right, 69, caption, 13, "text", cv.body, "ink2", "end")
        hy, columns, x0, x1, pitch = y + 33, [566, 627, 688, right], 182, 505, 28
    cv.text(pad, hy, "Post-GC RSS, MiB", 13 if cv.narrow else 13.5, "text", cv.body, "ink2")
    for x, name in zip(columns, heads, strict=True):
        cv.text(x, hy, name, 13 if cv.narrow else 13.5, "text", cv.body, "ink2", "end")
    cv.line(pad, hy + 11, right, hy + 11, "line")
    scale = (x1 - x0) / limit
    for j, (name, detail, lane, color) in enumerate(rows):
        values = lanes[lane]
        if cv.narrow:
            ry = hy + 11 + j * pitch + 29
            cv.text(pad, ry, name, 14.5, "text", 600)
            cv.text(pad, ry + 19, detail, 13, "text", cv.body, "ink2")
            ny, by, h = ry + 9, ry + 34, 10
        else:
            ry = hy + 11 + j * pitch + 25
            used = cv.text(pad, ry, name, 14.5, "text", 600)
            cv.text(pad + used + 5, ry, detail, 14.5, "text", cv.body, "ink2")
            ny, by, h = ry, ry - 10, 10
        cv.rect(x0, by, median(values) * scale, h, color, 1)
        for v in values:
            cv.line(x0 + v * scale, by - 3.5, x0 + v * scale, by + h + 3.5, "ink", 1.2)
        size = 13.5 if cv.narrow else 14
        cv.text(columns[0], ny, f"{median(values):.1f}", size, "value", 650, "ink", "end")
        for x, v in zip(columns[1:], values, strict=True):
            cv.text(x, ny, f"{v:.1f}", size, "value", cv.body, "ink2", "end")
        cv.said.append(
            f"{name} {detail}: median {median(values):.1f} MiB, runs "
            + ", ".join(f"{v:.1f}" for v in values)
            + "."
        )
    y = hy + 11 + len(rows) * pitch + (10 if cv.narrow else 12)
    height = foot(
        cv,
        y,
        f"Same {FLAGS[0]} for both servers.",
        "Server RSS after a confirmed GC and 12 idle seconds. Ticks mark each run.",
        f"Banda is the Preview {BINARY} binary. Lower in all {runs} paired runs with matching outputs.",
    )
    return finish(cv, height, f"Post-GC RSS with a 512 MiB heap limit, Banda and Bazel {BASE}")


def main():
    import resvg_py

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a figure is stale")
    args = parser.parse_args()
    os.environ["SOURCE_DATE_EPOCH"] = EPOCH
    linux = upstream_samples(HERE / "linux/upstream/results.json", "linux-x86_64")
    loop = edit_samples(HERE / "mac/edits.json", "darwin-arm64")
    limited = heap_samples(HERE / "mac/heap.json", "darwin-arm64")
    verify(linux, loop, limited)
    charts = {
        "timings": (timings, linux),
        "memory": (memory, linux),
        "workers": (workers, linux),
        "edits": (edits, loop),
        "heap-512": (heap, limited),
    }
    for slug, (draw, data) in charts.items():
        for layout, w in (("", WIDE), ("-mobile", PHONE)):
            for theme in ("light", "dark"):
                svg, flat = draw(theme, data, w)
                png = bytes(resvg_py.svg_to_bytes(svg_string=flat, zoom=ZOOM))
                stem = HERE / (slug + layout + ("-dark" if theme == "dark" else ""))
                for path, content in ((stem.with_suffix(".svg"), svg.encode()), (stem.with_suffix(".png"), png)):
                    if args.check:
                        if not path.exists() or path.read_bytes() != content:
                            raise SystemExit(f"Stale figure {path.name}")
                    else:
                        path.write_bytes(content)
    for phase, p in linux["phases"].items():
        print(
            f"linux {phase}: {p['faster']}/{len(p['pairs'])} faster, geomean {p['geomean']:.3f}×, "
            f"medians {p['range'][0]:.2f}–{p['range'][1]:.2f}×, pairs "
            f"{min(p['pairs']):.2f}–{max(p['pairs']):.2f}×"
        )
    for key, (a, b) in linux["rss"].items():
        print(f"linux {key} RSS: stock {a:.1f}, Banda {b:.1f} MiB, {percent(b / a - 1)} lower")
    for r in linux["workers"]:
        print(f"linux worker {r['name']}: {r['stock']:.1f} → {r['elide']:.1f} ms, differs {r['differs']}")
    for lane, values in loop["lanes"].items():
        print(f"mac edits {lane}: " + ", ".join(f"{v:.2f}" for v in values.values()) + " ms")
    for lane, values in limited.items():
        print(f"mac heap {lane}: median {median(values):.1f}, runs " + ", ".join(f"{v:.1f}" for v in values))


if __name__ == "__main__":
    main()

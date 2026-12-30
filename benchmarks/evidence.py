"""Evidence charts for Banda releases, drawn in Elide's evidence-view language.

The palette, type slots and layout rules come from elide-dev/components at a36ff89
(docs/design-guidance.md and packages/tokens/src/tokens.css):

- The environment is a muted green-grey. Data at rest is grey-blue.
- A saturated colour always means something. Green marks a result that improved and
  amber one that needs a look. Each carries an arrow as well, so a chart reads in greyscale.
- The brand appears once, in the Elide mark.
- Geist sets headline numbers, Google Sans Flex sets values and ticks, Inter sets text,
  Instrument Sans sets the title and JetBrains Mono sets identifiers.

The module draws only medians, quantiles and raw trials read from the JSON samples
beside the charts, after the same release and GC checks as fixtures.py.
"""

import argparse
import base64
import functools
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
from statistics import median
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from chart import BASE, JVM, NATIVE, STOCK
from fixtures import GC_KEYS, check_gc, check_release

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
ROLES = {
    "display": (
        "Instrument Sans",
        "instrument-sans-latin-wght-normal.woff2",
        "2ee17598a98d8a59e4df8152d015bec9ab8e4d5672cc0ab42bef806b568e3971",
    ),
    "text": (
        "Inter",
        "inter-latin-wght-normal.woff2",
        "3100e775e8616cd2611beecfa23a4263d7037586789b43f035236a2e6fbd4c62",
    ),
    "headline": (
        "Geist",
        "geist-latin-wght-normal.woff2",
        "3e202996e48d06daec2a1e70414902897107df770d6330c4c599190fa3fa9831",
    ),
    "value": (
        "Google Sans Flex",
        "google-sans-flex-latin-wght-normal.woff2",
        "9ead904871ff1bf481d732ad46070aa0009933cda73d495c1dfe950137720aa2",
    ),
    "mono": (
        "JetBrains Mono",
        "jetbrains-mono-latin-wght-normal.woff2",
        "18be452724bfdc236c074ca94a249a7f41a86752c7d04ab258ce9ed5651f6a7e",
    ),
}
FALLBACK = {
    "display": "Inter, ui-sans-serif, system-ui, sans-serif",
    "text": "ui-sans-serif, system-ui, sans-serif",
    "headline": "Inter, ui-sans-serif, system-ui, sans-serif",
    "value": "Inter, ui-sans-serif, system-ui, sans-serif",
    "mono": "ui-monospace, SFMono-Regular, Menlo, monospace",
}

# Lightness in percent, chroma and hue, as written in tokens.css.
TOKENS = {
    "light": {
        "panel": (97.2, 0.006, 170),
        "sunk": (91.5, 0.01, 172),
        "line": (86, 0.012, 175),
        "ink": (27, 0.015, 220),
        "ink2": (37, 0.015, 215),
        "ink3": (45, 0.014, 210),
        "rest": (64, 0.032, 228),
        "rest_quiet": (83, 0.016, 205),
        "improved": (62, 0.18, 148),
        "improved_ink": (46, 0.15, 148),
        "caution": (74, 0.15, 75),
        "caution_ink": (44, 0.095, 65),
    },
    "dark": {
        "panel": (25.5, 0.013, 200),
        "sunk": (29.5, 0.014, 200),
        "line": (33.5, 0.014, 200),
        "ink": (90, 0.01, 180),
        "ink2": (81, 0.012, 190),
        "ink3": (71, 0.012, 195),
        "rest": (60, 0.03, 225),
        "rest_quiet": (38, 0.018, 212),
        "improved": (84, 0.2, 152),
        "improved_ink": (86, 0.2, 155),
        "caution": (77, 0.14, 78),
        "caution_ink": (84, 0.11, 82),
    },
}
# Body weight follows --eld-weight-data: 450 on a light panel, 400 on a dark one.
BODY = {"light": 450, "dark": 400}
W, PAD = 960, 36
SOURCE = "github.com/elide-dev/banda"
SUPPORT = "Open source, supported by the Elide team"


def oklch(lightness, chroma, hue):
    """An sRGB hex colour. Chroma is reduced until the colour fits the gamut."""

    def convert(c):
        a, b = c * math.cos(math.radians(hue)), c * math.sin(math.radians(hue))
        lab = lightness / 100
        l3 = (lab + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m3 = (lab - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s3 = (lab - 0.0894841775 * a - 1.2914855480 * b) ** 3
        return (
            4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3,
            -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3,
            -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3,
        )

    rgb, low, high = convert(chroma), 0.0, chroma
    if not all(-1e-4 <= v <= 1 + 1e-4 for v in rgb):
        for _ in range(30):
            mid = (low + high) / 2
            if all(-1e-4 <= v <= 1 + 1e-4 for v in convert(mid)):
                low = mid
            else:
                high = mid
        rgb = convert(low)
    out = ""
    for v in rgb:
        v = min(max(v, 0), 1)
        v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        out += f"{round(v * 255):02x}"
    return "#" + out


@functools.cache
def _font(role, weight):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    path = FONTS / ROLES[role][1]
    if hashlib.sha256(path.read_bytes()).hexdigest() != ROLES[role][2]:
        raise ValueError(f"Unexpected font file {path.name}")
    font = instancer.instantiateVariableFont(TTFont(path), {"wght": weight})
    tabular = {}
    if role == "value":
        table = font["GSUB"].table
        for record in table.FeatureList.FeatureRecord:
            if record.FeatureTag == "tnum":
                for index in record.Feature.LookupListIndex:
                    for sub in table.LookupList.Lookup[index].SubTable:
                        tabular.update(getattr(sub, "mapping", {}))
    return font.getBestCmap(), font["hmtx"].metrics, font["head"].unitsPerEm, tabular


def width(text, size, role="text", weight=450):
    cmap, hmtx, upem, tabular = _font(role, weight)
    total = 0
    for ch in text:
        glyph = cmap.get(ord(ch))
        if glyph is None:
            raise ValueError(f"{ROLES[role][0]} has no glyph for {ch!r}")
        total += hmtx[tabular.get(glyph, glyph)][0]
    return total * size / upem


def _subset(role, chars):
    from fontTools.subset import Options, Subsetter
    from fontTools.ttLib import TTFont

    font = TTFont(FONTS / ROLES[role][1])
    options = Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "tnum"]
    options.name_IDs = []
    options.notdef_outline = True
    sub = Subsetter(options)
    sub.populate(text="".join(sorted(set(chars) | {" "})))
    sub.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return base64.b64encode(out.getvalue()).decode()


@functools.cache
def _mark():
    """The Elide hexagon from @elide-dev/brand: its gradient body and white ribbon."""
    source = (HERE / "brand/elide-mark.svg").read_text()
    paths = re.findall(r' d="([^"]+)"', source)
    box = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', source)
    stops = re.findall(r'stop-color="(#[0-9a-f]{6})"', source)
    if len(paths) != 2 or not box or len(stops) != 2:
        raise ValueError("Unexpected Elide mark artwork")
    return paths, float(box[1]), float(box[2]), stops


class Canvas:
    def __init__(self, theme):
        self.theme = theme
        self.t = {k: oklch(*v) for k, v in TOKENS[theme].items()}
        self.body = BODY[theme]
        self.parts = []
        self.defs = []
        self.chars = {role: set() for role in ROLES}
        self.said = []

    def color(self, name):
        return self.t.get(name, name)

    def text(self, x, y, s, size, role="text", weight=None, fill="ink", anchor="start"):
        if size < 12:
            raise ValueError("Nothing is set below 12 px")
        weight = weight or self.body
        self.chars[role].update(s)
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" class="{role[0]}" font-size="{size:g}" '
            f'font-weight="{weight}" fill="{self.color(fill)}" text-anchor="{anchor}">'
            f"{escape(s)}</text>"
        )
        return width(s, size, role, weight)

    def rect(self, x, y, w, h, fill, rx=0, opacity=1):
        extra = f' fill-opacity="{opacity:g}"' if opacity != 1 else ""
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" '
            f'rx="{rx:g}" fill="{self.color(fill)}"{extra}/>'
        )

    def bar(self, x, y, w, h, fill, opacity=1, r=2):
        """Square at the baseline, a small radius at the data end."""
        if w <= 0:
            return
        r = min(r, w / 2, h / 2)
        extra = f' fill-opacity="{opacity:g}"' if opacity != 1 else ""
        self.parts.append(
            f'<path d="M{x:.1f},{y:.1f}H{x + w - r:.1f}a{r:g},{r:g} 0 0 1 {r:g},{r:g}'
            f'V{y + h - r:.1f}a{r:g},{r:g} 0 0 1 {-r:g},{r:g}H{x:.1f}Z" '
            f'fill="{self.color(fill)}"{extra}/>'
        )

    def line(self, x1, y1, x2, y2, stroke, w=1, opacity=1):
        extra = f' stroke-opacity="{opacity:g}"' if opacity != 1 else ""
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{self.color(stroke)}" stroke-width="{w:g}"{extra}/>'
        )

    def dot(self, x, y, r, fill, opacity=1):
        self.parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{self.color(fill)}" '
            f'fill-opacity="{opacity:g}" stroke="{self.t["panel"]}" stroke-width=".6"/>'
        )

    def stroke(self, d, color, w):
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{self.color(color)}" stroke-width="{w:g}" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    def arrow(self, x, y, size, kind, color):
        """A drawn arrow on the text baseline y, so no platform substitutes a font.

        Returns the width it takes. kind is down, up, right or same.
        """
        w = size * 0.11
        if kind == "right":
            half, cy, length = size * 0.2, y - size * 0.34, size * 0.72
            self.stroke(
                f"M{x:.1f},{cy:.1f}h{length:.1f}m{-half:.1f},{-half:.1f}"
                f"l{half:.1f},{half:.1f}l{-half:.1f},{half:.1f}",
                color,
                max(w * 0.8, 1),
            )
            return length
        if kind == "same":
            step, cy = size * 0.16, y - size * 0.36
            for dy in (-size * 0.09, size * 0.11):
                self.stroke(
                    f"M{x:.1f},{cy + dy:.1f}q{step:.1f},{-step:.1f} {2 * step:.1f},0"
                    f"t{2 * step:.1f},0",
                    color,
                    w,
                )
            return 4 * step
        half, top, bottom = size * 0.24, y - size * 0.7, y - size * 0.02
        cx = x + half
        if kind == "up":
            top, bottom, half = bottom, top, -half
        self.stroke(
            f"M{cx:.1f},{top:.1f}V{bottom:.1f}M{cx - abs(half):.1f},{bottom - half:.1f}"
            f"L{cx:.1f},{bottom:.1f}L{cx + abs(half):.1f},{bottom - half:.1f}",
            color,
            w,
        )
        return 2 * abs(half)

    def mark(self, x, y, height):
        paths, vw, vh, stops = _mark()
        if not self.defs:
            self.defs.append(
                f'<linearGradient id="elide" x1="0" y1="{vh:g}" x2="0" y2="0" '
                f'gradientUnits="userSpaceOnUse"><stop stop-color="{stops[0]}"/>'
                f'<stop offset="1" stop-color="{stops[1]}"/></linearGradient>'
            )
        scale = height / vh
        self.parts.append(
            f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.5f})">'
            f'<path fill="url(#elide)" d="{paths[0]}"/><path fill="#ffffff" d="{paths[1]}"/></g>'
        )
        return vw * scale

    def document(self, height, title):
        faces = []
        classes = []
        for role, (family, _, _) in ROLES.items():
            if self.chars[role]:
                faces.append(
                    f"@font-face{{font-family:'{family} Chart';font-weight:100 900;"
                    f"src:url(data:font/woff2;base64,{_subset(role, self.chars[role])}) "
                    "format('woff2')}"
                )
            classes.append(f".{role[0]}{{font-family:'{family} Chart',{FALLBACK[role]}}}")
        style = "".join(faces + classes) + ".v{font-variant-numeric:tabular-nums}"
        chrome = (
            f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1:.0f}" rx="8" '
            f'fill="{self.t["panel"]}" stroke="{self.t["line"]}"/>'
        )
        defs = f"<defs>{''.join(self.defs)}</defs>\n" if self.defs else ""
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{W}" height="{height:.0f}" viewBox="0 0 {W} {height:.0f}" '
            'role="img" aria-labelledby="t d">\n'
            f'<title id="t">{escape(title)}</title>\n'
            f'<desc id="d">{escape(" ".join(self.said))}</desc>\n'
            f"<style>{style}</style>\n{defs}{chrome}\n" + "\n".join(self.parts) + "\n</svg>\n"
        )


def number(value, unit):
    """A figure at the precision its unit can support."""
    if unit == "ms":
        return f"{value:,.0f}" if value >= 100 else f"{value:.1f}"
    if unit == "MiB":
        return f"{value:,.0f}" if value >= 1000 else f"{value:.1f}"
    return f"{value:.1f}"


def outcome(before, after):
    change = after / before - 1
    if abs(change) < 0.02:
        return "same", "ink3", "about the same"
    if change < 0:
        return "down", "improved_ink", f"{-change:.0%} lower"
    return "up", "caution_ink", f"{change:.0%} higher"


def delta(cv, right, y, before, after, size=13.5, role="value", weight=600):
    """An arrow and a percentage ending at x = right. The arrow is the second cue."""
    kind, ink, _ = outcome(before, after)
    text = f"{abs(after / before - 1):.0%}"
    tw = width(text, size, role, weight)
    cv.text(right, y, text, size, role, weight, ink, "end")
    aw = size * (0.64 if kind == "same" else 0.48)
    cv.arrow(right - tw - size * 0.22 - aw, y, size, kind, ink)
    return tw + size * 0.22 + aw


def pair(cv, axis, y, before, after, unit, size=13.5):
    """Before and after meet at the arrow, so each number's width reads outward from it."""
    cv.text(axis - 10, y, number(before, unit), size, "value", cv.body, "ink2", "end")
    cv.arrow(axis - 5, y, size * 0.92, "right", "ink3")
    aw = cv.text(axis + 11, y, number(after, unit), size, "value", 600, "ink")
    cv.text(axis + 11 + aw + 3, y, unit, max(size - 1.5, 12), "text", cv.body, "ink2")


def nice(raw):
    exp = 10 ** math.floor(math.log10(raw))
    return min((m * exp for m in (1, 2, 2.5, 5, 10)), key=lambda step: abs(step - raw))


def axis(cv, x0, x1, top, bottom, limit, unit, count=4):
    """Recessive grid lines and ticks from zero. Returns pixels per unit."""
    scale = (x1 - x0) / limit
    step = nice(limit / count)
    value = 0
    while value <= limit + 1e-9:
        x = x0 + value * scale
        cv.line(x, top, x, bottom, "sunk" if value else "line")
        label = f"{value:,.0f}" if value == int(value) else f"{value:g}"
        half = cv.text(x, bottom + 17, label, 12, "value", cv.body, "ink3", "middle") / 2
        value += step
    if unit:
        cv.text(x + half + 4, bottom + 17, unit, 12, "text", cv.body, "ink3")
    return scale


def reach(series, typical, room):
    """The axis limit and the trials beyond it.

    A trial more than 2.5 times the typical value is drawn at the edge with its
    value, and the axis leaves room for that label.
    """
    values = [v for group in series for v in group]
    beyond = [v for v in values if v > 2.5 * typical]
    inside = max(v for v in values if v <= 2.5 * typical)
    return inside * (room if beyond else 1.04), beyond


def wrap(text, size, limit, role="text", weight=450):
    lines, line = [], ""
    for word in text.split(" "):
        trial = (line + " " + word).strip()
        if line and width(trial, size, role, weight) > limit:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def swarm(xs, r, limit):
    """Offsets that keep overlapping trials apart without moving them along the axis."""
    placed, out = [], [0.0] * len(xs)
    step = r * 0.95
    for index, x in sorted(enumerate(xs), key=lambda item: item[1]):
        offsets = [0.0]
        for k in range(1, int(limit / step) + 1):
            offsets += [k * step, -k * step]
        for dy in offsets:
            if all((x - px) ** 2 + (dy - py) ** 2 >= (1.9 * r) ** 2 for px, py in placed):
                break
        else:
            dy = 0.0
        placed.append((x, dy))
        out[index] = dy
    return out


def header(cv, title, scope, key=True):
    cv.text(PAD, 47, title, 21, "display", 600)
    cv.text(PAD, 70, scope, 13, "text", cv.body, "ink2")
    if key:
        x = W - PAD
        for label, fill in (("Banda", "improved"), (f"Bazel {BASE}", "rest")):
            x -= width(label, 13, "text", 500)
            cv.text(x, 46, label, 13, "text", 500, "ink2")
            x -= 18
            cv.rect(x, 35.5, 11, 11, fill, 2)
            x -= 20
    cv.said.append(f"{title}. {scope}.")
    return 92


def footer(cv, y, notes):
    cv.line(PAD, y, W - PAD, y, "line")
    y += 24
    for note in notes:
        cv.said.append(note)
        for part in wrap(note, 12.5, W - 2 * PAD, "text", cv.body):
            cv.text(PAD, y, part, 12.5, "text", cv.body, "ink3")
            y += 19
    y += 10
    mw = cv.mark(PAD, y - 14.5, 19)
    cv.text(PAD + mw + 9, y, SUPPORT, 13.5, "text", 550, "ink")
    cv.text(W - PAD, y, SOURCE, 12, "mono", 400, "ink3", "end")
    cv.said.append(SUPPORT + ".")
    return y + 24


def finish(cv, y, title):
    svg = cv.document(y, title)
    ElementTree.fromstring(svg)
    return svg


# --- Samples ---------------------------------------------------------------------------


def build_samples(directory, revision, platform, host, name):
    data = json.loads((directory / f"{platform}-build.json").read_text())
    meta = data["metadata"]
    check_release(host, meta["native_version"], meta["sha256"]["native"], revision)
    if meta["sha256"]["stock"] != STOCK[host] or not meta["complete"]:
        raise ValueError(f"Unverified control on {host}")
    if meta["bazel"] != BASE or meta["matrix"] != "release":
        raise ValueError("Expected a release fixture for the pinned Bazel version")
    if meta["retention"]["info_keys"] != GC_KEYS or meta["retention"]["idle_seconds"] != 12:
        raise ValueError("The retention protocol changed")
    lanes = {}
    for label, key in (("stock", "Stock, daemon"), ("banda", "Banda, daemon")):
        trials = data["observations"][key]
        for trial in trials:
            if not 1 < trial["cold"]["server"]["pid"] == trial["warm"]["server"]["pid"]:
                raise ValueError("The two builds must use the same Bazel server")
            check_gc(trial["retention"])
        lanes[label] = {
            "hot": [t["retention"]["rss_after_idle"] / 2**20 for t in trials],
            "first": [t["cold"]["seconds"] * 1000 for t in trials],
            "unchanged": [t["warm"]["seconds"] * 1000 for t in trials],
            "work": [
                (t["cold"]["server"]["instructions"] + t["cold"]["client"]["instructions"]) / 1e9
                for t in trials
            ],
        }
    counts = {len(v) for lane in lanes.values() for v in lane.values()}
    if len(counts) != 1 or min(counts) < 8:
        raise ValueError("Missing build trials")
    for lane in lanes.values():
        for values in lane.values():
            if not all(math.isfinite(v) and v > 0 for v in values):
                raise ValueError(f"Invalid readings on {host}")
    cpu = meta["cpu"].removeprefix("AMD Ryzen ").removesuffix(" 24-Cores")
    return {"name": name, "cpu": cpu, "trials": counts.pop(), "lanes": lanes}


def edit_samples(directory, revision, host):
    data = json.loads((directory / "macos-arm64-edits.json").read_text())
    check_release(host, data["native_version"], data["sha256"]["native"], revision)
    if data["sha256"]["stock"] != STOCK[host] or data["bazel"] != BASE:
        raise ValueError("Unverified control for the edit loop")
    lanes, tails = {}, {}
    for label, key in (("stock", "stock"), ("banda", "default")):
        check_gc(data["retention"]["samples"][key])
        lanes[label] = {}
        for phase in ("unchanged", "build_edit", "module_edit"):
            cycles = data["observations"][key][phase]
            if len(cycles) != 30:
                raise ValueError("Expected 30 edit cycles")
            lanes[label][phase] = [c["seconds"] * 1000 for c in cycles]
            summary = data["summary"][key][phase]
            if not math.isclose(summary["p50_ms"], median(lanes[label][phase]), rel_tol=1e-9):
                raise ValueError("The published edit summary differs from its samples")
            tails.setdefault(label, {})[phase] = summary["p95_ms"]
    return {"cpu": data["cpu"], "lanes": lanes, "tails": tails}


def project_samples(file, revision, host):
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
        or config["retention"]["idle_seconds"] != 12
        or config["retention"]["info_keys"] != GC_KEYS
        or config["rss_scope"] != "bazel-server"
    ):
        raise ValueError(f"Incomplete upstream comparison in {file.name}")
    check_release(host, data["banda"]["version"], data["banda"]["sha256"], revision)
    if config["stock"] != {"version": f"bazel {BASE}", "sha256": STOCK[host]}:
        raise ValueError(f"Unverified control in {file.name}")
    samples = {(t["project"], t["lane"], t["round"]): t for t in data["trials"]}
    expected = {(p, lane, r) for p in names for lane in ("stock", "banda") for r in (1, 2, 3)}
    # The chart compares the two stock-compiler configurations. The same run
    # also measures native compiler workers for the six Java and Kotlin targets.
    if revision == 9:
        expected.update((p, "elide", r) for p in JVM for r in (1, 2, 3))
    if len(samples) != len(data["trials"]) or samples.keys() != expected:
        raise ValueError(f"Duplicate or missing upstream trials in {file.name}")
    rows = []
    for project, label in names.items():
        unit, digest = (
            ("objects", "object_bytes") if project in NATIVE else ("classes", "class_bytes")
        )
        row = {"name": label, "native": project in NATIVE}
        for r in (1, 2, 3):
            a, b = (samples[project, k, r]["output"] for k in ("stock", "banda"))
            if a != b or not a.get(unit) or not a.get(digest):
                raise ValueError(f"Unverified output for {project}")
        for lane in ("stock", "banda"):
            trials = [samples[project, lane, r] for r in (1, 2, 3)]
            for t in trials:
                check_gc(t["retention"])
                if set(t["phases"]) != {"cold", "warm", "hot"} or any(
                    p["server_peak_rss"] <= 0 or p["samples"] <= 0 for p in t["phases"].values()
                ):
                    raise ValueError(f"Incomplete memory samples for {project}")
            row[lane] = median(t["retention"]["rss_after_idle"] for t in trials) / 2**20
            row[lane + "_peak"] = (
                median(max(p["server_peak_rss"] for p in t["phases"].values()) for t in trials)
                / 2**20
            )
        rows.append(row)
    cpu = config["host"]["cpu"].removeprefix("AMD Ryzen ").removesuffix(" 24-Cores")
    return {"cpu": cpu, "rows": rows}


# --- Charts ----------------------------------------------------------------------------

LABEL, GAP = 150, 28
BLOCK = (W - 2 * PAD - LABEL - GAP) / 2
COLUMNS = (PAD + LABEL, PAD + LABEL + BLOCK + GAP)


def host_heads(cv, y, hosts):
    for x, host in zip(COLUMNS, hosts, strict=True):
        cv.text(x, y, host["name"], 13.5, "text", 600)
        detail = f"{host['cpu']} · {host['trials']} trials"
        cv.text(x + BLOCK, y, detail, 12.5, "text", cv.body, "ink3", "end")
    cv.line(PAD, y + 12, W - PAD, y + 12, "line")
    return y + 12


def row_label(cv, y, name, hints, size=13.5):
    cv.text(PAD, y, name, size, "text", 600)
    for i, hint in enumerate(hints):
        cv.text(PAD, y + 18 + 16 * i, hint, 12.5, "text", cv.body, "ink3")


def say(cv, what, host, before, after, unit):
    cv.said.append(
        f"{what} on {host}: Bazel {number(before, unit)} {unit}, "
        f"Banda {number(after, unit)} {unit}, {outcome(before, after)[2]}."
    )


def overview(theme, revision, hosts):
    cv = Canvas(theme)
    y = header(
        cv,
        "Building a small C++ program",
        f"Banda Preview {revision} against stock Bazel {BASE}. Medians. Lower is better.",
    )
    y = host_heads(cv, y + 14, hosts)

    # Hot RSS leads: one headline number per host over a shared scale.
    row_label(cv, y + 42, "Hot RSS", ["server memory after", "a forced collection"], 15)
    top = max(median(h["lanes"]["stock"]["hot"]) for h in hosts)
    for x, host in zip(COLUMNS, hosts, strict=True):
        before, after = (median(host["lanes"][k]["hot"]) for k in ("stock", "banda"))
        kind, ink, _ = outcome(before, after)
        aw = cv.arrow(x, y + 46, 30, kind, ink)
        tw = cv.text(
            x + aw + 5, y + 46, f"{abs(after / before - 1):.0%}", 31, "headline", 500, ink
        )
        pair(cv, x + aw + 5 + tw + 68, y + 46, before, after, "MiB", 15)
        x0, span = x + 46, BLOCK - 46
        for i, (label, value, fill) in enumerate(
            (("Bazel", before, "rest"), ("Banda", after, "improved"))
        ):
            by = y + 64 + i * 19
            cv.text(
                x,
                by + 10.5,
                label,
                12.5,
                "text",
                600 if i else cv.body,
                "ink" if i else "ink2",
            )
            cv.bar(x0, by, span * value / top, 13, fill)
        say(cv, "Hot RSS", host["name"], before, after, "MiB")
    y += 118
    cv.line(PAD, y, W - PAD, y, "line")

    rows = (
        ("First build", "new server", "first", "ms"),
        ("Unchanged build", "same server", "unchanged", "ms"),
        ("CPU instructions", "first build, billions", "work", "bn"),
    )
    for i, (name, hint, key, unit) in enumerate(rows):
        base = y + 30 + i * 50
        row_label(cv, base, name, [hint])
        for x, host in zip(COLUMNS, hosts, strict=True):
            before, after = (median(host["lanes"][k][key]) for k in ("stock", "banda"))
            delta(cv, x + 54, base + 8, before, after, 15)
            pair(cv, x + 122, base + 8, before, after, "" if unit == "bn" else unit, 14)
            x0, span = x + 214, BLOCK - 214
            cv.bar(x0, base - 6, span, 7, "rest")
            cv.bar(x0, base + 4, span * after / before, 7, outcome(before, after)[0] == "up" and "caution" or "improved")
            say(cv, name, host["name"], before, after, "billion" if unit == "bn" else unit)
    y += 30 + 3 * 50 - 8
    return finish(
        cv,
        footer(
            cv,
            y,
            [
                "Hot RSS is the Bazel server's resident memory 12 seconds after a confirmed "
                "garbage collection, requested the same way on both servers.",
                "Wall time runs from client launch to exit and includes the compiler. "
                "macOS ran on a development machine and Linux on a dedicated host.",
            ],
        ),
        f"Banda Preview {revision} and Bazel {BASE} building a small C++ program",
    )


def trials(theme, revision, hosts):
    cv = Canvas(theme)
    y = header(
        cv,
        "A new server, a first build and a rebuild",
        f"Small C++ program. Banda Preview {revision} against stock Bazel {BASE}. "
        "Bars are medians and every trial is a dot. Lower is better.",
    )
    y = host_heads(cv, y + 14, hosts)
    rows = (
        ("First build", ["new server,", "wall time"], "first", "ms"),
        ("CPU instructions", ["first build, client", "and server, billions"], "work", "bn"),
        ("Unchanged build", ["same server,", "wall time"], "unchanged", "ms"),
    )
    for i, (name, hints, key, unit) in enumerate(rows):
        base = y + 34 + i * 112
        row_label(cv, base, name, hints, 15)
        for x, host in zip(COLUMNS, hosts, strict=True):
            series = [host["lanes"][k][key] for k in ("stock", "banda")]
            before, after = (median(v) for v in series)
            kind, ink, _ = outcome(before, after)
            aw = cv.arrow(x, base + 2, 22, kind, ink)
            tw = cv.text(
                x + aw + 4, base + 2, f"{abs(after / before - 1):.0%}", 23, "headline", 500, ink
            )
            pair(
                cv,
                x + aw + 4 + tw + 64,
                base + 2,
                before,
                after,
                "" if unit == "bn" else unit,
                14,
            )
            limit, beyond = reach(series, before, 1.24)
            x0, x1 = x + 46, x + BLOCK - 24
            scale = axis(cv, x0, x1, base + 14, base + 58, limit, "" if unit == "bn" else unit)
            for j, (label, values, fill) in enumerate(
                zip(("Bazel", "Banda"), series, ("rest", "improved"), strict=True)
            ):
                by = base + 18 + j * 20
                cv.text(x, by + 11, label, 12.5, "text", 600 if j else cv.body, "ink" if j else "ink2")
                cv.bar(x0, by, median(values) * scale, 14, fill, 0.5)
                shown = [v for v in values if v <= limit]
                for v, dy in zip(shown, swarm([v * scale for v in shown], 2.6, 4.5), strict=True):
                    cv.dot(x0 + v * scale, by + 7 + dy, 2.6, fill)
                for v in values:
                    if v in beyond:
                        text = number(v, unit) + " ›"
                        cv.text(x1, by + 11, text, 12, "value", cv.body, "ink3", "end")
            say(cv, name, host["name"], before, after, "billion" if unit == "bn" else unit)
    y += 34 + 3 * 112 - 26
    return finish(
        cv,
        footer(
            cv,
            y,
            [
                "Instructions count Bazel's own client and server and leave out the compiler. "
                "A figure followed by › marks a trial beyond the axis.",
                "macOS ran on a development machine and Linux on a dedicated host. "
                "Linux counts user-mode instructions.",
            ],
        ),
        f"Every trial of the small C++ build with Banda Preview {revision} and Bazel {BASE}",
    )


def whisker(cv, x0, x1, y, color):
    """How far the uncapped heap reached before the collection: a thin line and a cap."""
    if x1 - x0 < 2:
        return
    cv.line(x0, y, x1, y, color, 1.5, 0.55)
    cv.line(x1, y - 3.5, x1, y + 3.5, color, 1.5, 0.55)


def projects(theme, revision, data):
    cv = Canvas(theme)
    rows = data["rows"]
    y = header(
        cv,
        "Hot RSS across ten open-source builds",
        f"Bazel server memory after a forced collection. Banda Preview {revision} against "
        f"stock Bazel {BASE} on Linux x86-64. Lower is better.",
    )
    before, after = (median(r[k] for r in rows) for k in ("stock", "banda"))
    lower = sum(r["banda"] < r["stock"] for r in rows)
    kind, ink, _ = outcome(before, after)
    aw = cv.arrow(PAD, y + 36, 30, kind, ink)
    tw = cv.text(PAD + aw + 5, y + 36, f"{abs(after / before - 1):.0%}", 31, "headline", 500, ink)
    pair(cv, PAD + aw + 5 + tw + 66, y + 36, before, after, "MiB", 15)
    cv.text(
        PAD + aw + tw + 216,
        y + 36,
        f"median of ten targets, lower on {lower} of {len(rows)}",
        13,
        "text",
        cv.body,
        "ink2",
    )
    cv.said.append(
        f"Median hot RSS across ten targets: Bazel {before:.1f} MiB, Banda {after:.1f} MiB, "
        f"lower on {lower} of {len(rows)}."
    )
    x0, x1 = 420, W - PAD - 30
    y += 62
    # The key sits over the plot and explains the whisker before the reader meets it.
    cv.bar(x0, y + 11, 26, 9, "rest")
    kx = x0 + 34 + cv.text(x0 + 34, y + 20, "hot RSS", 12.5, "text", cv.body, "ink2") + 20
    whisker(cv, kx, kx + 30, y + 15.5, "rest")
    cv.text(kx + 38, y + 20, "peak during the builds, no heap cap", 12.5, "text", cv.body, "ink2")
    limit = max(max(r["stock_peak"], r["banda_peak"]) for r in rows) * 1.03
    height = sum(34 for _ in rows) + 2 * 30
    scale = axis(cv, x0, x1, y + 30, y + height, limit, "MiB", 5)
    group = None
    for r in rows:
        if r["native"] != group:
            group = r["native"]
            cv.text(PAD, y + 20, "C and C++" if group else "Java and Kotlin", 12.5, "text", cv.body, "ink3")
            y += 30
        base = y + 19
        delta(cv, PAD + 54, base, r["stock"], r["banda"], 14)
        pair(cv, PAD + 126, base, r["stock"], r["banda"], "", 13.5)
        cv.text(PAD + 208, base, r["name"], 13.5, "text", 550)
        worse = outcome(r["stock"], r["banda"])[0] == "up"
        for j, (lane, fill) in enumerate((("stock", "rest"), ("banda", "caution" if worse else "improved"))):
            by = y + 6 + j * 12
            cv.bar(x0, by, r[lane] * scale, 9, fill)
            whisker(cv, x0 + r[lane] * scale, x0 + r[lane + "_peak"] * scale, by + 4.5, fill)
        cv.said.append(
            f"{r['name']}: Bazel {r['stock']:.1f} MiB, Banda {r['banda']:.1f} MiB, peaks "
            f"{r['stock_peak']:.0f} and {r['banda_peak']:.0f} MiB."
        )
        y += 34
    y += 36
    return finish(
        cv,
        footer(
            cv,
            y,
            [
                "Each target builds from a new server, rebuilds after an edit and rebuilds "
                "unchanged. Both servers then get the same collection request.",
                "Bars show server RSS after 12 idle seconds following collection. Whiskers show "
                "the highest sampled RSS during the builds.",
                f"{data['cpu']}, three rounds per target, matching class and object bytes.",
            ],
        ),
        f"Hot RSS across ten open-source builds with Banda Preview {revision} and Bazel {BASE}",
    )


def edits(theme, revision, data):
    cv = Canvas(theme)
    lanes = data["lanes"]
    y = header(
        cv,
        "Edit, rebuild, repeat",
        f"TruffleCEL, a project held out of profile training. Banda Preview {revision} against "
        f"stock Bazel {BASE}. Every cycle is a dot. Lower is better.",
    )
    before, after = (median(lanes[k]["build_edit"]) for k in ("stock", "banda"))
    kind, ink, _ = outcome(before, after)
    aw = cv.arrow(PAD, y + 36, 30, kind, ink)
    tw = cv.text(PAD + aw + 5, y + 36, f"{abs(after / before - 1):.0%}", 31, "headline", 500, ink)
    pair(cv, PAD + aw + 5 + tw + 58, y + 36, before, after, "ms", 15)
    cv.text(
        PAD + aw + tw + 190,
        y + 36,
        "median rebuild after a BUILD file edit",
        13,
        "text",
        cv.body,
        "ink2",
    )
    cv.text(W - PAD, y + 36, f"macOS · {data['cpu']} · 30 cycles", 12.5, "text", cv.body, "ink3", "end")
    y += 62
    rows = (
        ("Unchanged", "unchanged"),
        ("BUILD edit", "build_edit"),
        (".bzl edit", "module_edit"),
    )
    x0, x1 = 420, W - PAD - 30
    typical = max(median(v) for v in lanes["stock"].values())
    limit, beyond = reach([v for lane in lanes.values() for v in lane.values()], typical, 1.3)
    step = nice(limit / 4)
    limit = math.ceil(limit / step - 1e-9) * step
    scale = axis(cv, x0, x1, y + 2, y + 3 * 74 - 6, limit, "ms", 4)
    for name, key in rows:
        series = [lanes[k][key] for k in ("stock", "banda")]
        before, after = (median(v) for v in series)
        base = y + 30
        delta(cv, PAD + 54, base, before, after, 14)
        pair(cv, PAD + 122, base, before, after, "ms", 13.5)
        cv.text(PAD + 226, base, name, 13.5, "mono" if name.startswith(".") else "text", 550)
        tails = [data["tails"][k][key] for k in ("stock", "banda")]
        cv.text(
            PAD + 226,
            base + 18,
            f"p95 {number(tails[0], 'ms')} to {number(tails[1], 'ms')} ms",
            12.5,
            "text",
            cv.body,
            "ink3",
        )
        for j, (values, fill) in enumerate(zip(series, ("rest", "improved"), strict=True)):
            cy = y + 20 + j * 26
            cv.text(
                x0 + 8,
                cy + 4,
                "Banda" if j else "Bazel",
                12.5,
                "text",
                600 if j else cv.body,
                "ink" if j else "ink2",
            )
            shown = [v for v in values if v not in beyond]
            for v, dy in zip(shown, swarm([v * scale for v in shown], 2.8, 9.5), strict=True):
                cv.dot(x0 + v * scale, cy + dy, 2.8, fill, 0.9)
            mx = x0 + median(values) * scale
            cv.line(mx, cy - 11, mx, cy + 11, "ink", 1.5)
            far = [v for v in values if v in beyond]
            if far:
                text = f"{len(far)} near {max(far):,.0f} ms ›"
                cv.text(x1, cy + 4, text, 12, "value", cv.body, "ink3", "end")
        cv.said.append(
            f"{name}: Bazel {before:.2f} ms, Banda {after:.2f} ms, 95th percentiles "
            f"{tails[0]:.1f} and {tails[1]:.1f} ms."
        )
        y += 74
    y += 30
    return finish(
        cv,
        footer(
            cv,
            y,
            [
                "Each cycle rebuilds unchanged, edits a BUILD file, then changes a loaded Starlark "
                "module. The harness checks the output each time.",
                "The vertical line is the median. A figure followed by › counts cycles beyond "
                "the axis. Measured on a development machine.",
            ],
        ),
        f"Edit and rebuild cycles on TruffleCEL with Banda Preview {revision} and Bazel {BASE}",
    )


def main(directory, *, revision, epoch, projects_from):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a chart is stale")
    args = parser.parse_args()
    os.environ["SOURCE_DATE_EPOCH"] = epoch
    hosts = [
        build_samples(directory, revision, "macos-arm64", "darwin-arm64", "macOS · Apple silicon"),
        build_samples(directory, revision, "linux-amd64-glibc", "linux-x86_64", "Linux · x86-64"),
    ]
    loop = edit_samples(directory, revision, "darwin-arm64")
    earlier, file = projects_from
    upstream = project_samples(file, earlier, "linux-x86_64")
    charts = {
        "overview": lambda theme: overview(theme, revision, hosts),
        "trials": lambda theme: trials(theme, revision, hosts),
        "edits": lambda theme: edits(theme, revision, loop),
        "projects": lambda theme: projects(theme, earlier, upstream),
    }
    for slug, draw in charts.items():
        for theme in ("light", "dark"):
            svg = draw(theme)
            path = directory / f"{slug}-{theme}.svg"
            if args.check:
                if not path.exists() or path.read_text() != svg:
                    raise SystemExit(f"Stale chart {path}")
            else:
                path.write_text(svg)

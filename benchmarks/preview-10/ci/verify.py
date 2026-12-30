"""Verify the archived CI samples and reproduce the tables in README.md."""

from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from chart import JVM, NATIVE, STOCK  # noqa: E402
from fixtures import check_gc, check_release  # noqa: E402

HOST = "linux-x86_64"
LANES = ("stock", "banda", "elide")


def read_trials():
    raw = (HERE / "linux-amd64-upstream.json").read_bytes()
    if (
        sha256(raw).hexdigest()
        != "e1b6f61dc9a64ee5e9a16a98036e972957c764cfde6d81094080ae3e7448facd"
    ):
        raise ValueError("Samples differ from results.json in artifact 18239783843")
    data = json.loads(raw)
    check_release(HOST, data["banda"]["version"], data["banda"]["sha256"], 10)
    if data["config"]["stock"]["sha256"] != STOCK[HOST] or data["failures"]:
        raise ValueError("Unexpected control or failed comparison")
    rows = {(t["project"], t["lane"], t["round"]): t for t in data["trials"]}
    expected = {
        (p, lane, r)
        for p in JVM | NATIVE
        for lane in (LANES if p in JVM else LANES[:2])
        for r in (1, 2, 3)
    }
    if rows.keys() != expected or len(rows) != len(data["trials"]):
        raise ValueError("Incomplete or duplicate samples")
    for (project, lane, r), trial in rows.items():
        check_gc(trial["retention"])
        if lane == "elide" and (
            trial["routes"]["stock"] or not trial["target_routes"]["elide"]
        ):
            raise ValueError(f"Unexpected compiler route for {project}")
        stock = rows[project, "stock", r]["output"]
        output = trial["output"]
        if (project, lane) == ("dagger", "elide"):
            if any(
                output[key] != stock[key] for key in ("classes", "class_names", "api")
            ):
                raise ValueError("Different Dagger class names or public signatures")
        elif output != stock:
            raise ValueError(f"Different output for {project} in {lane}")
    return rows


def paired_results(samples):
    projects = JVM | NATIVE
    rounds = (1, 2, 3)
    # Count each target's output once, even though we check every round.
    classes = sum(samples[p, "stock", 1]["output"]["classes"] for p in JVM)
    objects = sum(samples[p, "stock", 1]["output"]["objects"] for p in NATIVE)
    pairs = len(projects) * len(rounds)
    total = 0
    phases = {"cold": "First build", "warm": "Source edit", "hot": "Unchanged"}
    for phase, label in phases.items():
        wins = 0
        medians = []
        for project in projects:
            ratios = []
            for r in rounds:
                stock = samples[project, "stock", r]["phases"][phase]["elapsed_ns"]
                banda = samples[project, "banda", r]["phases"][phase]["elapsed_ns"]
                wins += banda < stock
                ratios.append(stock / banda)
            medians.append(median(ratios))
        total += wins
        yield f"| {label} | {wins} of {pairs} | {min(medians):.2f}–{max(medians):.2f}× |"
    yield (
        f"Banda finished first in **{total} of {pairs * len(phases)} paired timings** "
        f"with the same compilers as stock Bazel 9.4.0. Across the ten targets, "
        f"all {classes:,} class files and {objects} object files matched byte for byte."
    )


def table_rows(samples):
    def by_target(project, lane, metric):
        return median(metric(samples[project, lane, r]) for r in (1, 2, 3))

    def edit(t):
        return t["phases"]["warm"]["elapsed_ns"] / 1e6

    def peak(t):
        return max(p["server_peak_rss"] for p in t["phases"].values()) / 2**20

    def hot(t):
        return t["retention"]["rss_after_idle"] / 2**20

    for project, name in JVM.items():
        values = [by_target(project, lane, edit) for lane in LANES]
        yield f"| {name} | " + " | ".join(f"{x:,.1f}" for x in values) + " |"
    for label, metric in (("Peak RSS", peak), ("Hot RSS", hot)):
        values = [median(by_target(p, lane, metric) for p in JVM) for lane in LANES]
        yield f"| {label} | " + " | ".join(f"{x:,.1f}" for x in values) + " |"


if __name__ == "__main__":
    readme = (HERE / "README.md").read_text().splitlines()
    samples = read_trials()
    for line in (*paired_results(samples), *table_rows(samples)):
        print(line)
        if line not in readme:
            raise SystemExit("README.md does not match the recorded results")

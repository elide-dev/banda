"""Compare hot server RSS on the TruffleCEL edit fixture with equal heap limits."""
import hashlib
import json
import platform
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median

root, archive, stock, banda = [Path(arg).resolve() for arg in sys.argv[1:]]
sys.path.insert(0, str(root / "tools"))
from bench_project import REV, SHA, FIXTURE
from upstream.metrics import retention, retention_error, IDLE_SECONDS

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if digest(archive) != SHA:
    raise SystemExit("TruffleCEL source archive does not match the pinned fixture")

def run(executable):
    with tempfile.TemporaryDirectory(prefix="bazel-rss-") as tmp:
        work = Path(tmp)
        with tarfile.open(archive) as src:
            src.extractall(work, filter="data")
        cwd = work / f"trufflecel-{REV}"
        build = cwd / "BUILD.bazel"
        module = cwd / "ts_probe.bzl"
        initial = build.read_text() + "\n" + (FIXTURE / "overlay.txt").read_text()
        rule = (FIXTURE / "ts_probe.bzl").read_text()
        build.write_text(initial)
        module.write_text(rule)
        out = work / "out"
        pidfile = out / "server/server.pid.txt"

        def invoke(*args):
            cmd = [executable, "--ignore_all_rc_files", f"--output_base={out}",
                   "--host_jvm_args=-Xmx512m", *(["--host_jvm_args=-XX:ShenandoahGCHeuristics=compact"] if executable==banda else []), *args]
            proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=180)
            if proc.returncode:
                raise RuntimeError(proc.stderr[-900:])
            return proc.stdout.strip()

        def check(b, m):
            invoke("build", "//:ts_probe", "--jobs=4", "--disk_cache=",
                   "--lockfile_mode=off", "--noshow_progress")
            text = (cwd / "bazel-bin/ts-result.txt").read_text()
            prefix = f"module-{m}|build-{b}|"
            if not text.startswith(prefix) or "VERSION" not in text or ".github/" not in text:
                raise RuntimeError("Unexpected fixture output")
            return hashlib.sha256(text.encode()).hexdigest()

        try:
            outputs = [check(0, 0)]
            pid = int(pidfile.read_text())
            limit = invoke("info", "max-heap-size")
            for n in range(1, 31):
                outputs.append(check(n-1, n-1))
                build.write_text(initial.replace('"build-0"', f'"build-{n}"'))
                outputs.append(check(n, n-1))
                module.write_text(rule.replace("module-0|", f"module-{n}|"))
                outputs.append(check(n, n))
            sample = retention(pidfile, pid, lambda *keys: invoke("info", *keys))
            problem = retention_error(sample, IDLE_SECONDS)
            if problem:
                raise RuntimeError(problem)
            return dict(max_heap=limit, outputs_sha256=hashlib.sha256(
                "".join(outputs).encode()).hexdigest(), **sample)
        finally:
            if pidfile.exists():
                invoke("shutdown")

binaries = {"stock": stock, "banda": banda}
result = dict(platform=platform.system(), arch=platform.machine(), heap="-Xmx512m",
              cycles=30, trufflecel=REV, archive_sha256=SHA, trials=[])
for key, binary in binaries.items():
    result[key] = dict(version=subprocess.check_output([binary, "--version"], text=True).strip(),
                       sha256=digest(binary))
with ThreadPoolExecutor(2) as pool:
    for i in range(3):
        order = list(binaries) if i % 2 == 0 else list(reversed(binaries))
        futures = {k:pool.submit(run, binaries[k]) for k in order}
        pair = {k:f.result() for k,f in futures.items()}
        if pair["stock"]["outputs_sha256"] != pair["banda"]["outputs_sha256"]:
            raise RuntimeError("Fixture outputs diverged")
        result["trials"].append(pair)
        print(i+1, {k:(v["max_heap"], v["rss_after_idle"]/2**20) for k,v in pair.items()},
              file=sys.stderr, flush=True)
result["median_hot_mib"] = {k:median(t[k]["rss_after_idle"] for t in result["trials"])/2**20
                            for k in binaries}
print(json.dumps(result, indent=2))

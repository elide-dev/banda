"""Install one pinned Banda release without consulting the caller's checkout."""

from hashlib import sha256
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile

VERSION = "9.4.0-trufflestar.7"
RELEASE = Path(__file__).resolve().parents[1] / "releases" / f"v{VERSION}"
INSTALLER = "banda-install.exe"
URL = f"https://github.com/elide-dev/banda/releases/download/installer-v{VERSION}/{INSTALLER}"


def targets(version, libc):
    if version not in (VERSION, "v" + VERSION):
        raise ValueError(f"This action supports Banda {VERSION}")
    cpu = platform.machine().lower()
    host = sys.platform + "-" + {"aarch64": "arm64", "amd64": "x86_64"}.get(cpu, cpu)
    if libc == "auto":
        if host in ("darwin-arm64", "linux-arm64"):
            return [host]
        if host == "linux-x86_64":
            # Rhun can select the static build on hosts without a compatible glibc.
            return [host, host + "-musl"]
    if libc == "musl" and host == "linux-x86_64":
        return [host + "-musl"]
    raise ValueError(
        f"Unsupported host or libc for {host}. Use auto or Linux x86-64 musl."
    )


def pin(directory, name):
    sums = (directory / "SHA256SUMS").read_text().splitlines()
    entries = (line.partition("  ") for line in sums)
    matches = [checksum for checksum, _, file in entries if file == name]
    if len(matches) != 1 or not re.fullmatch("[a-f0-9]{64}", matches[0]):
        raise ValueError(f"Expected one SHA-256 pin for {name}")
    return matches[0]


def digest(path):
    if not stat.S_ISREG(path.lstat().st_mode) or path.resolve() != path:
        raise ValueError(f"Expected a regular file at {path.name}")
    result = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def download(installer, env):
    subprocess.run(
        [
            "curl",
            "-q",
            "-fsSL",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--retry",
            "3",
            "-o",
            installer,
            URL,
        ],
        cwd=installer.parent,
        env=env,
        check=True,
    )


def install():
    libc = os.environ["BANDA_LIBC"]
    hosts = targets(os.environ["BANDA_VERSION"], libc)
    installer_pin = pin(RELEASE / "installer", INSTALLER)
    allowed = {pin(RELEASE, f"bazel-9.4.0-trufflestar-native-{host}") for host in hosts}
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if any(ch in str(temp) for ch in "\r\n:"):
        raise ValueError("Invalid runner temporary directory for PATH")

    # Keep the install for later steps. Isolate Rhun's HOME and APE loader cache.
    work = Path(tempfile.mkdtemp(prefix="banda-", dir=temp))
    prefix = work / "app"
    bazel = prefix / "bin" / "bazel"
    try:
        with tempfile.TemporaryDirectory(dir=work) as scratch:
            env = dict(PATH=os.defpath, HOME=scratch, TMPDIR=scratch)
            for key in (
                "GITHUB_STEP_SUMMARY",
                "HTTPS_PROXY",
                "https_proxy",
                "NO_PROXY",
                "no_proxy",
            ):
                if key in os.environ:
                    env[key] = os.environ[key]
            installer = Path(scratch) / INSTALLER
            download(installer, env)
            if digest(installer) != installer_pin:
                raise ValueError("Rhun installer SHA-256 mismatch")
            installer.chmod(0o700)
            args = [
                "/bin/sh",
                installer,
                "--github-actions",
                "--no-path",
                "--no-telemetry",
                "--prefix",
                prefix,
            ]
            if libc == "musl":
                args.append("--libc=musl")
            subprocess.run(args, cwd=scratch, env=env, check=True)
            checksum = digest(bazel)
            if checksum not in allowed:
                raise ValueError("Installed bazel SHA-256 mismatch")
            label = subprocess.check_output(
                [bazel, "--version"], cwd=scratch, env=env, text=True
            )
            if label.strip() != "bazel " + VERSION:
                raise ValueError("Unexpected bazel version")
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            print(f"path={bazel}\nversion={VERSION}\nsha256={checksum}", file=out)
        with open(os.environ["GITHUB_PATH"], "a", encoding="utf-8") as out:
            print(bazel.parent, file=out)
    except Exception:
        shutil.rmtree(work)
        raise


if __name__ == "__main__":
    try:
        install()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except (ValueError, OSError) as error:
        sys.exit(f"Banda setup failed. {error}")

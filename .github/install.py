"""Install one pinned Banda release without consulting the caller's checkout."""

from glob import glob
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

RELEASES = Path(__file__).resolve().parents[1] / "releases"
DOWNLOADS = "https://github.com/elide-dev/banda/releases/download"
INSTALLER = "banda-install.exe"
# Preview 7 published its Rhun installer under a separate signed tag.
SEPARATE_INSTALLER = "9.4.0-trufflestar.7"
# Bump when the cached directory layout changes.
CACHE_SCHEMA = "1"


def pin(directory, name):
    sums = (directory / "SHA256SUMS").read_text().splitlines()
    entries = (line.partition("  ") for line in sums)
    matches = [checksum for checksum, _, file in entries if file == name]
    if len(matches) != 1 or not re.fullmatch("[a-f0-9]{64}", matches[0]):
        raise ValueError(f"Expected one SHA-256 pin for {name}")
    return matches[0]


def installer_folder(version):
    folder = RELEASES / f"v{version}"
    return folder / "installer" if version == SEPARATE_INSTALLER else folder


def supported():
    """List the versions whose Rhun installer is pinned in this checkout."""
    found = []
    for folder in RELEASES.glob("v*"):
        version = folder.name[1:]
        sums = installer_folder(version) / "SHA256SUMS"
        if sums.is_file() and f"  {INSTALLER}\n" in sums.read_text():
            found.append(version)
    return sorted(found, key=lambda v: [int(n) for n in re.findall(r"\d+", v)])


def host():
    cpu = platform.machine().lower()
    return sys.platform + "-" + {"aarch64": "arm64", "amd64": "x86_64"}.get(cpu, cpu)


def targets(libc):
    name = host()
    if libc == "auto":
        if name in ("darwin-arm64", "linux-arm64"):
            return [name]
        if name == "linux-x86_64":
            # Rhun can select the static build on hosts without a compatible glibc.
            return [name, name + "-musl"]
    if libc == "musl" and name == "linux-x86_64":
        return [name + "-musl"]
    raise ValueError(
        f"Unsupported host or libc for {name}. Use auto or Linux x86-64 musl."
    )


def plan():
    """Validate the inputs and derive every pin, path and cache key from them."""
    match = re.fullmatch(
        r"v?((\d+\.\d+\.\d+)-trufflestar\.\d+)", os.environ["BANDA_VERSION"]
    )
    known = supported()
    if not match or match[1] not in known:
        raise ValueError("Unsupported version. This action installs " + ", ".join(known))
    version, base = match.groups()
    libc = os.environ["BANDA_LIBC"]
    hosts = targets(libc)
    cache = os.environ.get("BANDA_CACHE", "true")
    if cache not in ("true", "false"):
        raise ValueError("Set cache to true or false")
    folder = RELEASES / f"v{version}"
    separate = version == SEPARATE_INSTALLER
    installer_pin = pin(installer_folder(version), INSTALLER)
    allowed = sorted(
        pin(folder, f"bazel-{base}-trufflestar-native-{name}") for name in hosts
    )
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if any(ch in str(temp) for ch in "\r\n:"):
        raise ValueError("Invalid runner temporary directory for PATH")
    variant = hosts[0]
    if len(hosts) > 1 and glob("/lib/ld-musl-*") and not glob("/lib*/ld-linux-*"):
        variant = hosts[1]
    # The key names the release and platform. The fingerprint ties it to the
    # exact installer and executables, so new pins can never reuse an old entry.
    fingerprint = sha256(
        "\n".join([CACHE_SCHEMA, installer_pin, *allowed]).encode()
    ).hexdigest()[:16]
    return {
        "version": version,
        "libc": libc,
        "cache": cache == "true",
        "installer": installer_pin,
        "url": f"{DOWNLOADS}/{'installer-' if separate else ''}v{version}/{INSTALLER}",
        "allowed": allowed,
        "temp": temp,
        "prefix": temp / "banda" / f"{version}-{variant}",
        "key": f"banda-{version}-{variant}-{fingerprint}",
    }


def digest(path):
    if not stat.S_ISREG(path.lstat().st_mode) or path.resolve() != path:
        raise ValueError(f"Expected a regular file at {path.name}")
    result = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def verify(prefix, spec, env, scratch):
    """Check a fresh or restored installation before anything can run it."""
    bazel = prefix / "bin" / "bazel"
    for folder, folders, files in os.walk(prefix):
        for name in folders + files:
            mode = (Path(folder) / name).lstat().st_mode
            if not (stat.S_ISDIR(mode) if name in folders else stat.S_ISREG(mode)):
                raise ValueError(f"Unexpected file type at {name}")
    # The bin directory joins PATH, so it may hold nothing except bazel.
    if os.listdir(bazel.parent) != ["bazel"]:
        raise ValueError("Unexpected files beside bazel")
    checksum = digest(bazel)
    if checksum not in spec["allowed"]:
        raise ValueError("Installed bazel SHA-256 mismatch")
    if not os.access(bazel, os.X_OK):
        raise ValueError("Installed bazel is not executable")
    label = subprocess.check_output(
        [bazel, "--version"], cwd=scratch, env=env, text=True
    )
    if label.strip() != "bazel " + spec["version"]:
        raise ValueError("Unexpected bazel version")
    return checksum


def download(installer, url, env):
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
            url,
        ],
        cwd=installer.parent,
        env=env,
        check=True,
    )


def fetch(prefix, spec, env, scratch):
    installer = Path(scratch) / INSTALLER
    download(installer, spec["url"], env)
    if digest(installer) != spec["installer"]:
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
    if spec["libc"] == "musl":
        args.append("--libc=musl")
    subprocess.run(args, cwd=scratch, env=env, check=True)


def write(variable, lines):
    with open(os.environ[variable], "a", encoding="utf-8") as out:
        print("\n".join(lines), file=out)


def prepare():
    spec = plan()
    write(
        "GITHUB_OUTPUT",
        [
            f"cache={str(spec['cache']).lower()}",
            f"key={spec['key']}",
            f"prefix={spec['prefix']}",
            # Later steps use this path because nested actions can change
            # GITHUB_ACTION_PATH inside a composite action.
            f"script={Path(__file__).resolve()}",
        ],
    )


def install():
    spec = plan()
    prefix = spec["prefix"]
    restored = spec["cache"] and os.environ.get("BANDA_CACHE_HIT") == "true"
    # Keep the install for later steps. Isolate Rhun's HOME and APE loader cache
    # outside the prefix so the cache holds the installation alone.
    with tempfile.TemporaryDirectory(prefix="banda-setup-", dir=spec["temp"]) as scratch:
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
        checksum = None
        if os.path.lexists(prefix):
            try:
                checksum = verify(prefix, spec, env, scratch)
            except (ValueError, OSError, subprocess.CalledProcessError) as error:
                source = "cached" if restored else "existing"
                print(f"::warning::Replacing the {source} Banda installation. {error}")
        fresh = checksum is None
        try:
            if fresh:
                if prefix.is_symlink() or prefix.is_file():
                    prefix.unlink()
                elif prefix.exists():
                    shutil.rmtree(prefix)
                prefix.parent.mkdir(parents=True, exist_ok=True)
                fetch(prefix, spec, env, scratch)
                checksum = verify(prefix, spec, env, scratch)
        except BaseException:
            shutil.rmtree(prefix, ignore_errors=True)
            raise
    hit = restored and not fresh
    # A rejected entry keeps its key, so there is nothing to save over it.
    save = spec["cache"] and fresh and not restored
    print(
        f"Banda {spec['version']} "
        + ("restored from the cache and verified" if hit else "installed and verified")
    )
    bazel = prefix / "bin" / "bazel"
    write(
        "GITHUB_OUTPUT",
        [
            f"path={bazel}",
            f"version={spec['version']}",
            f"sha256={checksum}",
            f"cache-hit={str(hit).lower()}",
            f"save={str(save).lower()}",
        ],
    )
    write("GITHUB_PATH", [str(bazel.parent)])


if __name__ == "__main__":
    try:
        {"plan": prepare, "install": install}[sys.argv[1]]()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except (ValueError, OSError) as error:
        sys.exit(f"Banda setup failed. {error}")

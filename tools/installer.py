#!/usr/bin/env python3
"""Wrap the exact Banda release binaries in a signed, online Rhun installer."""

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
RELEASES = "https://github.com/elide-dev/banda/releases/download"
SOURCES = "https://github.com/elide-dev/trufflestar/releases/download"
SEPARATE_INSTALLER = "v9.4.0-trufflestar.7"
RHUN_URL = "https://github.com/elide-dev/rhun/releases/download/0.12/rhun.exe"
RHUN_SHA256 = "e00bea1a2e67725360afa90425bc1531ae52553917bb58476af60b4f28e8c93d"
TARGETS = {
    "darwin-arm64": "macos arm64 base default macos>=12.0",
    "linux-arm64": "linux arm64 base default glibc>=2.17",
    "linux-x86_64": "linux amd64 avx2 default glibc>=2.17",
    "linux-x86_64-musl": "linux amd64 avx2 default musl",
}
NOTICES = (
    "BANDA-LICENSE-MIT.txt",
    "BANDA-NOTICE.txt",
    "BAZEL-LICENSES.txt",
    "LICENSE-APACHE.txt",
    "THIRD-PARTY-NOTICES.txt",
    "TRUFFLESTAR-LICENSE-MIT.txt",
    "TRUFFLESTAR-NOTICE.txt",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(path, pin):
    if digest(path) != pin:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def manifest(text):
    pins = {}
    for line in text.splitlines():
        pin, sep, name = line.partition("  ")
        if (
            not sep
            or not re.fullmatch("[a-f0-9]{64}", pin)
            or not re.fullmatch("[A-Za-z0-9][A-Za-z0-9._-]*", name)
            or name in pins
        ):
            raise ValueError(f"Invalid or duplicate release checksum for {name}")
        pins[name] = pin
    return pins


def archive(path, payload, executable, pins):
    # Bazel binaries already contain compressed archives. Storing the exact bytes
    # avoids recompression and makes the ZIP reproducible across zlib versions.
    entries = [("bin/bazel", executable, 0o755)]
    entries.extend(("share/banda/" + file, file, 0o644) for file in NOTICES)
    total = 0
    with ZipFile(path, "x") as output:
        for name, file, mode in entries:
            data = (payload / file).read_bytes()
            if hashlib.sha256(data).hexdigest() != pins[file]:
                raise ValueError(f"SHA-256 mismatch for {file}")
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = (0o100000 | mode) << 16
            output.writestr(entry, data)
            total += len(data)
            del data
    return f"contents {len(entries)} {total} bin,share"


def native_assets(tag):
    match = re.fullmatch(r"v(\d+\.\d+\.\d+(?:rc\d+)?)-trufflestar\.\d+", tag)
    if not match:
        raise ValueError("Expected a Banda release tag")
    prefix = f"bazel-{match[1]}-trufflestar-native-"
    return {key: prefix + key for key in TARGETS}


def signed_inputs(repo, tag, sums, *, source):
    """Anchor either the staged TruffleStar downloads or an existing Banda release."""
    signed = subprocess.check_output(
        [
            "git",
            "verify-tag",
            "--format=%(tag)%0a%(contents:body)",
            f"refs/tags/{tag}",
        ],
        cwd=repo,
        text=True,
    ).strip()
    if signed != f"{tag}\nSHA256SUMS digest {digest(sums)}":
        raise ValueError("Release tag or signed SHA256SUMS digest differs")
    pins = manifest(sums.read_text())
    binaries = set(native_assets(tag).values())
    required = binaries | set(NOTICES)
    if source:
        editors = {
            name
            for name in pins
            if re.fullmatch(r"trufflestar-\d+\.\d+\.\d+\.vsix", name)
        }
        if len(editors) != 1:
            raise ValueError("Expected one TruffleStar editor package")
        extra = {name + ".sbom.json" for name in binaries} | editors
    elif tag == SEPARATE_INSTALLER:
        extra = set()
    else:
        extra = {"banda-install.exe", "banda.rhun"} | {
            f"banda-{k}.zip" for k in TARGETS
        }
    if set(pins) != required | extra:
        raise ValueError("Review release platforms and notices before building")
    return {name: pins[name] for name in sorted(required)}


def descriptor(tag, payload, dest, pins):
    binaries = native_assets(tag)
    if set(pins) != set(NOTICES) | set(binaries.values()):
        raise ValueError("Review release platforms and notices before building")
    download_tag = f"installer-{tag}" if tag == SEPARATE_INSTALLER else tag
    lines = [
        f"Banda {tag[1:]} 39 aurora #599BFF #29B4AD #8DE1B6",
        "destination xdg banda BANDA_HOME",
        "manifest .banda-manifest",
        "launcher bazel",
    ]
    for key, spec in TARGETS.items():
        path = dest / f"banda-{key}.zip"
        contents = archive(path, payload, binaries[key], pins)
        lines.append(
            f"{spec} store {path.stat().st_size} {digest(path)} "
            f"{RELEASES}/{download_tag}/{path.name}"
        )
        lines.append(contents)
    return "\n".join(lines) + "\n"


def fetch(url, path):
    subprocess.run(
        ["curl", "-fsSL", "--retry", "3", "--proto", "=https", "-o", path, url],
        check=True,
    )


def sign(builder, work, public, dest, key):
    run = work / "elide.run"
    signature = work / "elide.run.sig"
    binary = dest / "banda-install.exe"

    def rhun(*args):
        subprocess.run(["/bin/sh", builder, *args], cwd=work, check=True)

    with public.open("xb") as stream:
        subprocess.run(
            [
                "gpg",
                "--batch",
                "--export-options",
                "export-minimal",
                "--export",
                key + "!",
            ],
            stdout=stream,
            check=True,
        )
    rhun("--prepare", public, dest / "banda.rhun", run)
    subprocess.run(
        [
            "gpg",
            "--no-options",
            "--local-user",
            key + "!",
            "--digest-algo",
            "SHA256",
            "--output",
            signature,
            "--detach-sign",
            run,
        ],
        check=True,
    )
    rhun("--seal", public, run, signature, binary)
    rhun("--verify", public, binary)
    binary.chmod(0o755)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Signed release tag")
    parser.add_argument(
        "--source-repo",
        type=Path,
        help="For a new release, verify inputs against this TruffleStar checkout's signed tag",
    )
    parser.add_argument(
        "--signing-key", required=True, help="OpenPGP primary fingerprint"
    )
    parser.add_argument("--builder", type=Path, help="Local Rhun 0.12 builder")
    parser.add_argument(
        "--payloads", type=Path, help="Local copies of all release assets"
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:rc\d+)?-trufflestar\.\d+", args.tag):
        parser.error("Invalid release tag")
    if not re.fullmatch("[0-9a-fA-F]{40}", args.signing_key):
        parser.error("Use a full GnuPG v4 primary fingerprint")
    out = args.output.resolve()
    if out.exists():
        parser.error("Use a fresh output directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as name:
        work = Path(name)
        source = args.source_repo is not None
        url = f"{SOURCES if source else RELEASES}/{args.tag}"
        payload = args.payloads or work
        sums = payload / "SHA256SUMS"
        if not args.payloads:
            fetch(f"{url}/SHA256SUMS", sums)
        pins = signed_inputs(args.source_repo or ROOT, args.tag, sums, source=source)
        builder = args.builder.resolve() if args.builder else work / "rhun.exe"
        if not args.builder:
            fetch(RHUN_URL, builder)
            builder.chmod(0o755)
        check(builder, RHUN_SHA256)
        if not args.payloads:
            for file in pins:
                fetch(f"{url}/{file}", payload / file)
        dest = work / "publish"
        dest.mkdir()
        if args.tag != SEPARATE_INSTALLER:
            # The final tag also serves as the setup action. Pin the installer
            # and its original inputs in the same release before signing it.
            for file, checksum in pins.items():
                shutil.copyfile(payload / file, dest / file)
                check(dest / file, checksum)
            payload = dest
        (dest / "banda.rhun").write_text(descriptor(args.tag, payload, dest, pins))
        sign(builder, work, work / "release.gpg", dest, args.signing_key)
        checksums = "".join(f"{digest(f)}  {f.name}\n" for f in sorted(dest.iterdir()))
        (dest / "SHA256SUMS").write_text(checksums)
        dest.rename(out)
        print(checksums, end="")


if __name__ == "__main__":
    main()

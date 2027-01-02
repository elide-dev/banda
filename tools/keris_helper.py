#!/usr/bin/env python3
"""Bazel credential helper for explicitly configured Elide services."""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import urlsplit


def credentials(uri, config, now):
    target = urlsplit(uri)
    if (not uri.isascii() or any(ord(c) < 33 or ord(c) == 127 for c in uri)
            or target.scheme not in ("https", "grpcs")
            or not re.fullmatch(r"(rbc|bes|rdl|rbe)\.elide\.dev(:443)?", target.netloc)):
        raise ValueError("invalid authority")
    host = target.hostname
    profile = config["services"][host]
    command = Path(config["keris"])
    signer = Path(profile["key"])
    if not command.is_absolute() or not signer.is_absolute():
        raise ValueError("absolute paths required")
    mode = profile["mode"]
    args = [str(command), "mint", mode, "--aud", "https://" + host,
            "--sub", config["subject"], "--lifetime", "300", "--now", str(now)]
    if mode == "ssh" and host == "rbc.elide.dev" and signer.suffix == ".pub":
        keygen = Path(config["ssh_keygen"])
        if not keygen.is_absolute():
            raise ValueError("absolute ssh-keygen required")
        args += ["--ssh-key", str(signer), "--login", config["login"], "--ssh-keygen", str(keygen)]
    elif mode == "device":
        cert = Path(profile["certificate"])
        if not cert.is_absolute():
            raise ValueError("absolute certificate required")
        args += ["--key", "se:" + str(signer), "--client-cert", str(cert)]
    else:
        raise ValueError("unsupported signer")
    token = subprocess.run(args, check=True, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=8).stdout.strip()
    if len(token) > 12288 or not re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+){2}", token):
        raise ValueError("invalid Keris output")
    expires = datetime.fromtimestamp(now + 240, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"headers": {"Authorization": ["Bearer " + token]}, "expires": expires}


def main():
    try:
        if sys.argv[1:] != ["get"]:
            raise ValueError("expected get")
        request = json.load(sys.stdin)
        path = Path.home() / ".config" / "banda" / "keris.json"
        result = credentials(request["uri"], json.loads(path.read_text()), int(time.time()))
        json.dump(result, sys.stdout)
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
        print("Banda could not obtain Keris credentials", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

#!/bin/sh
# Install Banda, the native distribution of Bazel.
#
#   curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash -s -- --plan
#
# This downloads the signed Rhun installer for the pinned release, checks its
# SHA-256 and runs it with your options. The installer picks the build for
# your OS, CPU and libc, verifies it and links ~/.local/bin/bazel.
#
# Options are passed through. Common ones:
#   --plan                 show what would be installed and stop
#   --libc=musl            static build on Linux x86-64
#   --no-path              leave shell profiles alone
#   --prefix DIR           install under DIR instead of the default
set -eu

TAG=v9.4.0-trufflestar.10
SHA256=9308bdfe66a509a00ba4f7a3466a089185df69f222bd578fd8e15287017601b9
URL=https://github.com/elide-dev/banda/releases/download/$TAG/banda-install.exe

# Everything runs from main so a truncated download cannot execute half a script.
main() {
  for tool in curl mktemp; do
    command -v "$tool" >/dev/null 2>&1 || { echo "banda: $tool is required" >&2; exit 1; }
  done
  work=$(mktemp -d)
  trap 'rm -rf "$work"' EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM
  installer=$work/banda-install.exe

  curl -qfsSL --proto '=https' --proto-redir '=https' --tlsv1.2 --retry 3 -o "$installer" "$URL"

  if command -v sha256sum >/dev/null 2>&1; then
    actual=$(sha256sum "$installer" | cut -d' ' -f1)
  elif command -v shasum >/dev/null 2>&1; then
    actual=$(shasum -a 256 "$installer" | cut -d' ' -f1)
  elif command -v openssl >/dev/null 2>&1; then
    actual=$(openssl dgst -sha256 -r "$installer" | cut -d' ' -f1)
  else
    echo "banda: need sha256sum, shasum or openssl to verify the download" >&2
    exit 1
  fi
  if [ "$actual" != "$SHA256" ]; then
    echo "banda: checksum mismatch for $TAG installer" >&2
    echo "  expected $SHA256" >&2
    echo "  actual   $actual" >&2
    exit 1
  fi

  chmod +x "$installer"
  sh "$installer" "$@"
}

main "$@"

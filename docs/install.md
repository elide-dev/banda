# Install Banda

[Requirements](#requirements) · [Install script](#rhun) · [Bazelisk](#pin-banda-with-bazelisk) · [mise](#mise) · [GitHub Actions](#github-actions) · [Offline bundle](#offline-bundle) · [Direct downloads](#direct-downloads) · [Switch back](#switch-back)

<a id="install-preview-11"></a>

## Requirements

This experimental release tracks **Bazel 9.4.0**. The [previous preview](https://github.com/elide-dev/banda/tree/v9.4.0-trufflestar.10#install-preview-10) remains available.

| Requirement | Preview 11 |
| --- | --- |
| macOS | Apple silicon, macOS 12 or later. Tested on macOS 26. |
| Linux x86-64 | Haswell-class CPU or newer. glibc 2.17 or later, or the static musl build. |
| Linux ARM64 | Armv8.2-A with crypto, CRC and dot product. glibc 2.17 or later. |
| glibc builds | The C++ helpers also need libgcc and libstdc++ with GLIBCXX_3.4.21 and CXXABI_1.3.9. |
| Java | None for the server. Your build actions can still need a JDK, compiler or SDK. |
| Download | One executable of 85 to 91 MiB. Bazel unpacks it once per installation. |

Check the [full CPU requirements](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/platforms/README.md#cpu-targets) for older hosts.

<a id="rhun"></a>

## Install script

```sh
curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash
~/.local/bin/bazel --version
```

Start a new shell if the installer updated your profile. Check `command -v bazel` to see which launcher your shell will use.

The [script](../install.sh) downloads the [signed Rhun installer](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.11) for Preview 11, a 5.7 MiB executable, and checks its pinned SHA-256. The installer verifies its own OpenPGP signature, selects the native release for your CPU, OS and Linux libc, downloads one archive and checks that too. It installs under `~/.local/share/banda` for your account, links `~/.local/bin/bazel` and can add that directory to your shell profile. It refuses to overwrite another launcher. Your next `bazel` command runs the native binary directly.

Pass installer options after `bash -s --`.

| Option | Effect |
| --- | --- |
| `--plan` | Show the selected release, its digest and the destination, then stop |
| `--libc=musl` | Install the static build on Linux x86-64 |
| `--no-path` | Leave shell profiles alone |
| `--prefix DIR` | Install under `DIR` and link `DIR/bin/bazel` |

```sh
curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash -s -- --plan
curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash -s -- --no-path --prefix "$HOME/banda"
```

The second form keeps Bazelisk or mise in charge of `bazel`. Check it with `"$HOME/banda/bin/bazel" --version`.

<details>
<summary><strong>Download and verify the installer yourself</strong></summary>

Piping a script to a shell trusts the server it came from. To avoid that, pin the script to a commit you have read, or run the same steps by hand.

```sh
(
  set -eu
  work=$(mktemp -d)
  trap 'rm -f "$work/banda-install.exe"; rmdir "$work"' EXIT
  cd "$work"
  curl -fLsS --retry 3 -o banda-install.exe \
    https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/banda-install.exe
  sha=f4150dcbfb02072c4f125cabc667ab45317e9d4c5b3c89ed76823eed5c8aa2d5
  if command -v sha256sum >/dev/null; then
    echo "$sha  banda-install.exe" | sha256sum -c -
  else
    echo "$sha  banda-install.exe" | shasum -a 256 -c -
  fi
  chmod u+rx banda-install.exe
  sh ./banda-install.exe
  "$HOME/.local/bin/bazel" --version
)
```

</details>

<a id="bazelisk"></a>

## Pin Banda with Bazelisk

With `9.4.0` in `.bazelversion`, add these two lines to `.bazeliskrc` at the workspace root. Replace older values and remove any conflicting `BAZELISK_BASE_URL`. Each preview gets a separate cache so Bazelisk can distinguish binaries for the same Bazel version.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.11
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.11/bazel-%v-trufflestar-native-%o-%m
```

Run `bazelisk --version` from the workspace, or `bazel --version` if Bazelisk is installed as `bazel`. The template selects glibc on Linux. For static Linux x86-64, append `-musl` to both values.

## Offline bundle

[Download `banda.com`](https://github.com/elide-dev/banda/releases/download/cosmo-v9.4.0-trufflestar.11/banda.com) (227 MiB) for Apple silicon and glibc Linux on x86-64 and ARM64. This experimental Cosmopolitan installer carries three complete native executables. Copy the same file to each host. In a directory with no existing file named `banda`, verify the download and install the matching executable once.

```sh
(
  set -eu
  chmod u+rx ./banda.com
  echo 'e5547a27e0352702f24d64c9220bda0699db1dc59499ee5086d03b9c419512cc  banda.com' | shasum -a 256 -c -
  /bin/sh ./banda.com --banda-install "$PWD/banda"
  ./banda --version
)
```

Both Bash and APE need to read the bundle. If Bash reports `Permission denied`
and APE reports `open failed w/ errno 13`, check `ls -le@ ./banda.com` on
macOS. For a file you own, `chmod u+rx ./banda.com` restores read and
execute access. Adding execute permission alone leaves an unreadable file
unreadable.

Installation works offline. Builds still need their usual toolchains and dependencies. The [Cosmo release](https://github.com/elide-dev/banda/releases/tag/cosmo-v9.4.0-trufflestar.11) includes checksums and notices. See the [launcher and timings](https://github.com/elide-dev/trufflestar/tree/main/tools/banda/cosmo) for how the same file runs on all three hosts.

## mise

Add this entry to `mise.toml`. If you already use the GitHub entry, update its version. Remove any previous `http:banda` entry to avoid installing two copies.

```toml
[tools."github:elide-dev/banda"]
version = "v9.4.0-trufflestar.11"
asset_pattern = 'bazel-9.4.0-trufflestar-native-{{ os(macos="darwin") }}-{{ arch(x64="x86_64") }}'
bin = "bazel"
```

The pattern selects glibc on Linux. For static Linux x86-64, set `asset_pattern` to `"bazel-9.4.0-trufflestar-native-linux-x86_64-musl"`.

```sh
mise install
mise exec -- bazel --version
```

## GitHub Actions

Save this as `.github/workflows/build.yml`. The [setup action](../action.yml) runs the same Rhun installer for the version you name, checks the installer and the native executable against that release’s pinned checksums, and adds `bazel` to the job’s PATH. It leaves shell profiles alone.

```yaml
name: Build with Banda
on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-24.04
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: elide-dev/banda@v1
        id: banda
        with:
          version: 9.4.0-trufflestar.11
      - run: bazel --version
      - run: bazel build //...
```

| Input | Default | Effect |
| --- | --- | --- |
| `version` | `9.4.0-trufflestar.11` | Banda release to install, with or without the leading `v`. Previews 7, 8, 9, 10 and 11 are available. |
| `libc` | `auto` | Set `musl` for the static build on Linux x86-64. |
| `cache` | `true` | Set `false` to download on every run. |

| Output | Value |
| --- | --- |
| `path` | Absolute path to `bazel`. Use it if another tool also changes PATH. |
| `version` | Installed version without the leading `v`. |
| `sha256` | SHA-256 of the installed executable. |
| `cache-hit` | `true` when the installation came from the cache. |

The action works [before or after checkout](../.github/workflows/action.yml). `v1` follows the newest action and its default version follows the newest preview, so set `version` to keep builds reproducible. For a fixed action, pin a commit such as `elide-dev/banda@d496349ffd237c1342e1f093e51076784ef6f82d`, the signed Preview 10 tag.

**Caching.** The first run on each runner OS and CPU saves the verified installation, about 90 MiB, in the [GitHub Actions cache](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching). The key combines the version, platform, libc and the pinned checksums. Later runs restore it and check the executable against the same pins before use. A cached copy that fails the check is discarded and installed again. The cache holds the installation alone. Bazel’s output base, repository cache and disk cache are yours to manage. Runs on other branches and pull requests reuse the entry saved on the default branch. GitHub unpacks a cache entry before the action can check it, so set `cache: false` in release and other privileged workflows.

Use a Linux x86-64, Linux ARM64 or Apple silicon runner on macOS 12 or later. On self-hosted runners, check the [requirements](#requirements) and provide Bash, Python 3, system curl and a `RUNNER_TEMP` directory that allows execution. If curl needs a proxy, set `HTTPS_PROXY`.

## Direct downloads

| Platform | Download |
| --- | --- |
| macOS on Apple silicon, tested on macOS 26 | [ARM64](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/bazel-9.4.0-trufflestar-native-darwin-arm64) |
| Linux on ARM64 | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/bazel-9.4.0-trufflestar-native-linux-arm64) |
| Linux on x86-64, Haswell target | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/bazel-9.4.0-trufflestar-native-linux-x86_64) · [static musl](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/bazel-9.4.0-trufflestar-native-linux-x86_64-musl) |

<details>
<summary><strong>Download, verify and install alongside an existing Bazel</strong></summary>

This installs the matching binary under the name `banda` in a versioned directory. On Linux x86-64 the default is glibc. Set `BANDA_LIBC=musl` in your shell first for the static build.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.11
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) platform=darwin-arm64 ;;
    Linux-aarch64|Linux-arm64) platform=linux-arm64 ;;
    Linux-x86_64)
      platform=linux-x86_64
      if [ "${BANDA_LIBC:-glibc}" = musl ]; then platform=linux-x86_64-musl; fi ;;
    *) echo "No Preview 11 download for this host" >&2; exit 1 ;;
  esac
  asset=bazel-9.4.0-trufflestar-native-$platform
  url=https://github.com/elide-dev/banda/releases/download/$tag
  dest="$HOME/.local/share/banda/$tag/$platform"
  tmp=$(mktemp -d)
  trap 'cd / && rm "$tmp/$asset" "$tmp/SHA256SUMS" && rmdir "$tmp"' EXIT
  cd "$tmp"
  curl -fsSL "$url/SHA256SUMS" -o SHA256SUMS
  check() {
    if command -v sha256sum >/dev/null; then sha256sum -c -
    else shasum -a 256 -c -
    fi
  }
  echo '7f7f1f70f57eae314e1eddb34b02f95c5aa82397f6a1da59e5ecc3197ecf9707  SHA256SUMS' | check
  curl -fsSL "$url/$asset" -o "$asset"
  awk -v file="$asset" '$2 == file' SHA256SUMS | check
  mkdir -p "$dest"
  install -m 755 "$asset" "$dest/banda"
  "$dest/banda" --version
  echo "Add $dest to PATH to use banda"
)
```

The [checked-in checksums](../releases/v9.4.0-trufflestar.11/SHA256SUMS) cover the entire download. You can also [verify the Git tag](../releases/README.md#verify-the-signed-tag). On macOS, the client and server are ad hoc signed individually. The combined executable includes an appended archive and fails strict `codesign` verification. This preview is unnotarized.

</details>

**Other Bazel versions.** For [Bazel 9.3.3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5), use Preview 5. In the Bazelisk or mise examples replace `9.4.0` with `9.3.3` and `trufflestar.11` with `trufflestar.5`. The [Bazel 7, 8 and 10 RC builds](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) are experimental qualification targets.

## Check your installation

Banda supports the name **`bazel`** everywhere, including symlinks, shims, VS Code, MCP and Tern. Substitute `banda` for a side-by-side installation, or `mise exec -- bazel` for mise. From a trusted workspace, try a small package first.

```sh
bazel --version                 # bazel 9.4.0-trufflestar.11
bazel query //...               # find a target
bazel build //examples:hello    # substitute a target from the query
bazel build //examples:hello    # reuse the running server
```

If you see stock Bazel, check `command -v bazel`, the workspace pin and the Bazelisk cache directory. Add `--host_jvm_args=-Dtrufflestar.trace=true` before the command to print each Starlark function TruffleStar runs. Changing startup options restarts the server.

Preview 11 uses compact Shenandoah heuristics and a 512 MiB heap for batch commands and persistent servers. For a larger workspace, try `bazel --host_jvm_args=-Xmx2g build //...`. To switch heuristics, pass `--host_jvm_args=-XX:ShenandoahGCHeuristics=adaptive` before the command.

Keep shared startup settings such as `startup --host_jvm_args=-Xmx4g` in `.bazelrc`. Banda warns about HotSpot-only options such as collector selection and continues. See [sharing startup options with JVM Bazel](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#sharing-startup-options-with-jvm-bazel).

## Switch back

Nothing in your workspace is converted, so switching back is a configuration change.

| Installed with | To return to stock Bazel |
| --- | --- |
| Bazelisk | Remove the two Banda keys from `.bazeliskrc`. Delete `~/.cache/bazelisk-banda` to reclaim the downloads. |
| mise | Remove the Banda entry from `mise.toml` and select stock Bazel. |
| Install script | Delete the `~/.local/bin/bazel` link and `~/.local/share/banda`, or the `--prefix` directory you chose. |
| Direct download | Delete the versioned directory under `~/.local/share/banda`. |

Run `bazel shutdown` first to stop the running server. To compare the two side by side, give stock Bazel its own `--output_base`.

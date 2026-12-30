# ![Banda · Bazel, compiled ahead of time](docs/banda.svg)

**Banda is a native build of Bazel 9.4.0.** GraalVM Native Image compiles the Java server ahead of time. [TruffleStar](https://github.com/elide-dev/trufflestar) JIT-compiles hot Starlark functions. You keep [Bazel’s own Skyframe, action executor and remote execution client](#just-bazel). The server starts without a JVM.

[Preview 9](#install-preview-9) runs on Apple silicon and Linux. Unusual rules and repository fetches can still need [additional Native Image metadata](#status).

## Quick start

**Install with [Rhun](#rhun)** to get `~/.local/bin/bazel`, or [try once with Bazelisk](#bazelisk). The [script](install.sh) verifies the installer and can update your shell profile.

```sh
curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash
~/.local/bin/bazel --version
```

Expect `bazel 9.4.0-trufflestar.9`. Your build actions can still require a JDK.

<a id="bazelisk"></a>

**Or try once with [Bazelisk](https://github.com/bazelbuild/bazelisk)** in a trusted Bazel 9.4.0 workspace. Use `bazel` if that’s your launcher and replace `//:all` with a package such as `//app:all` if needed. On Linux this selects glibc.

```sh
USE_BAZEL_VERSION=9.4.0 \
BAZELISK_HOME="$HOME/.cache/bazelisk-banda/trufflestar.9" \
BAZELISK_FORMAT_URL="https://github.com/elide-dev/banda/releases/download/\
v%v-trufflestar.9/bazel-%v-trufflestar-native-%o-%m" \
bazelisk --batch --output_user_root="$HOME/.cache/banda-try" query //:all
```

The query lists targets using a separate output directory. It leaves your usual server running and your Bazelisk configuration untouched. Replace `query //:all` with `build //app:target` to build a target. For repeated builds, [pin Banda](#pin-banda-with-bazelisk) and drop `--batch` to keep the server warm. [Switch back](#switch-back) at any time.

[Install options](#install-preview-9) · [Performance](#performance) · [How it works](#why-banda-is-fast) · [Compatibility](#just-bazel) · [Disable individual optimizations](#toolchain) · [Developer tools](#developer-tools) · [Offline Cosmo installer](#offline-bundle) · [Build from source](#build-from-source) · [Releases](https://github.com/elide-dev/banda/releases)

### What changes on a real build?

We built [ten upstream targets](#ten-upstream-targets) locally on Linux x86-64. Banda finished first in **[88 of 90 paired timings](benchmarks/preview-9/ci)** against stock Bazel 9.4.0. With the same compilers, all 2,873 class files and 61 object files matched byte for byte.

[Hot RSS](#server-memory) fell on all ten targets. Uncapped peak RSS rose on seven. Across the ten target medians, hot RSS went from 521.5 to **197.5 MiB** and peak RSS from 524.6 to **710.2 MiB**. We measure hot RSS after a verified garbage collection and 12 idle seconds. Both figures cover the server alone.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-9/edits-dark.svg">
  <img src="benchmarks/preview-9/edits-light.svg" width="960" alt="Thirty edit and rebuild cycles on TruffleCEL. The median rebuild after a BUILD file edit took 19.5 ms with Banda and 45.5 ms with stock Bazel.">
</picture>

On an Apple M5 Max, we [edited a BUILD file and a loaded `.bzl` file](#unchanged-builds-and-edits) in a small TruffleCEL probe. Across 30 cycles, even Banda’s slowest rebuild after an edit (23.82 ms) finished before stock Bazel’s fastest unchanged build (37.57 ms). We kept this probe out of profile-guided optimization (PGO) training. [All samples](benchmarks/preview-9/fixtures.md#local-macos-comparison)

**Banda is open source and supported by the [Elide](https://elide.dev) team.** [Source](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/native) · [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT) for original work · [Third-party notices](THIRD_PARTY.md) · [Contribute](CONTRIBUTING.md)

<a id="install-preview-7"></a>
<a id="install-preview-8"></a>

## Install Preview 9

This experimental release tracks **Bazel 9.4.0**. The [previous preview](https://github.com/elide-dev/banda/tree/v9.4.0-trufflestar.8#install-preview-8) remains available.

| Requirement | Preview 9 |
| --- | --- |
| macOS | Apple silicon, macOS 12 or later. Tested on macOS 26. |
| Linux x86-64 | Haswell-class CPU or newer. glibc 2.17 or later, or the static musl build. |
| Linux ARM64 | Armv8.2-A with crypto, CRC and dot product. glibc 2.17 or later. |
| glibc builds | The C++ helpers also need libgcc and libstdc++ with GLIBCXX_3.4.21 and CXXABI_1.3.9. |
| Java | None for the server. Your build actions can still need a JDK, compiler or SDK. |
| Download | One executable of 85 to 91 MiB. Bazel unpacks it once per installation. |

Check the [full CPU requirements](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/platforms/README.md#cpu-targets) for older hosts. Then pick the method that matches how you already run Bazel.

| You want | Use | What changes |
| --- | --- | --- |
| A `bazel` on your PATH in one command | [Rhun](#quick-start) | A link at `~/.local/bin/bazel` |
| The same Banda for everyone on a project | [Bazelisk](#pin-banda-with-bazelisk) | Two keys in `.bazeliskrc` |
| A managed tool version | [mise](#mise) | One entry in `mise.toml` |
| Continuous integration | [GitHub Actions](#github-actions) | One step before your first Bazel command |
| An offline installer for three hosts | [Cosmo](#offline-bundle) | One file carrying three native executables |
| A side-by-side copy next to stock Bazel | [Direct downloads](#direct-downloads) | A `banda` executable in a versioned directory |

<a id="rhun"></a>

### Install script

[Install with Rhun](#quick-start) and start a new shell if the installer updated your profile. Check `command -v bazel` to see which launcher your shell will use.

The [script](install.sh) downloads the [signed Rhun installer](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.9) for Preview 9, a 5.7 MiB executable, and checks its pinned SHA-256. The installer verifies its own OpenPGP signature, selects the native release for your CPU, OS and Linux libc, downloads one archive and checks that too. It installs under `~/.local/share/banda` for your account, links `~/.local/bin/bazel` and can add that directory to your shell profile. It refuses to overwrite another launcher. Your next `bazel` command runs the native binary directly.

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
    https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/banda-install.exe
  sha=c1719e7f1565212f444c5bf1565a24f758787ace2cfc057783b0e199109fad91
  if command -v sha256sum >/dev/null; then
    echo "$sha  banda-install.exe" | sha256sum -c -
  else
    echo "$sha  banda-install.exe" | shasum -a 256 -c -
  fi
  chmod +x banda-install.exe
  sh ./banda-install.exe
  "$HOME/.local/bin/bazel" --version
)
```

</details>

### Pin Banda with Bazelisk

To use Banda for the project, keep `.bazelversion` at `9.4.0` and add these two keys to `.bazeliskrc` at the workspace root. Replace older values and remove any conflicting `BAZELISK_BASE_URL`. Each preview gets a separate cache so Bazelisk can distinguish binaries for the same Bazel version.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.9
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.9/bazel-%v-trufflestar-native-%o-%m
```

Run `bazelisk --version` from the workspace, or `bazel --version` if Bazelisk is installed as `bazel`. The template selects glibc on Linux. For static Linux x86-64, append `-musl` to both values.

### Offline bundle

[Download `banda.com`](https://github.com/elide-dev/banda/releases/download/cosmo-v9.4.0-trufflestar.9/banda.com) (267 MiB) for Apple silicon and glibc Linux on x86-64 and ARM64. This experimental Cosmopolitan installer carries three complete native executables. Copy the same file to each host. In a directory with no existing file named `banda`, verify the download and install the matching executable once.

```sh
(
  set -eu
  echo 'eb58ca4a828a37b5637914eedaafb7d5db79735c679e400001bf2274747a5f1e  banda.com' | shasum -a 256 -c -
  chmod +x ./banda.com
  /bin/sh ./banda.com --banda-install "$PWD/banda"
  ./banda --version
)
```

Installation works offline. Builds still need their usual toolchains and dependencies. The [Cosmo release](https://github.com/elide-dev/banda/releases/tag/cosmo-v9.4.0-trufflestar.9) includes checksums and notices. See the [launcher and timings](https://github.com/elide-dev/trufflestar/tree/main/tools/banda/cosmo) for how the same file runs on all three hosts.

### mise

Add this entry to `mise.toml`. If you already use the GitHub entry, update its version. Remove any previous `http:banda` entry to avoid installing two copies.

```toml
[tools."github:elide-dev/banda"]
version = "v9.4.0-trufflestar.9"
asset_pattern = 'bazel-9.4.0-trufflestar-native-{{ os(macos="darwin") }}-{{ arch(x64="x86_64") }}'
bin = "bazel"
```

The pattern selects glibc on Linux. For static Linux x86-64, set `asset_pattern` to `"bazel-9.4.0-trufflestar-native-linux-x86_64-musl"`.

```sh
mise install
mise exec -- bazel --version
```

### GitHub Actions

Save this as `.github/workflows/build.yml`. The [setup action](action.yml) runs the same Rhun installer, checks the installer and the native executable against the signed release’s pinned checksums, and adds `bazel` to the job’s PATH. It leaves shell profiles alone.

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
      - uses: elide-dev/banda@71fa1a5f71c316b3de8bbb81034e3bc94f7f493b # v9.4.0-trufflestar.9
        id: banda
      - run: bazel --version
      - run: bazel build //...
```

The action works [before or after checkout](.github/workflows/action.yml). The signed Preview 9 tag pins the action and the downloads it verifies. Set `with: {libc: musl}` for static Linux x86-64. The step exposes `path`, `version` and `sha256`. Use `steps.banda.outputs.path` if another tool also changes PATH.

Use a Linux x86-64, Linux ARM64 or Apple silicon runner on macOS 12 or later. On self-hosted runners, check the [requirements](#install-preview-9) and provide Bash, Python 3, system curl and a `RUNNER_TEMP` directory that allows execution. If curl needs a proxy, set `HTTPS_PROXY`.

### Direct downloads

| Platform | Download |
| --- | --- |
| macOS on Apple silicon, tested on macOS 26 | [ARM64](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/bazel-9.4.0-trufflestar-native-darwin-arm64) |
| Linux on ARM64 | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/bazel-9.4.0-trufflestar-native-linux-arm64) |
| Linux on x86-64, Haswell target | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/bazel-9.4.0-trufflestar-native-linux-x86_64) · [static musl](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/bazel-9.4.0-trufflestar-native-linux-x86_64-musl) |

<details>
<summary><strong>Download, verify and install alongside an existing Bazel</strong></summary>

This installs the matching binary under the name `banda` in a versioned directory. On Linux x86-64 the default is glibc. Set `BANDA_LIBC=musl` in your shell first for the static build.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.9
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) platform=darwin-arm64 ;;
    Linux-aarch64|Linux-arm64) platform=linux-arm64 ;;
    Linux-x86_64)
      platform=linux-x86_64
      if [ "${BANDA_LIBC:-glibc}" = musl ]; then platform=linux-x86_64-musl; fi ;;
    *) echo "No Preview 9 download for this host" >&2; exit 1 ;;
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
  echo '41cd606985f465c48c1b4ced3b951b0c9e6bb767d0380e2c2b534b66e475e4bc  SHA256SUMS' | check
  curl -fsSL "$url/$asset" -o "$asset"
  awk -v file="$asset" '$2 == file' SHA256SUMS | check
  mkdir -p "$dest"
  install -m 755 "$asset" "$dest/banda"
  "$dest/banda" --version
  echo "Add $dest to PATH to use banda"
)
```

The [checked-in checksums](releases/v9.4.0-trufflestar.9/SHA256SUMS) cover the entire download. You can also [verify the Git tag](releases/README.md#verify-the-signed-tag). On macOS, the client and server are ad hoc signed individually. The combined executable includes an appended archive and fails strict `codesign` verification. This preview is unnotarized.

</details>

**Other Bazel versions.** For [Bazel 9.3.3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5), use Preview 5. In the Bazelisk or mise examples replace `9.4.0` with `9.3.3` and `trufflestar.9` with `trufflestar.5`. The [Bazel 7, 8 and 10 RC builds](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) are experimental qualification targets.

### Check your installation

Banda supports the name **`bazel`** everywhere, including symlinks, shims, VS Code, MCP and Tern. Substitute `banda` for a side-by-side installation, or `mise exec -- bazel` for mise. From a trusted workspace, try a small package first.

```sh
bazel --version                 # bazel 9.4.0-trufflestar.9
bazel query //...               # find a target
bazel build //examples:hello    # substitute a target from the query
bazel build //examples:hello    # reuse the running server
```

If you see stock Bazel, check `command -v bazel`, the workspace pin and the Bazelisk cache directory. Add `--host_jvm_args=-Dtrufflestar.trace=true` before the command to print each Starlark function TruffleStar runs. Changing startup options restarts the server.

Keep shared startup settings such as `startup --host_jvm_args=-Xmx4g` in `.bazelrc`. Banda warns about HotSpot-only options such as collector selection and continues. See [sharing startup options with JVM Bazel](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#sharing-startup-options-with-jvm-bazel).

### Switch back

Nothing in your workspace is converted, so switching back is a configuration change.

| Installed with | To return to stock Bazel |
| --- | --- |
| Bazelisk, one command | Run your usual command. The example exits after the query. Its output lives in `~/.cache/banda-try`. |
| Bazelisk, pinned | Remove the two Banda keys from `.bazeliskrc`. Delete `~/.cache/bazelisk-banda` to reclaim the downloads. |
| mise | Remove the Banda entry from `mise.toml` and select stock Bazel. |
| Install script | Delete the `~/.local/bin/bazel` link and `~/.local/share/banda`, or the `--prefix` directory you chose. |
| Direct download | Delete the versioned directory under `~/.local/share/banda`. |

Run `bazel shutdown` first to stop the running server. To compare the two side by side, give stock Bazel its own `--output_base`.

<a id="benchmarks"></a>

## Performance

We compare Banda with stock Bazel 9.4.0 on the same host and inputs. The compiler stays the same unless the table explicitly adds `rules_elide`. **Memory figures cover the Bazel server process alone.** Peak RSS measures demand during builds. Hot RSS measures what remains resident after collection. Each table names the binary it measured. The reports record its SHA-256 so you can match it to a [release manifest](releases).

### Startup and first build

A first build starts a new server on an empty output base, loads and analyzes the workspace, then compiles and links a small C++ program. Downloads and installation are primed beforehand. We also use this sample for PGO training.

<details>
<summary>Compare first builds, unchanged builds and memory on macOS and Linux</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-9/overview-dark.svg">
  <img src="benchmarks/preview-9/overview-light.svg" width="960" alt="Small C++ build with Banda Preview 9 and stock Bazel 9.4.0. Hot RSS was 162 MiB against 387 MiB on an Apple M5 Max and 155 MiB against 357 MiB on Linux x86-64. First builds took 4,490 against 5,721 ms and 520 against 2,311 ms.">
</picture>

</details>

| Host | Binary | Stock | Banda | Speedup | Server instructions |
| --- | --- | ---: | ---: | ---: | ---: |
| Linux x86-64 · Threadripper PRO 9965WX · nine trials | [Preview 9 glibc](benchmarks/preview-9/linux-amd64-glibc-build.md) | 2,311 ms | **520 ms** | 4.4× | 44.0 B → 4.0 B |
| Linux x86-64 · Threadripper PRO 9965WX · nine trials | [Preview 9 static musl](benchmarks/preview-9/linux-amd64-musl-build.md) | 2,314 ms | **533 ms** | 4.3× | 43.3 B → 4.0 B |
| macOS · Apple M5 Max · eight trials | [Preview 9](benchmarks/preview-9/macos-arm64-build.md) | 5,721 ms | **4,490 ms** | 1.27× | 62.5 B → 8.5 B |

The instruction counts show the difference. Stock Bazel retired seven to eleven times as many server instructions for the same build. A JVM has to start, load classes and warm up bytecode before it can do that work. Banda’s server is already machine code. On the Mac both sides also configure the local C++ toolchain. An [earlier trace](https://github.com/elide-dev/trufflestar/blob/main/integration/native/results/README.md#earlier-apple-m5-max-client-and-heap-experiments-2026-12-13) attributed about three seconds of a first build to that step.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-9/trials-dark.svg">
  <img src="benchmarks/preview-9/trials-light.svg" width="960" alt="Every trial of the small C++ build. First build, CPU instructions and unchanged build on macOS and Linux, with Banda lower in all six comparisons.">
</picture>

On [three GitHub-hosted runners](https://github.com/elide-dev/trufflestar/tree/main/tools/banda/cosmo#launch-results), the native Preview 9 client printed `--version` in a median of 2.4 ms on Linux x86-64, 1.4 ms on Linux ARM64 and 9.6 ms on Apple silicon. That experiment compares launch methods and has no stock Bazel control.

### Unchanged builds and edits

This is the loop you sit in all day. The server is running and you build again, with or without a change.

| Task | Host and binary | Stock | Banda | Speedup |
| --- | --- | ---: | ---: | ---: |
| Unchanged C++ build | Linux x86-64 · Preview 9 glibc | 140.0 ms | **16.7 ms** | 8.4× |
| Unchanged C++ build | Linux x86-64 · Preview 9 static musl | 125.8 ms | **20.9 ms** | 6.0× |
| Unchanged C++ build | Apple M5 Max · Preview 9 | 65.4 ms | **21.9 ms** | 3.0× |
| Unchanged TruffleCEL probe | Apple M5 Max · Preview 9 | 40.7 ms | **17.2 ms** | 2.4× |
| BUILD file edit | Apple M5 Max · Preview 9 | 45.5 ms | **19.5 ms** | 2.3× |
| Loaded `.bzl` edit | Apple M5 Max · Preview 9 | 45.7 ms | **19.5 ms** | 2.3× |

The two edit rows re-evaluate Starlark on every cycle. The [TruffleCEL probe](benchmarks/preview-9/fixtures.md) ran 30 cycles per configuration on one server. Its 95th percentile for a BUILD edit was 23.3 ms with Banda and 62.6 ms with stock. An unchanged C++ build retired 299 million instructions with Banda and 2,367 million with stock.

Stock Bazel’s unchanged build on Linux spread widely in the Preview 9 runs, from 78 to 480 ms, while Banda’s stayed between 12.5 and 24.6 ms. The Preview 8 runs on the same host had stock at [82 ms and Banda at 14.2 ms](benchmarks/preview-8/linux-amd64-glibc-build.md). The chart above shows each trial.

### Server memory

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-9/projects-dark.svg">
  <img src="benchmarks/preview-9/projects-light.svg" width="960" alt="Hot RSS across ten open-source builds on Linux x86-64. The median fell from 521.5 MiB with stock Bazel to 197.5 MiB with Banda, and was lower on all ten.">
</picture>

**Hot RSS** is what a warm server keeps resident while it waits for your next command. After the timed builds, the harness asks each server for a collection, checks that the GC count increased and waits 12 seconds before sampling. Stock Bazel and Banda get the same request.

**Peak RSS** is the highest sample during the builds. The thin whiskers on the chart show these peaks. Neither server runs with a heap cap. A larger peak matters on a memory-constrained host even if the collector later returns those pages.

| Workload | Host and binary | Hot RSS, stock → Banda | Peak RSS, uncapped, stock → Banda |
| --- | --- | ---: | ---: |
| C++ sample | Apple M5 Max · Preview 9 | 387.5 → **161.6 MiB** | 503.5 → 268.5 MiB |
| TruffleCEL edits | Apple M5 Max · Preview 9 | 516.6 → **138.5 MiB** | 521.6 → 225.3 MiB |
| C++ sample | Linux x86-64 · Preview 9 glibc | 357.4 → **154.5 MiB** | 367.8 → 327.8 MiB |
| C++ sample | Linux x86-64 · Preview 9 static musl | 353.3 → **239.0 MiB** | 366.3 → 412.0 MiB |
| [Ten targets](#ten-open-source-projects), median | Linux x86-64 · Preview 9 glibc | 521.5 → **197.5 MiB** | 524.6 → 710.2 MiB |
| [Ten projects](https://github.com/elide-dev/trufflestar/blob/main/integration/native/results/upstream/post-gc-m5.md), median | Apple M5 Max · development build | 472.7 → **183.9 MiB** | 749.3 → 502.6 MiB |

Banda’s hot RSS was lower in every one of these comparisons, by 32% on static musl and by 56% to 73% elsewhere. On Linux the static musl build and seven of the ten upstream targets (the six Java and Kotlin libraries and Abseil) peaked higher than stock.

<a id="ten-open-source-projects"></a>

### Ten upstream targets

The [upstream suite](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/tools/upstream) builds ten libraries from nine repositories with the same compilers on both sides. Three paired rounds rotate which configuration goes first. Each trial uses a disposable checkout, a fresh output base and four jobs. The harness requires **matching class or object bytes** between stock and Banda before it reports a time.

We ran the [published Preview 9 glibc binary](releases/v9.4.0-trufflestar.9/SHA256SUMS) on a dedicated Linux x86-64 runner. These builds ran locally after fetching dependencies. They measure individual targets. [Full report, raw trials and reproduction steps](benchmarks/preview-9/ci).

| Project | Language | Outputs compared | First build | Source edit | Unchanged | Hot RSS, MiB |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| [Brotli](https://github.com/google/brotli) | C | 23 objects | 1.66× | 1.37× | 4.72× | 395 → 169 |
| [Snappy](https://github.com/google/snappy) | C++17 | 2 objects | 1.74× | 1.28× | 5.45× | 396 → 167 |
| [RE2](https://github.com/google/re2) | C++17 | 22 objects | 1.13× | 1.11× | 5.10× | 432 → 172 |
| [Abseil Strings](https://github.com/abseil/abseil-cpp) | C++17 | 14 objects | 1.37× | 1.32× | 6.39× | 443 → 184 |
| [Flogger Checks](https://github.com/google/flogger) | Java 8 | 1 class | 1.42× | 2.17× | 5.07× | 537 → 197 |
| [Flogger](https://github.com/google/flogger) | Java 8 | 8 classes | 1.27× | 1.41× | 2.85× | 577 → 205 |
| [Dagger Hilt IR](https://github.com/google/dagger) | Kotlin 2.2 | 26 classes | 1.22× | 1.10× | 5.06× | 516 → 198 |
| [TruffleCEL](https://github.com/elide-dev/trufflecel) | Java 25 | 193 classes | 1.27× | 1.24× | 3.92× | 541 → 207 |
| [Guice](https://github.com/google/guice) | Java 11 | 473 classes | 1.34× | 1.09× | 4.97× | 527 → 198 |
| [Closure Compiler](https://github.com/google/closure-compiler) | Java 21 | 2,172 classes | 1.13× | 1.02× | 2.76× | 556 → 213 |

Speedups are medians of three paired ratios of stock time to Banda time. Banda had the faster median in all 30 comparisons. A source edit often spends most of its time in the compiler. For Closure Compiler that left only a 2% difference. [All timings, ranges and peaks](benchmarks/preview-9/ci/linux-amd64-upstream.md)

### Adding native compilers

Stock Bazel and Banda use the same compiler. The last column adds [`rules_elide`](https://github.com/elide-dev/rules_elide/tree/091d8906e7869c6ebd4e8ebb7fa43405a929babf) and Elide 1.7.0-rc.4. Its JavaBuilder adapter sends supported requests to native `elide javac` workers and keeps stock JavaBuilder available for other requests. The Kotlin target uses the Elide Kotlin adapter. We timed each rebuild from client launch to exit with the server already running.

| Recompile after one source edit | Stock Bazel | Banda | Banda + Elide |
| --- | ---: | ---: | ---: |
| Guice | 1,521 ms | 1,397 ms | **877 ms** |
| Flogger | 299 ms | 234 ms | **144 ms** |
| Flogger Checks | 194 ms | 97 ms | **49 ms** |
| TruffleCEL | 1,456 ms | 1,172 ms | **1,019 ms** |
| Closure Compiler | 5,650 ms | **5,564 ms** | 5,925 ms |
| Dagger Hilt IR | 1,000 ms | 938 ms | **358 ms** |
| Hot RSS, median across these six targets | 539 MiB | **201 MiB** | 226 MiB |
| Peak RSS, median across these six targets | **549 MiB** | 769 MiB | 1,217 MiB |

The harness appends a comment to one Java or Kotlin file to trigger recompilation. All five Java targets produced identical class bytes. Dagger’s Kotlin classes had matching public JVM signatures but different bytes with the Elide toolchain. Memory covers the server only and excludes compiler workers. [See compiler routing, method and samples](benchmarks/preview-9/ci).

### Read these numbers carefully

- **The small C++ sample is also a PGO training workload.** It measures a project shape the optimizer has seen. The TruffleCEL probe and the four C and C++ projects were held out of training.
- The ten-target study uses local execution. Remote execution and cache hits are covered by [separate checks](https://github.com/elide-dev/trufflestar/tree/main/integration/native/remote).
- **The Mac is a development machine.** The Linux host is a dedicated benchmark runner. Compare binaries within a host, never across hosts.
- **Peak RSS is uncapped.** Read hot RSS for the footprint. RSS is sampled about every 10 ms and can miss short peaks. Wall time runs from client launch to exit and includes compiler actions.
- Three rounds per project is a regression screen. The reports give the range of every paired ratio.

To repeat the release comparison, run the [replay script](https://github.com/elide-dev/trufflestar/blob/main/tools/banda/benchmark_release.py) from a [TruffleStar checkout](https://github.com/elide-dev/trufflestar) on an idle Apple silicon Mac or Linux x86-64 machine. It verifies each download against the release pins before timing it.

```sh
python3 tools/banda/benchmark_release.py dist/preview-9-replay \
  --tag v9.4.0-trufflestar.9 --baseline v9.4.0-trufflestar.8
tools/report-bench dist/preview-9-replay/build.json
```

[Raw samples, ranges and instruction counts](benchmarks/preview-9/fixtures.md) · [Redraw the charts](benchmarks/preview-9/README.md#redraw-the-charts) · [Memory protocol](https://github.com/elide-dev/trufflestar/tree/main/tools/upstream#post-gc-rss-and-peak-rss) · [Run the ten upstream targets](https://github.com/elide-dev/trufflestar/tree/main/tools/upstream#run-locally)

## Why Banda is fast

Stock Bazel ships a C++ client, a server JAR and an embedded JDK. Every new server boots a JVM, loads thousands of classes and interprets bytecode until the JIT catches up. Banda does that work once, at release time.

| Layer | What Banda does | Built with |
| --- | --- | --- |
| Server | Compiles Bazel’s server ahead of time into one native executable. There is no JVM boot, class loading or bytecode warmup. A profile recorded from a build, query and edit session guides the optimizer. | GraalVM Native Image with PGO |
| Client | Builds Bazel’s own C++ client at `-O3` with ThinLTO and dead stripping. It polls for a new server every 10 ms for the first 400 ms instead of every 100 ms and skips a time zone lookup on quiet commands. | Elide LLVM, Clang and LLD |
| Memory | Uses a collector that returns pages to the OS, so hot RSS stays low. Thread-local allocation buffers start at 32 KiB because Bazel starts many short-lived workers. | Shenandoah |
| Starlark | Runs every resolved Starlark function as a tree of Truffle nodes. Hot functions compile to machine code inside the same native image. Compilation waits for a hotness threshold of 5,000, so macros that run a few hundred times while a workspace loads never pay for the compiler. | TruffleStar on Truffle |
| Threads | Keeps Bazel’s virtual threads. Caps the pool that creates execution root symlinks at eight threads, down from 200, and sizes the filesystem checker to the host. | Elide continuations |
| Local RPC | Serves the client’s gRPC connection from a native listener and event loops. Netty still handles HTTP/2 framing and flow control. | Bemo, on Apple silicon and glibc Linux x86-64 |
| Command output | Writes stdout and stderr messages straight into a sized buffer from a plan compiled out of Bazel’s protobuf schema at build time. | TruffleData |
| Starlark JSON | Decodes `json.decode` input in one native pass and builds Starlark lists and dictionaries from the result. | TruffleData with Myna, on Apple silicon and glibc Linux |
| Native libraries | Links Bazel’s Unix JNI library and zstd-jni into the server, so nothing is extracted to a temporary directory at startup. | Static JNI |
| Incremental state | Reuses correct workspace symlinks instead of recreating them and skips an empty action cache journal write on a clean build. | Small patches to Bazel |

Most of the measured gain comes from the server, client and memory rows. On the C++ sample, the same Banda binary with Starlark compilation switched off measured within 1% of the default on the first build and within a millisecond on the unchanged one. The JIT is there for workspaces that run the same Starlark many times. See the [TruffleStar evaluator notes](https://github.com/elide-dev/trufflestar#how-trufflestar-runs-starlark) for standalone measurements.

### Toolchain

| Component | Role in Preview 9 |
| --- | --- |
| [TruffleStar](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/bazel#which-evaluator-runs) | Executes resolved Starlark statements and expressions directly. Truffle compiles hot functions to machine code. |
| [Elide’s GraalVM fork 25.7.0-elide.17](https://github.com/elide-dev/graal/releases/tag/gvm-elide-25.7.0-elide.17) | Builds the profile-guided Native Image server with Shenandoah, virtual threads and the Truffle JIT. |
| [Elide LLVM 2026.12.5](https://github.com/elide-dev/toolchain/releases/tag/v2026.12.5) | Supplies Clang, LLD and target libraries. The C++ client uses ThinLTO. The server links [Unix JNI and Zstandard](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#static-jni) statically. |
| [TruffleData 0.30.0](https://github.com/elide-dev/truffledata/tree/v0.30.0) | Compiles the Bazel command schema into a [build-time plan](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/protobuf/GenerateRunResponsePlan.java) for streaming stdout and stderr on all four distributions. |
| [Myna 0.30.0](https://github.com/elide-dev/myna/tree/v0.30.0) | Binds TruffleData’s native JSON decoder through Truffle cells on Apple silicon and glibc Linux. Static musl uses Bazel’s decoder. |
| [Bemo 0.7.0](https://github.com/elide-dev/bemo/tree/v0.7.0) | Handles local daemon sockets on Apple silicon and glibc Linux x86-64. Bazel still manages remote cache and execution connections. |

Each native path has a startup switch that selects Bazel’s original code, which makes it easy to isolate a problem. See the [transport and serialization guide](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#daemon-transport-and-serialization).

```sh
bazel --host_jvm_args=-Dtrufflestar.bemo=false query //...          # Bazel's Netty listener
bazel --host_jvm_args=-Dtrufflestar.truffledata=false query //...   # generated protobuf marshaller
bazel --host_jvm_args=-Dtrufflestar.json=false query //...          # Bazel's JSON decoder
```

[Constrained BUILD evaluation](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/bazel/sandbox.md) is opt-in for one selected package. Bazel still controls action isolation. [Release diagnostics](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#netty-release-settings) explain how to enable Netty leak detection on a separate daemon.

### Compiling Starlark

The first Truffle compilation threshold for workspace and loaded Starlark code is **5,000**, the same as in Preview 8. Short builds spend less time compiling one-off code. Hot functions can still reach the optimizing compiler. Truffle compiles the two paths through a conditional separately. To compare with the earlier threshold, run `bazel --host_jvm_args=-Dpolyglot.engine.FirstTierCompilationThreshold=400 build //your:target`. Changing this startup option starts a fresh server.

### Incremental builds

Banda reuses correct workspace symlinks in the execution root. The [filesystem checker](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#incremental-builds) defaults to one worker per host CPU up to eight. Use `--experimental_fsvc_threads=200` after `build` to compare the upstream limit. On Linux you can opt into `--watchfs` on a local workspace. On macOS Banda scans even with that flag because FSEvents could miss rapid edits.

<a id="just-bazel"></a>

## It’s just Bazel

Banda is a different way to compile Bazel. It is neither a rewrite nor a compatible reimplementation. We can run Skyframe and the execution engine natively today and still pick up changes to them from upstream. [How the server works and where Rust fits](https://github.com/elide-dev/trufflestar/blob/main/docs/native-bazel.md).

**What stays upstream.** The release starts from the [Bazel 9.4.0 source](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) at a pinned, checksummed commit. The client is Bazel’s C++ client. It talks to one server per output base over Bazel’s gRPC command protocol. That server runs Bazel’s Skyframe, action cache, sandbox, persistent workers, remote cache, remote execution and build event stream. Your BUILD files, `.bzl` rules, `MODULE.bazel`, lockfile, flags and `.bazelrc` are read by the same code that reads them today. There is nothing to migrate and [switching back](#switch-back) is a configuration change.

**The changes are small enough to read.** The patches against Bazel 9.4.0 total about 1,500 lines across 20 files in [integration/native](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/native) and [integration/bazel](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/bazel). The Native Image is compiled from Bazel’s release server JAR with those classes placed ahead of it. The rest is new code beside Bazel.

| What changed | How |
| --- | --- |
| How the server is compiled | [Native Image](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#how-the-build-works) instead of a JAR on an embedded JDK. The work draws on [Bazel PR 30282](https://github.com/bazelbuild/bazel/pull/30282). |
| Which evaluator runs Starlark | [TruffleStar](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/bazel#which-evaluator-runs) executes every resolved function body. Bazel still parses and resolves the files, binds arguments, loads modules and supplies the builtins and native rules. |
| A few hot paths | Launcher polling, symlink reuse, thread pool sizes, the action cache journal and local RPC, each in its [own patch](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#native-lookup-paths). |
| What was added | [`bazel mcp`](#bazel-mcp), [Tern dashboards](#tern) and build debugging from [VS Code](#vs-code) over Bazel’s Starlark debug server, bound to loopback. |

**We check compatibility against stock Bazel.**

- Stock and Banda must produce [identical class and object bytes](#ten-open-source-projects) on ten upstream targets with stock compilers before a benchmark counts.
- The [workspace check](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/bazel/check-workspace) compares query output, lockfiles, transitions, aspects, action contents and error stacks. It runs with Bazel’s interpreter classes removed from the server JAR, so a pass cannot come from a silent fallback.
- The [command check](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/native/commands) compares test results, exit codes and complete JSON and binary build event streams.
- Separate checks cover [Java, Rust, Go, Swift and Android toolchains](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/toolchains/README.md), [TLS, remote cache and remote execution](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/remote/README.md), and sandboxed persistent workers.

**It follows upstream.** A new Bazel release means rebasing a set of small patches. The same overlay has been adapted to [Bazel 7.7.3, 8.9.0 and 10.0.0rc5](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) and built natively as qualification targets. New Bazel features and fixes arrive with the base they shipped in.

### How Preview 9 runs Starlark

**TruffleStar is the only Starlark evaluator in Preview 9.** It [executes every resolved Starlark body](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/bazel#which-evaluator-runs), including BUILD files, loaded functions and repository callbacks. Run `bazel --host_jvm_args=-Dtrufflestar.trace=true query //app:all` with a package in your workspace to see which functions run. Skyframe can reuse cached results.

The native build removes Bazel’s stock interpreter before compiling the server. The release checks look for stock entry points before stripping symbols. The old `trufflestar.workspace` and `trufflestar.bzl` options no longer select an evaluator. To compare with stock, run an upstream Bazel binary with a separate output base.

## Samples

Each published number comes from one of these workloads. All of them run from a [TruffleStar checkout](https://github.com/elide-dev/trufflestar).

| Sample | What it is | What it shows | Used for training |
| --- | --- | --- | --- |
| [C++ greeting](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/bench_sample.py) | A generated `rules_cc` workspace with a library and a two-source program | Server startup, a first build, an unchanged build and memory | Yes |
| [TruffleCEL probe](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/bench_project.py) | A [small rule](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/heldout/ts_probe.bzl) staged in a pinned [TruffleCEL](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7) checkout, built 30 times unchanged, after a BUILD edit and after a `.bzl` edit | Starlark invalidation and re-evaluation on a warm server | No |
| [Ten upstream targets](https://github.com/elide-dev/trufflestar/blob/main/tools/upstream/projects.json) | Brotli, Snappy, RE2, Abseil, Flogger twice, Dagger, TruffleCEL, Guice and Closure Compiler at pinned commits | First build, source edit and unchanged build on real libraries, with output parity | No |
| [Catalog](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/examples/catalog) | A BUILD file that globs Markdown, calls a loaded macro and declares four filegroups | A first query, the debugger walkthrough and MCP examples | No |
| [Launch probe](https://github.com/elide-dev/trufflestar/tree/main/tools/banda/cosmo#launch-results) | `--version`, a first query and a repeat query on hosted runners | Client start and server start without a compiler in the way | No |

Run the first two against your own binary. The harness resolves stock Bazel through Bazelisk.

```sh
tools/bench-build --release --native /path/to/banda --runs 9 --require-metrics --retention --json dist/release.json
tools/report-bench dist/release.json
curl -fLsS https://codeload.github.com/elide-dev/trufflecel/tar.gz/b2d861b04420fa6640a98fe9a3390358fb4d76a7 \
  -o dist/heldout.tar.gz
tools/bench-build --held-out dist/heldout.tar.gz --native /path/to/banda --runs 30 --require-metrics --json dist/edits.json
```

## Developer tools

### VS Code

Download [TruffleStar 0.1.1 for VS Code](https://github.com/elide-dev/trufflestar/releases/download/v9.4.0-trufflestar.9/trufflestar-0.1.1.vsix) and choose **Extensions: Install from VSIX** or run `code --install-extension trufflestar-0.1.1.vsix`. Use VS Code 1.102 or newer and Java 25+ on the machine running the extension. Open a trusted workspace and choose **TruffleStar: Check Workspace** to check Java, Banda and the Bazel version pin. Bazelisk and mise installations named `bazel` work. Use **TruffleStar: Select Banda Executable** to pin a path.

- **Debug Build with Banda** runs a real build. Set a breakpoint in a BUILD file or a loaded macro, select the consuming target and inspect locals and stack frames.
- **Debug Current File** runs a macro with TruffleStar’s standalone evaluator. Set `"typeSyntax": true` in a standalone launch configuration for annotated modules. Editing and standalone debugging work without Banda.
- Use **Build** or **Test** above a literal target declaration. The Testing view lists tests, and the Problems panel shows source diagnostics when the extension has a dedicated Bazel event stream.

See the [extension guide](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/editors/vscode) for navigation, saved debug configurations and integration with the official Bazel extension.

### `bazel mcp`

Run **TruffleStar: Toggle Banda MCP for This Folder** in VS Code or configure a trusted MCP client to launch `bazel mcp` over stdio from your workspace root. For clients that support `mcpServers`, replace the path with your executable or shim.

```json
{
  "mcpServers": {
    "banda": { "command": "/absolute/path/to/bazel", "args": ["mcp"] }
  }
}
```

Ask the client to call `bazel_query` with `{"args":["//..."]}`. The [15 tools](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/native/mcp) reuse the CLI daemon when startup options match. **Use only trusted clients and workspaces.** Bazel commands can execute code, use the network and write files with your account’s permissions.

| Task | Tools |
| --- | --- |
| Inspect the environment | `bazel_info`, `bazel_version`, `bazel_help`, `bazel_license` |
| Explore targets and actions | `bazel_query`, `bazel_cquery`, `bazel_aquery`, `bazel_print_action` |
| Build and test | `bazel_build`, `bazel_test`, `bazel_coverage` |
| Manage dependencies | `bazel_mod`, `bazel_fetch`, `bazel_vendor` |
| Check command flags | `bazel_canonicalize-flags` |

### Tern

With Node.js 22+ installed, choose **TruffleStar: Set Up Bazel in Tern** or [install the Tern plugin manually](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/integration/native/tern#set-up-once). Open a new zsh tab in Tern. Your usual `bazel build` opens a live dashboard and `bazel query` shows a table. Tests, coverage and the build phase of `run` work too. Pipes and redirects keep plain output. Set `TERN_TSP=0` to opt out.

## Build from source

The [Preview 9 source](https://github.com/elide-dev/trufflestar/tree/b73ac5a57f804d6d5c27f7c338405d9e37628733) pins the Bazel base, Java dependencies and GraalVM builder. Install Bazelisk as `bazel`, Python 3.11+, `curl`, `patch`, `tar` and a local C/C++ toolchain. On glibc Linux, also install `libc++-dev` and `libc++abi-dev` for the system toolchain. Run these commands on macOS or Linux.

```sh
git clone --branch v9.4.0-trufflestar.9 --depth 1 https://github.com/elide-dev/trufflestar.git
cd trufflestar
mkdir -p dist
curl -fLsS https://codeload.github.com/bazelbuild/bazel/tar.gz/ae695b6c4615882b8eb53c87ee9f324028f11776 -o dist/bazel.tar.gz
echo '0bd83cdc816029fc2fb999be1c1ffff4bc1efc819ea27e28839412231fb237b6  dist/bazel.tar.gz' | shasum -a 256 -c -
integration/native/build-bazel --bazel-archive dist/bazel.tar.gz --output dist/banda
dist/banda --version
```

This builds a local Community Edition image. Allow space for the SDK and temporary build tree, plus up to 18 GiB of builder heap. The script patches a temporary copy of the Bazel source, compiles the server with Native Image, builds the client and then checks the result against stock Bazel before it writes the executable. See the [optimized build](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#optimized-build) for EE, profile-guided optimization and ThinLTO.

### Other platforms

The [host matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md) tracks work on Windows and Intel Macs. The experimental [offline bundle](#offline-bundle) carries the Apple silicon and glibc Linux executables in one file. The [install script](#rhun) downloads just the one your host needs.

## Status

Banda is an experimental preview. It ships for Apple silicon, Linux x86-64 and Linux ARM64. The Native Image metadata was collected from a fixed set of commands, so unusual rules, plugins, repository fetches and remote services can still need more. Use trusted workspaces. Please [open an issue](https://github.com/elide-dev/banda/issues) with the command and the output of `bazel --version` when something differs from stock Bazel. See the [current limits](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/integration/native/README.md#current-limits).

## License

Choose [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT) for original work in this repository. See [third-party notices](THIRD_PARTY.md) for upstream components and [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.

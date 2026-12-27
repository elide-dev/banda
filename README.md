# ![Banda · Native Bazel with TruffleStar](docs/banda.svg)

[**Install**](#install-preview-7) · [Benchmarks](#benchmarks) · [VS Code](#vs-code) · [MCP](#bazel-mcp) · [Tern](#tern) · [Toolchain](#toolchain) · [Build from source](#build-from-source) · [Releases](https://github.com/elide-dev/banda/releases)

**Banda is an open-source native distribution of Bazel.** Keep your BUILD files, rules and `bazel` commands. [TruffleStar](https://github.com/elide-dev/trufflestar) runs your Starlark, so you can debug a macro in a live build. Query the same workspace from an MCP client or watch test results in Tern.

[Source](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native) · [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT) for original work · [Third-party notices](THIRD_PARTY.md) · [Contribute](CONTRIBUTING.md)

**198 MiB of post-GC server memory** versus 526 MiB for stock Bazel 9.4.0. Across [ten Linux targets](#server-memory), Preview 7 with [one startup option](#reducing-server-memory) retained less memory on every target. Peak RSS during builds was higher, at 748 versus 544 MiB.

On an Apple M4 Max, rebuilding after a BUILD edit took **22 ms** with Banda and **66 ms** with stock Bazel. On Linux x86-64 the same edit took **11 ms** and **48 ms**. These are [medians over 30 edits to one TruffleCEL target](benchmarks/preview-7/ci), using the default settings.

## Install Preview 7

This experimental release tracks **Bazel 9.4.0**. Use [Bazelisk](#bazelisk) for a project pin, [mise](#mise) for a managed toolchain, [Rhun](#rhun) for automatic platform selection or the [GitHub Action](#github-actions) for CI. [Direct downloads](#direct-downloads) are available for all four builds. The server runs without a JVM installation. Your build actions can still need a JDK, compiler or SDK.

### Bazelisk

Try it once without changing any project files. Use `bazel` in the last line if that’s the name of your [Bazelisk](https://github.com/bazelbuild/bazelisk) executable.

```sh
USE_BAZEL_VERSION=9.4.0 \
BAZELISK_HOME="$HOME/.cache/bazelisk-banda/trufflestar.7" \
BAZELISK_FORMAT_URL='https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.7/bazel-%v-trufflestar-native-%o-%m' \
bazelisk --version
# bazel 9.4.0-trufflestar.7
```

To use Banda for the project, keep `.bazelversion` at `9.4.0` and add these two keys to `.bazeliskrc` at the workspace root. Replace older values and remove any conflicting `BAZELISK_BASE_URL`. Each preview gets a separate cache so Bazelisk can distinguish binaries for the same Bazel version.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.7
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.7/bazel-%v-trufflestar-native-%o-%m
```

Run `bazelisk --version` from the workspace, or `bazel --version` if Bazelisk is installed as `bazel`. The template selects glibc on Linux. For static Linux x86-64, append `-musl` to both values.

### mise

Add this entry to `mise.toml`. If you already use the GitHub entry, update its version. Remove any previous `http:banda` entry to avoid installing two copies.

```toml
[tools."github:elide-dev/banda"]
version = "v9.4.0-trufflestar.7"
asset_pattern = 'bazel-9.4.0-trufflestar-native-{{ os(macos="darwin") }}-{{ arch(x64="x86_64") }}'
bin = "bazel"
```

The pattern selects glibc on Linux. For static Linux x86-64, set `asset_pattern` to `"bazel-9.4.0-trufflestar-native-linux-x86_64-musl"`.

```sh
mise install
mise exec -- bazel --version
```

### Rhun

**One installer for macOS and Linux.** The [signed Rhun installer](https://github.com/elide-dev/banda/releases/tag/installer-v9.4.0-trufflestar.7) is a 5.7 MiB Cosmopolitan executable. It selects a native release for your CPU, OS and Linux libc, downloads one archive and checks its SHA-256. Your next `bazel` command runs the native binary directly.

Use macOS 12 or later on Apple silicon, or Linux on ARM64 or x86-64. Check the [CPU requirements](#direct-downloads) first. This installs for your account, links `~/.local/bin/bazel` and can add that directory to your shell profile. Rhun refuses to overwrite another launcher.

```sh
(
  set -eu
  work=$(mktemp -d)
  trap 'rm -f "$work/banda-install.exe"; rmdir "$work"' EXIT
  cd "$work"
  curl -fLsS --retry 3 -o banda-install.exe \
    https://github.com/elide-dev/banda/releases/download/installer-v9.4.0-trufflestar.7/banda-install.exe
  sha=745884e13be730ab5230677d2b7ff4ed91581bdb9f4f19668145551049ee8130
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

Open a new shell if Rhun updated your profile. To keep Bazelisk or mise in charge of `bazel`, use `sh ./banda-install.exe --no-path --prefix "$HOME/banda"` and check `"$HOME/banda/bin/bazel" --version` instead. Use `--plan` to preview the selection. On Linux x86-64, `--libc=musl` requests the static build.

### GitHub Actions

Save this as `.github/workflows/build.yml`. The [setup action](action.yml) runs Rhun, checks the installer and the native executable against the pinned manifests, and adds `bazel` to the job’s PATH. It leaves shell profiles alone.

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
      - uses: elide-dev/banda@e40e11c2f33a790f0240878e1b112b3623e064b3 # installer-v9.4.0-trufflestar.7
        id: banda
      - run: bazel --version
      - run: bazel build //...
```

The action works [before or after checkout](.github/workflows/action.yml). The pinned revision installs Preview 7. Set `with: {libc: musl}` for static Linux x86-64. The step exposes `path`, `version` and `sha256`. Use `steps.banda.outputs.path` if another tool also changes PATH.

Use a Linux x86-64, Linux ARM64 or Apple silicon runner on macOS 12 or later. On self-hosted runners, check the [CPU requirements](#direct-downloads) and provide Bash, Python 3, system curl and a `RUNNER_TEMP` directory that allows execution. If curl needs a proxy, set `HTTPS_PROXY`.

### Direct downloads

| Platform | Download |
| --- | --- |
| macOS on Apple silicon, tested on macOS 26 | [ARM64](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-darwin-arm64) |
| Linux on ARM64 | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-linux-arm64) |
| Linux on x86-64, Haswell target | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-linux-x86_64) · [static musl](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-linux-x86_64-musl) |

The glibc builds require glibc 2.17 or later. Their C++ helpers also need libstdc++ with GLIBCXX_3.4.21 and CXXABI_1.3.9, and libgcc. Use a Haswell-class CPU or newer on x86-64 and Armv8.2-A with crypto, CRC and dot product on Linux ARM64. Check the [full CPU requirements](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/platforms/README.md#cpu-targets) for older hosts.

<details>
<summary><strong>Download, verify and install alongside an existing Bazel</strong></summary>

This installs the matching binary under the name `banda` in a versioned directory. On Linux x86-64 the default is glibc. Set `BANDA_LIBC=musl` in your shell first for the static build.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.7
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) platform=darwin-arm64 ;;
    Linux-aarch64|Linux-arm64) platform=linux-arm64 ;;
    Linux-x86_64)
      platform=linux-x86_64
      if [ "${BANDA_LIBC:-glibc}" = musl ]; then platform=linux-x86_64-musl; fi ;;
    *) echo "No Preview 7 download for this host" >&2; exit 1 ;;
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
  echo '369e38152468b7e65d4591ce5315d0f7fe15b8077a418d8250b0cd33122af211  SHA256SUMS' | check
  curl -fsSL "$url/$asset" -o "$asset"
  awk -v file="$asset" '$2 == file' SHA256SUMS | check
  mkdir -p "$dest"
  install -m 755 "$asset" "$dest/banda"
  "$dest/banda" --version
  echo "Add $dest to PATH to use banda"
)
```

The [checked-in checksums](releases/v9.4.0-trufflestar.7/SHA256SUMS) cover the entire download. You can also [verify the Git tag](releases/README.md#verify-the-signed-tag). On macOS, the client and server are ad hoc signed individually. The combined executable includes an appended archive and fails strict `codesign` verification. This preview is unnotarized.

</details>

**Other Bazel versions.** For [Bazel 9.3.3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5), use Preview 5. In the Bazelisk or mise examples replace `9.4.0` with `9.3.3` and `trufflestar.7` with `trufflestar.5`. The [Bazel 7, 8 and 10 RC builds](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) are experimental qualification targets.

## Check your installation

Banda supports the name **`bazel`** everywhere, including symlinks, shims, VS Code, MCP and Tern. Substitute `banda` for a side-by-side installation, or `mise exec -- bazel` for mise. From a trusted workspace, try a small package first.

```sh
bazel --version                 # bazel 9.4.0-trufflestar.7
bazel query //...               # find a target
bazel build //examples:hello    # substitute a target from the query
bazel build //examples:hello    # reuse the running server
```

If you see stock Bazel, check `command -v bazel`, the workspace pin and the Bazelisk cache directory. To switch back, remove the two Banda keys from `.bazeliskrc` or remove the Banda tool from mise and select stock Bazel. To compare evaluators in the same binary, run `bazel --host_jvm_args=-Dtrufflestar.workspace=false query //...`. Changing startup options restarts the server.

## Benchmarks

All memory comparisons measure **only the Bazel server process**. They exclude the client, compiler workers and build actions. Times cover the complete command, including the client.

### Server memory

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-7/retained-dark.svg">
  <img width="100%" src="benchmarks/preview-7/retained-light.svg" alt="On Linux with a first-tier threshold of 5,000, Banda used 197.6 vs 526.2 MiB after GC and peaked at 747.7 vs 543.9 MiB across ten target medians.">
</picture>

**Post-GC RSS** measures what stays resident after a confirmed garbage collection and 12 seconds without commands. **Peak RSS** is the highest sampled reading during the first build, a source edit and an unchanged build. Each bar takes the median of three rounds per target, then the median across ten targets.

The [Linux run](benchmarks/preview-7/ci/linux-amd64-retained.md) used the [5,000 threshold](#reducing-server-memory) and the same compilers for both servers. Banda finished faster on all 30 median timing comparisons. It used less post-GC memory on ten of ten targets and less peak memory on three. The [protocol and raw results](benchmarks/preview-7/ci#server-memory-after-collection) include the immediate reading and the change after GC. The following charts use Preview 7 defaults and report peak RSS.

### After a Starlark edit

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-7/edits-dark.svg">
  <img width="100%" src="benchmarks/preview-7/edits-light.svg" alt="Banda vs Bazel 9.4.0 after a BUILD edit. Linux took 11.19 vs 47.73 ms. macOS took 22.01 vs 65.76 ms. Peak server RSS fell 16% on Linux and 48% on macOS.">
</picture>

The harness changes a BUILD file and a loaded module on a [TruffleCEL target](benchmarks/preview-7/ci) held out of profile-guided training. It checks the resulting output and confirms the daemon stayed alive. The Mac is an Apple M4 Max on the `macos-arm64-cipool` CI pool. The Linux machine is a dedicated Threadripper PRO 9965WX benchmark runner.

### Java and Kotlin projects

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-7/projects-dark.svg">
  <img width="100%" src="benchmarks/preview-7/projects-light.svg" alt="Six targets with stock compilers. Unchanged builds were 2.03–2.67× as fast on macOS and 2.19–5.29× on Linux. Peak Bazel server RSS increased by 97–126% on Linux.">
</picture>

The largest gains came from unchanged builds. On the Mac, a **Guice** build went from 9.42 s to 7.57 s on first use and from 106 ms to 45 ms on repeat. Across the six unchanged builds, the change in peak Bazel server RSS ranged from −3% to +26%.

On Linux, a **Closure Compiler** source edit went from 5.67 s to 5.53 s, while its unchanged rebuild went from 164 ms to 75 ms. Banda’s server used 97–126% more memory on unchanged builds across the six Linux targets. With just three rounds, individual stalls matter. One unchanged Flogger build was slower than stock.

The [Mac](benchmarks/preview-7/ci/macos-arm64-upstream.md) and [Linux](benchmarks/preview-7/ci/linux-amd64-upstream.md) reports include a third configuration with [Elide 1.7.0-rc.3](https://github.com/elide-dev/elide/releases/tag/v1.7.0-rc.3) and [rules_elide](https://github.com/elide-dev/rules_elide/tree/b597d600ccdcdf442e12ff70f67da2102cfd4cb9). That configuration sped up the Dagger Kotlin edit by 2.20× on the Mac and 2.90× on Linux compared with stock. It also used more memory and slowed several first builds.

### C and C++ projects

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-7/native-dark.svg">
  <img width="100%" src="benchmarks/preview-7/native-light.svg" alt="Brotli, Snappy, RE2 and Abseil. Unchanged builds ran 2.23–2.33× as fast on macOS and 3.16–4.50× on Linux. All four used more server memory.">
</picture>

The [Mac](benchmarks/preview-7/ci/macos-arm64-native.md) and [Linux](benchmarks/preview-7/ci/linux-amd64-native.md) builds produced matching object bytes with the same host compilers. Preview 7 won on median time across the four targets and three build phases on both hosts. Peak server RSS on unchanged builds rose **13–46% on macOS** and **33–76% on Linux**.

### Reducing server memory

To try a later first Truffle compilation on Preview 7, put this startup option before the Bazel command. Use the same option on the next build to keep the server running.

```sh
bazel --host_jvm_args=-Dpolyglot.engine.FirstTierCompilationThreshold=5000 build //...
```

On the M4 Max, this configuration beat stock Bazel on both time and peak server RSS across all 30 project and phase comparisons. Unchanged builds ran **2.19–2.92× as fast** and used **24–47% less server memory**. On Linux, all 30 comparisons were faster and seven used less peak memory. The [experiment](benchmarks/preview-7/ci#delaying-the-first-truffle-compilation) used the same binaries and compilers as the default comparison. The flag changes when Truffle starts compiling frequently called code.

### Starting a server and building twice

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-7/builds-dark.svg">
  <img width="100%" src="benchmarks/preview-7/builds-light.svg" alt="A small C++ executable. First build medians fell from 1,938 to 568 ms on Linux and 4,221 to 2,922 ms on macOS. First-build server RSS grew 50% on Linux and fell 29% on macOS.">
</picture>

The C++ example also trained the release profile. Each first build starts with a fresh output base and downloaded dependencies. The unchanged build reuses its server and outputs. The Linux median was 14.20 ms, with one 1,018 ms outlier.

[All measurements and reproduction steps](benchmarks/preview-7/ci) · [Static musl](benchmarks/preview-7/linux-x86_64.md) · [Local instruction counts](benchmarks/preview-7) · [CodSpeed profiling](https://github.com/elide-dev/trufflestar/tree/main/tools/codspeed) · [Preview 6](benchmarks/preview-6) · [Preview 3](benchmarks/preview-3)

## Developer tools

### VS Code

Download [TruffleStar 0.1.0 for VS Code](https://github.com/elide-dev/trufflestar/releases/download/v9.4.0-trufflestar.7/trufflestar-0.1.0.vsix) and choose **Extensions: Install from VSIX** or run `code --install-extension trufflestar-0.1.0.vsix`. Use VS Code 1.102 or newer and Java 25+ on the machine running the extension. Open a trusted workspace and choose **TruffleStar: Check Workspace** to check Java, Banda and the Bazel version pin. Bazelisk and mise installations named `bazel` work. Use **TruffleStar: Select Banda Executable** to pin a path.

- **Debug Build with Banda** runs a real build. Set a breakpoint in a BUILD file or a loaded macro, select the consuming target and inspect locals and stack frames.
- **Debug Current File** runs a macro with TruffleStar’s standalone evaluator. Set `"typeSyntax": true` in a standalone launch configuration for annotated modules. Editing and standalone debugging work without Banda.
- Use **Build** or **Test** above a literal target declaration. The Testing view lists tests, and the Problems panel shows source diagnostics when the extension has a dedicated Bazel event stream.

See the [extension guide](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/editors/vscode) for navigation, saved debug configurations and integration with the official Bazel extension.

### `bazel mcp`

Run **TruffleStar: Toggle Banda MCP for This Folder** in VS Code or configure a trusted MCP client to launch `bazel mcp` over stdio from your workspace root. For clients that support `mcpServers`, replace the path with your executable or shim.

```json
{
  "mcpServers": {
    "banda": { "command": "/absolute/path/to/bazel", "args": ["mcp"] }
  }
}
```

Ask the client to call `bazel_query` with `{"args":["//..."]}`. The [15 tools](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native/mcp) reuse the CLI daemon when startup options match. **Use only trusted clients and workspaces.** Bazel commands can execute code, use the network and write files with your account’s permissions.

| Task | Tools |
| --- | --- |
| Inspect the environment | `bazel_info`, `bazel_version`, `bazel_help`, `bazel_license` |
| Explore targets and actions | `bazel_query`, `bazel_cquery`, `bazel_aquery`, `bazel_print_action` |
| Build and test | `bazel_build`, `bazel_test`, `bazel_coverage` |
| Manage dependencies | `bazel_mod`, `bazel_fetch`, `bazel_vendor` |
| Check command flags | `bazel_canonicalize-flags` |

### Tern

With Node.js 22+ installed, choose **TruffleStar: Set Up Bazel in Tern** or [install the Tern plugin manually](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native/tern#set-up-once). Open a new zsh tab in Tern. Your usual `bazel build` opens a live dashboard and `bazel query` shows a table. Tests, coverage and the build phase of `run` work too. Pipes and redirects keep plain output. Set `TERN_TSP=0` to opt out.

## How Preview 7 works

By default, [TruffleStar evaluates every resolved Starlark body](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/bazel#which-evaluator-runs), including BUILD files, loaded functions and repository callbacks. Bazel parses and resolves the files, loads modules and supplies the builtins and native rules. Run `bazel --host_jvm_args=-Dtrufflestar.trace=true query //app:all` with a package in your workspace to see which functions run. Skyframe can reuse cached results.

### Incremental builds

Banda reuses correct workspace symlinks in the execution root. The [filesystem checker](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/README.md#incremental-builds) defaults to one worker per host CPU up to eight. Use `--experimental_fsvc_threads=200` after `build` to compare the upstream limit. On Linux you can opt into `--watchfs` on a local workspace. On macOS Banda scans even with that flag because FSEvents could miss rapid edits.

### Toolchain

| Component | Role in Preview 7 |
| --- | --- |
| [TruffleStar](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/bazel#which-evaluator-runs) | Executes resolved Starlark statements and expressions directly. Truffle compiles hot functions to machine code. |
| [Elide’s GraalVM fork 25.7.0-elide.17](https://github.com/elide-dev/graal/releases/tag/gvm-elide-25.7.0-elide.17) | Builds the profile-guided Native Image server with Shenandoah, virtual threads and the Truffle JIT. |
| [Elide LLVM 2026.12.5](https://github.com/elide-dev/toolchain/releases/tag/v2026.12.5) | Supplies Clang, LLD and target libraries. The C++ client uses ThinLTO. The server links [Unix JNI and Zstandard](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/README.md#static-jni) statically. |
| [TruffleData 0.30.0](https://github.com/elide-dev/truffledata/tree/v0.30.0) | Compiles the Bazel command schema into a [build-time plan](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/protobuf/GenerateRunResponsePlan.java) for streaming stdout and stderr on all four distributions. |
| [Myna 0.30.0](https://github.com/elide-dev/myna/tree/v0.30.0) | Binds TruffleData’s native JSON decoder through Truffle cells on Apple silicon and glibc Linux. Static musl uses Bazel’s decoder. |
| [Bemo 0.7.0](https://github.com/elide-dev/bemo/tree/v0.7.0) | Handles local daemon sockets on Apple silicon and glibc Linux x86-64. Bazel still manages remote cache and execution connections. |

Bazel installs its server and embedded tools once per installation. Static JNI avoids extracting those libraries to an executable temporary directory on each startup.

[Constrained BUILD evaluation](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/bazel/sandbox.md) is opt-in for one selected package. Bazel still controls action isolation. [Release diagnostics](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/README.md#netty-release-settings) explain how to enable Netty leak detection on a separate daemon.

## Build from source

The [Preview 7 source](https://github.com/elide-dev/trufflestar/tree/8612e324fa4a6e86cd093b54d49914e4ee5e13c0) pins the Bazel base, Java dependencies and GraalVM builder. Install Bazelisk as `bazel`, Python 3.11+, `curl`, `patch`, `tar` and a local C/C++ toolchain. On glibc Linux, also install `libc++-dev` and `libc++abi-dev` for the system toolchain. Run these commands on macOS or Linux.

```sh
git clone --branch v9.4.0-trufflestar.7 --depth 1 https://github.com/elide-dev/trufflestar.git
cd trufflestar
mkdir -p dist
curl -fLsS https://codeload.github.com/bazelbuild/bazel/tar.gz/ae695b6c4615882b8eb53c87ee9f324028f11776 -o dist/bazel.tar.gz
echo '0bd83cdc816029fc2fb999be1c1ffff4bc1efc819ea27e28839412231fb237b6  dist/bazel.tar.gz' | shasum -a 256 -c -
integration/native/build-bazel --bazel-archive dist/bazel.tar.gz --output dist/banda
dist/banda --version
```

This builds a local Community Edition image. Allow space for the SDK and temporary build tree, plus up to 18 GiB of builder heap. See the [optimized build](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/README.md#optimized-build) for EE, profile-guided optimization and ThinLTO.

### Other platforms

The [host matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md) tracks work on Windows and Intel Macs. The experimental [Cosmo launcher](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/tools/banda/cosmo) bundles Preview 6 executables for Apple silicon and Linux glibc. Follow the linked instructions to build the launcher locally.

## License

Choose [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT) for original work in this repository. See [third-party notices](THIRD_PARTY.md) for upstream components and [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.

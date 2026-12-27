# Banda

Banda is a native build of Bazel with TruffleStar, Elide’s Starlark runtime. The Bazel server runs without an installed JVM. Your build can still require a JDK or other toolchains.

Banda is experimental. This repository hosts installation instructions, release assets and measurements. [TruffleStar](https://github.com/elide-dev/trufflestar) contains the evaluator, Bazel patches, Native Image build and test suite.

[Install](#install-preview-6) · [Build from source](#build-from-source) · [Benchmarks](#benchmarks) · [Report an issue](https://github.com/elide-dev/banda/issues/new)

## Install Preview 6

Preview 6 fixes a [macOS server crash on memory pressure warnings](https://github.com/elide-dev/banda/issues/3). It runs on Apple silicon with macOS 26 or later, Linux ARM64 and Linux x86-64 (Haswell target, glibc or static musl).

GitHub downloads require no Cloud account.

[Download Preview 6](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.6) · [SHA-256 checksums](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.6/SHA256SUMS)

For projects pinned to **Bazel 9.3.3**, use [Preview 5 for 9.3.3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5). Use `9.3.3` in place of `9.4.0` and `trufflestar.5` in place of `trufflestar.6` throughout the instructions below.

Choose one installer for **Bazel 9.4.0**. Both should report `bazel 9.4.0-trufflestar.6`.

### Bazelisk

Keep `.bazelversion` at the workspace root pinned to the upstream Bazel version.

```text
9.4.0
```

Set these two keys in `.bazeliskrc` at the workspace root, replacing older preview values. Remove any conflicting `BAZELISK_BASE_URL`. The separate cache prevents reuse of stock Bazel or an older preview.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.6
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.6/bazel-%v-trufflestar-native-%o-%m
```

Run `bazelisk --version` from the workspace, or `bazel --version` if Bazelisk is installed as `bazel`. The template selects glibc on Linux. For static Linux x86-64, append `-musl` to both values.

### mise

Add this entry to `mise.toml`. If you already use the GitHub entry, update its version. Remove any previous `http:banda` entry to avoid installing two copies.

```toml
[tools."github:elide-dev/banda"]
version = "v9.4.0-trufflestar.6"
asset_pattern = 'bazel-9.4.0-trufflestar-native-{{ os(macos="darwin") }}-{{ arch(x64="x86_64") }}'
bin = "bazel"
```

The pattern selects glibc on Linux. For static Linux x86-64, set `asset_pattern` to `"bazel-9.4.0-trufflestar-native-linux-x86_64-musl"`.

```sh
mise install
mise exec -- bazel --version
```

### Other download options

For direct downloads, follow the [verification example](releases/README.md#check-an-individual-download) with the checked-in hashes. On macOS the client and server are individually ad hoc signed. Strict `codesign` verification fails on the combined file with its appended archive. Verify the full download using SHA-256. This preview is unnotarized.

## Check your installation

The usual command name for Banda is **`bazel`**. Direct installations, symlinks and version managers are supported. If you installed the binary as `banda`, substitute that name in the examples. From your Bazel workspace, run the following with the installed binary. Use `mise exec -- bazel` if you installed it through mise.

```sh
bazel --version
bazel query //...
bazel --host_jvm_args=-Dtrufflestar.workspace=false query //...
```

The second query uses Bazel's built-in Starlark evaluator in the same native distribution. Changing startup options restarts the server. To return to stock Bazel, remove the two Banda settings from `.bazeliskrc` or remove the Banda entry from mise and select upstream Bazel 9.4.0.

## Build from source

The [Preview 6 source](https://github.com/elide-dev/trufflestar/tree/ede00814969d0bc7bb6f6c88475a15d42b11077a) pins the Bazel base, Java dependencies and GraalVM builder. With Bazelisk, Python 3.11+, curl and a local C/C++ toolchain installed, run the following on macOS or Linux.

```sh
git clone --branch v9.4.0-trufflestar.6 --depth 1 https://github.com/elide-dev/trufflestar.git
cd trufflestar
mkdir -p dist
curl -fLsS https://codeload.github.com/bazelbuild/bazel/tar.gz/ae695b6c4615882b8eb53c87ee9f324028f11776 -o dist/bazel.tar.gz
echo '0bd83cdc816029fc2fb999be1c1ffff4bc1efc819ea27e28839412231fb237b6  dist/bazel.tar.gz' | shasum -a 256 -c -
integration/native/build-bazel --bazel-archive dist/bazel.tar.gz --output dist/banda
dist/banda --version
```

This builds a local Community Edition image. Allow space for the SDK and temporary build tree, plus up to 18 GiB of builder heap. See the [optimized build](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.6/integration/native/README.md#optimized-build) for EE, profile-guided optimization and ThinLTO. The [development branch](https://github.com/elide-dev/trufflestar) targets the next preview.

## Development builds

The Bazel 9.4.0 Preview 7 candidate uses Bazel's normal client and persistent server. Its [filesystem checker](https://github.com/elide-dev/trufflestar/blob/main/integration/native/README.md#incremental-builds) defaults to one worker per host CPU up to eight. Use `--experimental_fsvc_threads=200` after `build` to compare the upstream limit in the same server. On Linux you can opt into file watching with `--watchfs` on a local workspace. On macOS Banda uses scans even with that flag because FSEvents could miss rapid edits. The [daemon experiments](https://github.com/elide-dev/trufflestar/blob/main/integration/native/results/instructions/daemon.md) cover the tradeoffs and how to reproduce them.

By default, [TruffleStar evaluates every resolved Starlark body](https://github.com/elide-dev/trufflestar/tree/main/integration/bazel#which-evaluator-runs), including BUILD files, loaded functions and repository callbacks. It executes statements and expressions without handing subexpressions to Bazel’s interpreter. Bazel still parses and resolves each file, loads modules and supplies the builtins and native rules. Use `bazel --host_jvm_args=-Dtrufflestar.trace=true query //app:all` to see the functions that actually run. Skyframe can reuse cached results.

For a trusted workspace, start [`bazel mcp`](https://github.com/elide-dev/trufflestar/tree/main/integration/native/mcp) from a Preview 7 development build. Configure the MCP host with the absolute path to the executable, `["mcp"]` as the arguments and the workspace root as its working directory. The 15 stdio tools include `bazel_query`, `bazel_cquery`, `bazel_aquery`, `bazel_build` and `bazel_test`. They share the existing daemon with the CLI. Tools can execute workspace code and write files with your account's permissions. Restrict access accordingly.

The [TruffleStar VS Code extension](https://github.com/elide-dev/trufflestar/tree/main/editors/vscode) offers **Debug Build with Banda** for breakpoints in real BUILD files and loaded macros. For a standalone macro, **Debug Current File** supports nested functions, sets, structs, depsets and `print` output in the Debug Console. Set `"typeSyntax": true` in the standalone launch configuration for annotated `.bzl` files. Use **Check Workspace** to verify Java, Banda and the Bazel version pin. The Testing view lists literal test targets and the Problems panel shows build diagnostics when a private event stream is available. The extension recognizes Banda installed as `bazel` by checking `--version` in the trusted workspace. Use **TruffleStar: Select Banda Executable** to pin a path or **TruffleStar: Use Banda with the Bazel Extension** to configure the official extension. In Tern with the Bazel plugin, `bazel build //...` and other supported commands open a [dashboard](https://github.com/elide-dev/trufflestar/tree/main/integration/native/tern) automatically. Use `TERN_TSP=0` for plain output.

Optimized Preview 7 builds with Elide LLVM on Apple silicon and Linux [link Unix JNI and Zstandard into the server](https://github.com/elide-dev/trufflestar/blob/main/integration/native/README.md#static-jni). Those libraries no longer need an executable temporary directory when the server starts or writes a compact execution log. Bazel still installs the server and embedded tools once per installation. Actions and optional profiling tools can have their own filesystem requirements.

In Preview 7 development builds, [constrained BUILD evaluation](https://github.com/elide-dev/trufflestar/blob/main/integration/bazel/sandbox.md) is opt-in for one selected package. Bazel still controls action isolation. [Release diagnostics](https://github.com/elide-dev/trufflestar/blob/main/integration/native/README.md#netty-release-settings) explain how to enable Netty leak detection on a separate daemon.

The [host matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md) tracks work on Windows and Intel Macs. The experimental [Cosmo launcher](https://github.com/elide-dev/trufflestar/tree/main/tools/banda/cosmo) packages the existing Apple silicon and Linux glibc executables in one offline file. Build it locally or use the individual Preview 6 downloads above. Windows and Intel Mac payloads are still missing.

To profile changes, follow the [CodSpeed guide](https://github.com/elide-dev/trufflestar/tree/main/tools/codspeed). It covers offline batch queries, a repeated C++ build on one daemon, [TruffleCEL edits and foreground server profiles](https://github.com/elide-dev/trufflestar/tree/main/tools/codspeed#trufflecel-edits-and-server-profiles) and [isolated JSON comparisons](https://github.com/elide-dev/trufflestar/tree/main/tools/codspeed#isolated-json-benchmark) with Bazel. The standalone evaluator suite measures a separate Starlark implementation.

## Benchmarks

On an Apple M5 Max, Preview 6 repeated a small C++ build in **32.24 ms** versus **69.55 ms** for stock Bazel 9.4.0. On a separate incremental target, a module edit took **45.30 ms** versus **56.11 ms**, with higher server memory use. [See the results, raw samples and method](benchmarks/preview-6/README.md).

**Preview 7 in development.** On a held-out TruffleCEL target on the same Mac, Banda completed all 180 paired commands faster than stock Bazel 9.4.0. Median time was **26.76 ms** versus **46.17 ms**. Median daemon RSS was **233 MiB** versus **446 MiB**. Combined client and daemon instructions fell **53%**. The commands alternated unchanged builds, BUILD edits and module edits. The target runs one small action.

The [instruction report](https://github.com/elide-dev/trufflestar/tree/main/integration/native/results/instructions) includes the raw samples, hashes and reproduction commands. It isolates the benefit of checking existing workspace links before recreating them. The [memory experiments](https://github.com/elide-dev/trufflestar/tree/main/integration/native/results/memory) cover earlier changes to Shenandoah allocation buffers and the local command channel.

### Historical Linux results for Preview 3

On a small C++ project, the first daemon build took **543 ms with Banda** and **1,933 ms with stock Bazel** on Linux x86-64 with glibc. Repeating the build without edits took **31.5 ms** and **86.5 ms**, respectively. Banda used **9% more peak server memory** on the first build.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-3/glibc-dark.svg">
  <img src="benchmarks/preview-3/glibc-light.svg" alt="Linux glibc. First builds were 3.56× faster in daemon mode and 3.65× faster in batch mode. Peak memory rose 9% and 17%, respectively.">
</picture>

The static musl build also finished sooner than stock Bazel. Its first daemon build took **557 ms** and peaked at **453 MiB**, compared with **1,924 ms** and **340 MiB** for stock Bazel in that run.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-3/musl-dark.svg">
  <img src="benchmarks/preview-3/musl-light.svg" alt="Linux static musl. First builds were 3.46× faster in daemon mode and 3.61× faster in batch mode. Peak memory rose 33% and 49%, respectively.">
</picture>

#### What the charts measure

Elide’s hwbench runner built a C++ library and executable on an AMD Ryzen Threadripper PRO 9965WX. Each chart compares a published Banda binary with stock Bazel 9.3.3 in the same run. Bars show medians across five trials. Whiskers show the full range, including a 474 ms unchanged build for stock Bazel in the glibc run.

Each trial used a fresh Bazel output base with dependencies already downloaded. The second build reused the outputs. In daemon mode it also reused the running server. In batch mode each command started a new process.

**Scope matters.** This small project also served as a training workload for profile-guided optimization. The benchmark selected TruffleStar’s JIT for the `//app` package only. Banda normally evaluates the whole workspace. These results describe startup and unchanged builds on this fixture. Larger projects and builds after source edits can behave differently.

[Method and binary hashes](benchmarks/preview-3/README.md) · [glibc samples](benchmarks/preview-3/glibc.csv) · [musl samples](benchmarks/preview-3/musl.csv)

## License

Choose [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT) for original work in this repository. See [third-party notices](THIRD_PARTY.md) for upstream components and [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.

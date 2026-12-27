# Banda

Banda is a native build of Bazel with TruffleStar, Elide’s Starlark runtime. The Bazel server runs without an installed JVM. Your build can still require a JDK or other toolchains.

Banda is experimental. This repository hosts installation instructions, release assets and measurements. [TruffleStar](https://github.com/elide-dev/trufflestar) contains the evaluator, Bazel patches, Native Image build and test suite.

[Install](#install-preview-7) · [VS Code](#vs-code) · [Build from source](#build-from-source) · [Benchmarks](benchmarks/preview-7/README.md) · [Report an issue](https://github.com/elide-dev/banda/issues/new)

## Install Preview 7

Preview 7 for **Bazel 9.4.0** adds Starlark debugging in VS Code, a local MCP server and a build dashboard in Tern. It also reduces work on unchanged builds and extends TruffleStar evaluation to `REPO.bazel` and inline `cquery` formatters.

[Download Preview 7](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.7) · [SHA-256 checksums](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/SHA256SUMS) · [Verify a download](releases/README.md#check-an-individual-download) · [Third-party notices](THIRD_PARTY.md)

| Platform | Download |
| --- | --- |
| macOS on Apple silicon, tested on macOS 26 | [ARM64](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-darwin-arm64) |
| Linux on ARM64 | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-linux-arm64) |
| Linux on x86-64, Haswell target | [glibc](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-linux-x86_64) · [static musl](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/bazel-9.4.0-trufflestar-native-linux-x86_64-musl) |

Check the [CPU targets](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/platforms/README.md#cpu-targets) before deploying to older hosts. The GitHub downloads require no Cloud account.

For projects pinned to **Bazel 9.3.3**, use [Preview 5 for 9.3.3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5). Use `9.3.3` in place of `9.4.0` and `trufflestar.5` in place of `trufflestar.7` in the installer examples below.

Choose Bazelisk or mise for **Bazel 9.4.0**. Both should report `bazel 9.4.0-trufflestar.7`.

### Bazelisk

Keep `.bazelversion` at the workspace root pinned to the upstream Bazel version.

```text
9.4.0
```

Set these two keys in `.bazeliskrc` at the workspace root, replacing older preview values. Remove any conflicting `BAZELISK_BASE_URL`. The separate cache prevents reuse of stock Bazel or an older preview.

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

### Direct downloads

For direct downloads, follow the [verification example](releases/README.md#check-an-individual-download) with the checked-in hashes. On macOS the client and server are individually ad hoc signed. Strict `codesign` verification fails on the combined file with its appended archive. Verify the full download using SHA-256. This preview is unnotarized.

## Check your installation

The usual command name for Banda is **`bazel`**. Direct installations, symlinks and version managers are supported. If you installed the binary as `banda`, substitute that name in the examples. From your Bazel workspace, run the following with the installed binary. Use `mise exec -- bazel` if you installed it through mise.

```sh
bazel --version
bazel query //...
bazel --host_jvm_args=-Dtrufflestar.workspace=false query //...
```

The second query uses Bazel's built-in Starlark evaluator in the same native distribution. Changing startup options restarts the server. To return to stock Bazel, remove the two Banda settings from `.bazeliskrc` or remove the Banda entry from mise and select upstream Bazel 9.4.0.

## Developer tools

### VS Code

Download [TruffleStar 0.1.0 for VS Code](https://github.com/elide-dev/trufflestar/releases/download/v9.4.0-trufflestar.7/trufflestar-0.1.0.vsix) and choose **Extensions: Install from VSIX**. Use VS Code 1.102 or newer and Java 25+ on the machine running the extension. Open a trusted workspace and choose **TruffleStar: Check Workspace** to check Java, Banda and the Bazel version pin. Bazelisk and mise installations named `bazel` work. Use **TruffleStar: Select Banda Executable** to pin a path.

- **Debug Build with Banda** runs a real build. Set a breakpoint in a BUILD file or a loaded macro, select the consuming target and inspect locals and stack frames.
- **Debug Current File** runs a macro with TruffleStar’s standalone evaluator. Set `"typeSyntax": true` in a standalone launch configuration for annotated modules. Editing and standalone debugging work without Banda.
- Use **Build** or **Test** above a literal target declaration. The Testing view lists tests, and the Problems panel shows source diagnostics when the private build event stream is available.

See the [extension guide](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/editors/vscode) for navigation, saved debug configurations and integration with the official Bazel extension.

### MCP and Tern

To connect an [MCP client](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native/mcp), set the host’s working directory to the workspace root, the command to the absolute path of `bazel` and the arguments to `["mcp"]`. This starts `bazel mcp` over stdio. The 15 tools include `bazel_query`, `bazel_cquery`, `bazel_aquery`, `bazel_build` and `bazel_test`. They share the CLI daemon when startup options match. **Use only trusted clients and workspaces.** Tools can execute programs, access the network and write files with your account’s permissions.

In Tern with the Bazel plugin, `bazel build //...` and other supported commands open a [dashboard](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native/tern) automatically. Use `TERN_TSP=0` for plain output.

## How Preview 7 works

By default, [TruffleStar evaluates every resolved Starlark body](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/bazel#which-evaluator-runs), including BUILD files, loaded functions and repository callbacks. Bazel parses and resolves the files, loads modules and supplies the builtins and native rules. Run `bazel --host_jvm_args=-Dtrufflestar.trace=true query //app:all` with a package in your workspace to see which functions run. Skyframe can reuse cached results.

### Incremental builds

Banda reuses correct workspace symlinks in the execution root. The [filesystem checker](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/README.md#incremental-builds) defaults to one worker per host CPU up to eight. Use `--experimental_fsvc_threads=200` after `build` to compare the upstream limit. On Linux you can opt into `--watchfs` on a local workspace. On macOS Banda scans even with that flag because FSEvents could miss rapid edits.

### Runtime

The release uses Elide GraalVM 25.7.0-elide.17 with profile-guided optimization, Shenandoah, virtual threads and Truffle’s JIT. Elide LLVM builds the C++ client with ThinLTO. [Bazel’s Unix JNI and Zstandard bindings](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/README.md#static-jni) link into the server, so those libraries no longer require an executable temporary directory. Bazel still installs its server and embedded tools once per installation.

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

The [host matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md) tracks work on Windows and Intel Macs. The experimental [Cosmo launcher](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/tools/banda/cosmo) bundles Preview 6 executables for Apple silicon and Linux glibc. It is a local experiment with no public download.

## Benchmarks

[Preview 7 on Apple silicon](benchmarks/preview-7/README.md) compares the release with stock Bazel 9.4.0 and Preview 6 on first builds, unchanged builds and edits. The C++ sample was also used for profile-guided optimization. The TruffleCEL target was held out of training.

On one Apple M5 Max, the median TruffleCEL BUILD edit took **20.30 ms** with Preview 7 and **49.67 ms** with stock Bazel. The median peak server RSS was **227 MiB** and **473 MiB**, respectively. Preview 7 also finished the first C++ build 4% sooner than Preview 6, though it retired 93% more instructions on that first build.

The [Linux x86-64 results](benchmarks/preview-7/linux-x86_64.md) include both glibc and static musl. The static package built the small C++ executable in **525 ms** versus **1,927 ms** for stock, with higher median peak server RSS of **593 MiB** versus **344 MiB**.

To profile changes, follow the [CodSpeed guide](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/tools/codspeed) for offline queries, repeated builds, edits and server profiles.

### Earlier measurements on Apple silicon

On an Apple M5 Max, [Preview 6](benchmarks/preview-6/README.md) repeated a small C++ build in **32.24 ms** versus **69.55 ms** for stock Bazel 9.4.0. On a separate incremental target, a module edit took **45.30 ms** versus **56.11 ms**, with higher server memory use.

An [earlier Preview 7 development build](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native/results/instructions) completed 180 paired commands on a small TruffleCEL target with a median of **26.76 ms** versus **46.17 ms** for stock. Median sampled peak server RSS was **233 MiB** versus **446 MiB**. This experiment used the earlier filesystem worker limit of 200. See the [daemon experiments](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/integration/native/results/instructions/daemon.md) and [memory experiments](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/integration/native/results/memory) for the changes tested separately.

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

# Banda

Banda is a native build of Bazel with TruffleStar, Elide’s Starlark runtime. The Bazel server runs without an installed JVM. Your build can still require a JDK or other toolchains.

**Banda is an experimental preview and remains closed-source.**

## Install Preview 5

Preview 5 fixes a [crash in `starlark_doc_extract`](https://github.com/elide-dev/banda/issues/2) when generating API documentation. It runs on Apple silicon, Linux ARM64 and Linux x86-64 (Haswell target, glibc or static musl).

Preview 5 binaries are public for this experimental preview. You can install directly from GitHub without a Cloud account or `~/.netrc` credentials.

[Download Preview 5](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.5) · [SHA-256 checksums](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.5/SHA256SUMS)

For projects pinned to **Bazel 9.3.3**, use [Preview 5 for 9.3.3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5). Keep `.bazelversion` at `9.3.3` for Bazelisk. For mise, replace `9.4.0` with `9.3.3` in both the version and asset pattern.

Choose one installer for **Bazel 9.4.0**. Both should report `bazel 9.4.0-trufflestar.5`.

### Bazelisk

Keep `.bazelversion` at the workspace root pinned to the upstream Bazel version.

```text
9.4.0
```

Set these two keys in `.bazeliskrc` at the workspace root, replacing any Preview 4 values. Remove any conflicting `BAZELISK_BASE_URL`. The separate cache prevents reuse of stock Bazel or an older preview.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.5
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.5/bazel-%v-trufflestar-native-%o-%m
```

Run `bazelisk --version` from the workspace, or `bazel --version` if Bazelisk is installed as `bazel`. The template selects glibc on Linux. For static Linux x86-64, append `-musl` to both values.

### mise

Add this entry to `mise.toml`. If you already use the GitHub entry, update its version. Remove any previous `http:banda` entry to avoid installing two copies.

```toml
[tools."github:elide-dev/banda"]
version = "v9.4.0-trufflestar.5"
asset_pattern = 'bazel-9.4.0-trufflestar-native-{{ os(macos="darwin") }}-{{ arch(x64="x86_64") }}'
bin = "bazel"
```

The pattern selects glibc on Linux. For static Linux x86-64, set `asset_pattern` to `"bazel-9.4.0-trufflestar-native-linux-x86_64-musl"`.

```sh
mise install
mise exec -- bazel --version
```

### Other download options

For direct downloads, verify the file against `SHA256SUMS` and run `chmod +x` on the downloaded binary. On macOS the client and server are individually ad hoc signed. Strict `codesign` verification fails on the combined file with its appended archive. Verify the full download using SHA-256. This preview is unnotarized.

Licensed organizations can continue using [Elide Cloud Software](https://console.elide.cloud/software). [Preview 4](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.4) remains available on GitHub.

## How fast is Preview 3?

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

### What the charts measure

Elide’s hwbench runner built a C++ library and executable on an AMD Ryzen Threadripper PRO 9965WX. Each chart compares a published Banda binary with stock Bazel 9.3.3 in the same run. Bars show medians across five trials. Whiskers show the full range, including a 474 ms unchanged build for stock Bazel in the glibc run.

Each trial used a fresh Bazel output base with dependencies already downloaded. The second build reused the outputs. In daemon mode it also reused the running server. In batch mode each command started a new process.

**Scope matters.** This small project also served as a training workload for profile-guided optimization. The benchmark selected TruffleStar’s JIT for the `//app` package only. Banda normally evaluates the whole workspace. These results describe startup and unchanged builds on this fixture. Larger projects and builds after source edits can behave differently.

[Method and binary hashes](benchmarks/preview-3/README.md) · [glibc samples](benchmarks/preview-3/glibc.csv) · [musl samples](benchmarks/preview-3/musl.csv)

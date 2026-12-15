# Banda

Banda is a native build of Bazel with TruffleStar, Elide’s Starlark runtime. The Bazel server runs without an installed JVM. Your build can still require a JDK or other toolchains.

**Banda is an experimental preview and remains closed-source.**

## Install Preview 4

Preview 4 fixes a [Linux crash during Python toolchain setup](https://github.com/elide-dev/banda/issues/1). It runs on Apple silicon, Linux ARM64 and Linux x86-64 (Haswell target, glibc or static musl).

Open [Software in Elide Cloud](https://console.elide.cloud/software) in a licensed organization. Select Banda `9.3.3-trufflestar.4` for downloads, checksums and setup instructions for `~/.netrc`, Bazelisk and mise.

If you already use Preview 3 with Bazelisk, keep `.bazelversion` at `9.3.3`. Replace the GitHub download URL and cache directory in `.bazeliskrc` with the values from Cloud. Keep credentials in `~/.netrc` and out of your workspace. Verify that `bazel --version` prints `bazel 9.3.3-trufflestar.4`.

[Preview 4 release notes](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.4)

## Install public Preview 3 with Bazelisk

[Download Preview 3](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.3) · [SHA-256 checksums](https://github.com/elide-dev/banda/releases/download/v9.3.3-trufflestar.3/SHA256SUMS)

With [Bazelisk](https://github.com/bazelbuild/bazelisk#installation) installed as `bazel`, use these two files at the root of your Bazel workspace. This setup was tested with Bazelisk 1.29.0.

**`.bazelversion`** pins the upstream Bazel version. Keep this file as-is if it already contains the following line.

```text
9.3.3
```

**`.bazeliskrc`** selects Banda Preview 3. Set these two keys in the file. Remove any conflicting `BAZELISK_BASE_URL` setting.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.3
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.3/bazel-%v-trufflestar-native-%o-%m
```

Run `bazel --version` in the workspace. Expect `bazel 9.3.3-trufflestar.3`. If your executable is named `bazelisk`, run `bazelisk --version`.

[Bazelisk’s URL template](https://github.com/bazelbuild/bazelisk/blob/v1.29.0/README.md#where-does-bazelisk-get-bazel-from) fills in the version, OS and architecture. The separate cache keeps stock Bazel 9.3.3 and Banda from sharing a download. Environment variables can override these files.

The template selects glibc on Linux. For **static Linux x86-64** only, append `-musl` to both the URL and the cache directory. To return to stock Bazel, remove the two Banda settings and keep `.bazelversion`.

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

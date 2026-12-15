# Banda

Banda is a native build of Bazel with TruffleStar, Elide’s Starlark runtime. The Bazel server runs without an installed JVM. Your build can still require a JDK or other toolchains.

**Banda is an experimental preview and remains closed-source.**

## Install Preview 4

Preview 4 fixes a [Linux crash during Python toolchain setup](https://github.com/elide-dev/banda/issues/1). It runs on Apple silicon, Linux ARM64 and Linux x86-64 (Haswell target, glibc or static musl).

[Preview 4 release notes](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.4) · [SHA-256 checksums](https://github.com/elide-dev/banda/releases/download/v9.3.3-trufflestar.4/SHA256SUMS)

Open [Software in Elide Cloud](https://console.elide.cloud/software) in a licensed organization and select Banda `9.3.3-trufflestar.4`. Ask a workspace owner or admin to create a key scoped only to `banda:download`. Put the following entry in `~/.netrc`, replace the placeholder with that key, and run `chmod 600 ~/.netrc`. Keep the key out of your repository.

```text
machine api.elide.cloud
  login banda
  password YOUR_WORKSPACE_API_KEY
```

Choose one installer. Both should report `bazel 9.3.3-trufflestar.4`.

### Bazelisk

Keep `.bazelversion` at the workspace root pinned to the upstream Bazel version.

```text
9.3.3
```

Replace the Preview 3 settings in `.bazeliskrc` with these two lines. Remove any conflicting `BAZELISK_BASE_URL`. The separate cache prevents reuse of stock Bazel or an older preview.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/licensed-9.3.3-trufflestar.4
BAZELISK_FORMAT_URL=https://api.elide.cloud/v1/bundles/files/banda/%v-trufflestar.4/%o-%m
```

Run `bazelisk --version` from the workspace, or `bazel --version` if Bazelisk is installed as `bazel`. The template selects glibc on Linux. For static Linux x86-64, append `-musl` to both values.

### mise

Choose your platform and copy its block into `mise.toml`. Replace any older Banda entry. Leave mise’s netrc support enabled.

<details>
<summary>macOS on Apple silicon</summary>

```toml
[tools."http:banda"]
version = "9.3.3-trufflestar.4"
url = "https://api.elide.cloud/v1/bundles/files/banda/9.3.3-trufflestar.4/darwin-arm64"
bin = "bazel"
checksum = "sha256:23a85e8c90370f98e914b3e51d27045ebbae9c4e67dd4c58ab8bcb21a98a0a6b"
```

</details>

<details>
<summary>Linux ARM64</summary>

```toml
[tools."http:banda"]
version = "9.3.3-trufflestar.4"
url = "https://api.elide.cloud/v1/bundles/files/banda/9.3.3-trufflestar.4/linux-arm64"
bin = "bazel"
checksum = "sha256:3160e45a9b279e931e080613079d1de2f23f6606acdc59434ee865561e418a87"
```

</details>

<details>
<summary>Linux x86-64 with glibc</summary>

```toml
[tools."http:banda"]
version = "9.3.3-trufflestar.4"
url = "https://api.elide.cloud/v1/bundles/files/banda/9.3.3-trufflestar.4/linux-x86_64"
bin = "bazel"
checksum = "sha256:58fefe25a874cbe651d789e3f835f5a0eb5c6f7bd500730079eb6f524340ef5d"
```

</details>

<details>
<summary>Static Linux x86-64 with musl</summary>

```toml
[tools."http:banda-musl"]
version = "9.3.3-trufflestar.4"
url = "https://api.elide.cloud/v1/bundles/files/banda/9.3.3-trufflestar.4/linux-x86_64-musl"
bin = "bazel"
checksum = "sha256:057982273f342d06caa47562b415b37a259f98d3fa1c66a4d31c38cc6b6565f9"
```

</details>

```sh
mise install
mise exec -- bazel --version
```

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

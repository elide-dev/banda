<p align="center">
  <img src="docs/banda.png" alt="A volcanic island in the Banda Sea">
</p>

<h1 align="center">Banda</h1>

<p align="center">
  <strong>Native Bazel.</strong> Bazel 9.4.0 compiled ahead of time into one executable.<br>
  The server starts without a JVM.
</p>

<p align="center">
  <a href="https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.10"><img src="https://img.shields.io/badge/release-Preview%2010-2ea44f" alt="Release Preview 10"></a>
  <a href="https://github.com/bazelbuild/bazel/releases/tag/9.4.0"><img src="https://img.shields.io/badge/Bazel-9.4.0-43a047?logo=bazel&logoColor=white" alt="Bazel 9.4.0"></a>
  <a href="docs/install.md#requirements"><img src="https://img.shields.io/badge/platforms-macOS%20arm64%20%C2%B7%20Linux%20x86--64%20%C2%B7%20Linux%20arm64-555" alt="Platforms macOS arm64, Linux x86-64 and Linux arm64"></a>
  <a href="https://github.com/elide-dev/banda/actions/workflows/action.yml"><img src="https://github.com/elide-dev/banda/actions/workflows/action.yml/badge.svg" alt="Setup action status"></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue" alt="License Apache-2.0 or MIT"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#performance">Performance</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="docs/install.md">Install guide</a> ·
  <a href="docs/tools.md">Tools</a> ·
  <a href="https://github.com/elide-dev/banda/releases">Releases</a>
</p>

## <a id="quick-start"></a><a id="install-preview-10"></a><a id="rhun"></a>⚡ Quick start

Install `bazel` for your account on macOS or Linux.

```sh
curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash
~/.local/bin/bazel --version   # bazel 9.4.0-trufflestar.10
```

<a id="bazelisk"></a><a id="pin-banda-with-bazelisk"></a>Or pin it for a whole project. Keep `.bazelversion` at `9.4.0` and add two keys to `.bazeliskrc`.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.10
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.10/bazel-%v-trufflestar-native-%o-%m
```

<a id="mise"></a><a id="offline-bundle"></a><a id="switch-back"></a>Your workspace, flags and `.bazelrc` stay as they are. Remove the link or the two keys to [switch back](docs/install.md#switch-back).

<a id="github-actions"></a>In GitHub Actions, the [setup action](docs/install.md#github-actions) installs the release you name, verifies it and caches it between runs.

```yaml
- uses: elide-dev/banda@v1
  with:
    version: 9.4.0-trufflestar.10
- run: bazel build //...
```

Banda also installs with [mise](docs/install.md#mise), an [offline bundle](docs/install.md#offline-bundle) and [direct downloads](docs/install.md#direct-downloads). The [install guide](docs/install.md) covers requirements, installer options and manual verification.

## <a id="performance"></a><a id="benchmarks"></a>📊 Performance

Banda Preview 10 and stock Bazel 9.4.0 on the same host, inputs and compilers.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-10/heap-512/heap-512-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-10/heap-512/heap-512-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-10/heap-512/heap-512-dark.svg">
  <img src="benchmarks/preview-10/heap-512/heap-512-light.svg" width="960" alt="With both servers limited to a 512 MiB heap, median hot RSS was 123.0 MiB with Banda and 431.7 MiB with Bazel 9.4.0, 71.5% lower, across three paired runs of the TruffleCEL edit loop on macOS ARM64.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-10/edits-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-10/edits-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-10/edits-dark.svg">
  <img src="benchmarks/preview-10/edits-light.svg" width="960" alt="Thirty edit and rebuild cycles on TruffleCEL on an Apple M5 Max. The median rebuild after a BUILD file edit took 19.3 ms with Banda and 48.2 ms with Bazel 9.4.0, 60% lower.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-10/projects-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-10/projects-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-10/projects-dark.svg">
  <img src="benchmarks/preview-10/projects-light.svg" width="960" alt="Hot RSS across ten open-source builds on Linux x86-64. The median fell from 513.5 MiB with Bazel 9.4.0 to 183.1 MiB with Banda, 64% lower, and was lower on all ten.">
</picture>

On those [ten upstream targets](benchmarks/preview-10/ci) Banda finished first in **90 of 90** paired timings. All 2,873 class files and 61 object files matched stock Bazel byte for byte.

| Linux x86-64, ten targets | Banda faster | Range of target medians |
| --- | ---: | ---: |
| First build | 30 of 30 | 1.12–1.63× |
| Source edit | 30 of 30 | 1.02–1.99× |
| Unchanged | 30 of 30 | 2.22–5.65× |

<details>
<summary>Small C++ build on macOS and Linux</summary>
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-10/overview-dark.svg">
  <img src="benchmarks/preview-10/overview-light.svg" width="960" alt="Small C++ build with Banda Preview 10 and Bazel 9.4.0. Hot RSS was 146.7 MiB against 386.0 MiB on an Apple M5 Max and 144.5 MiB against 349.3 MiB on Linux x86-64. First builds took 4,612 against 5,904 ms and 494 against 1,929 ms.">
</picture>

This sample is also a profile training workload. TruffleCEL and the C and C++ targets above were held out.

</details>

<details>
<summary>What the numbers leave out</summary>
<br>

- Memory covers the Bazel server process alone.
- Without a heap limit, median peak and post-collection server RSS were lower on all ten Linux targets. The separate static musl C++ fixture had higher peak RSS with Banda.
- The Mac is a development machine and the Linux host is a dedicated runner. Compare within a host.
- The ten targets ran locally. Remote execution has [separate checks](https://github.com/elide-dev/trufflestar/tree/main/integration/native/remote).

</details>

<a id="adding-native-compilers"></a>[All measurements, raw samples and method](benchmarks/preview-10) · [Heap limit run](benchmarks/preview-10/heap-512) · [Native compiler workers](benchmarks/preview-10/ci#java-and-kotlin-source-edits)

## <a id="how-it-works"></a><a id="why-banda-is-fast"></a><a id="just-bazel"></a>🔩 How it works

| Layer | In Banda |
| --- | --- |
| Server | Bazel’s Java server, compiled ahead of time with GraalVM Native Image and profile-guided optimization |
| Starlark | [TruffleStar](https://github.com/elide-dev/trufflestar), a Truffle evaluator for Starlark, runs every BUILD and `.bzl` function |
| Memory | Shenandoah runs in `adaptive-svm` mode |
| Everything else | Bazel 9.4.0 with about 1,500 lines of patches. Skyframe, the action executor, sandboxing, remote cache and remote execution are upstream code |

BUILD files, rules, `MODULE.bazel`, lockfiles and flags work unchanged. Build actions can still need a JDK, compiler or SDK.

[Architecture, compatibility checks and building from source](docs/how-it-works.md)

## <a id="developer-tools"></a><a id="bazel-mcp"></a>🧰 Tools

- **`bazel mcp`** serves 15 Bazel tools to coding agents over stdio. [Set it up](docs/tools.md#bazel-mcp)
- **VS Code** sets breakpoints in BUILD files and macros during a real build. [Install the extension](docs/tools.md#vs-code)
- **Tern** shows a live dashboard for `bazel build` and `bazel test`. [Enable it](docs/tools.md#tern)

<details>
<summary>MCP client configuration</summary>
<br>

```json
{
  "mcpServers": {
    "banda": { "command": "/absolute/path/to/bazel", "args": ["mcp"] }
  }
}
```

Use trusted clients and workspaces. Bazel commands can run code, use the network and write files.

</details>

## <a id="status"></a>🚧 Status

Banda is an experimental preview for Apple silicon, Linux x86-64 and Linux ARM64. Unusual rules, plugins and repository fetches can still need more Native Image metadata. If a build differs from stock Bazel, please [open an issue](https://github.com/elide-dev/banda/issues) with the command and `bazel --version`.

## License

[Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT) for original work · [Third-party notices](THIRD_PARTY.md) · [Contributing](CONTRIBUTING.md)

Banda is open source and supported by the [Elide](https://elide.dev) team.

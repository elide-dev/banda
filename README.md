<p align="center">
  <img src="docs/banda.png" alt="A volcanic island in the Banda Sea">
</p>

<h1 align="center">Banda</h1>

<p align="center">
  <strong>Native Bazel.</strong> Bazel 9.4.0 compiled ahead of time into one executable.<br>
  The server starts without a JVM.
</p>

<p align="center">
  <a href="https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.11"><img src="https://img.shields.io/badge/release-Preview%2011-2ea44f" alt="Release Preview 11"></a>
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

## <a id="quick-start"></a><a id="install-preview-11"></a><a id="rhun"></a>⚡ Quick start

Install `bazel` for your account on macOS or Linux.

```sh
curl -fsSL https://raw.githubusercontent.com/elide-dev/banda/main/install.sh | bash
~/.local/bin/bazel --version   # bazel 9.4.0-trufflestar.11
```

<a id="bazelisk"></a><a id="pin-banda-with-bazelisk"></a>Or pin it for a whole project. Keep `.bazelversion` at `9.4.0` and add two keys to `.bazeliskrc`.

```ini
BAZELISK_HOME=~/.cache/bazelisk-banda/trufflestar.11
BAZELISK_FORMAT_URL=https://github.com/elide-dev/banda/releases/download/v%v-trufflestar.11/bazel-%v-trufflestar-native-%o-%m
```

<a id="mise"></a><a id="offline-bundle"></a><a id="switch-back"></a>Your workspace, flags and `.bazelrc` stay as they are. Remove the link or the two keys to [switch back](docs/install.md#switch-back).

<a id="github-actions"></a>In GitHub Actions, the [setup action](docs/install.md#github-actions) installs the release you name, verifies it and caches it between runs.

```yaml
- uses: elide-dev/banda@v1
  with:
    version: 9.4.0-trufflestar.11
- run: bazel build //...
```

Banda also installs with [mise](docs/install.md#mise), an [offline bundle](docs/install.md#offline-bundle) and [direct downloads](docs/install.md#direct-downloads). The [install guide](docs/install.md) covers requirements, installer options and manual verification.

## <a id="performance"></a><a id="benchmarks"></a>📊 Performance

Preview 11 uses compact Shenandoah heuristics and a 512 MiB heap limit in batch and daemon mode. For larger workspaces, try `bazel --host_jvm_args=-Xmx2g build //...`. The limit covers the heap. Native allocations and compiler workers use additional memory.

We tested these settings on optimized Preview 10 binaries before building Preview 11. On the TruffleCEL edit loop, peak server RSS dropped **48% on Mac and 47% on Linux** compared with the previous defaults. Median edits took about 1 ms longer.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-11/heap-512-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-11/heap-512-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-11/heap-512-dark.svg">
  <img src="benchmarks/preview-11/heap-512.svg" width="776" alt="With a 512 MiB heap on both servers, median Mac RSS after collection was 124.3 MiB for Banda and 456.5 MiB for stock Bazel.">
</picture>

### Ten upstream targets

We compared Banda with stock Bazel 9.4.0 on the same host, inputs and compilers. Each trial starts a fresh server with dependencies already fetched, edits a source file, then rebuilds unchanged.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-11/memory-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-11/memory-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-11/memory-dark.svg">
  <img src="benchmarks/preview-11/memory.svg" width="776" alt="Across ten Linux targets, median peak server RSS fell from 1,008 to 284 MiB. After collection it fell from 583 to 196 MiB.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-11/timings-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-11/timings-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-11/timings-dark.svg">
  <img src="benchmarks/preview-11/timings.svg" width="776" alt="Banda was faster in 89 of 90 paired Linux timings, including 29 of 30 source edits.">
</picture>

On Linux x86-64, Banda finished first in **89 of 90** paired timings. On Apple silicon, median peak server RSS was 268 MiB for Banda and 749 MiB for stock Bazel. These are local builds with four jobs. RSS covers the Bazel server alone. We measured post-GC RSS after confirming collection and waiting 12 seconds.

<details>
<summary>TruffleCEL edits on Apple silicon</summary>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-11/edits-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-11/edits-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-11/edits-dark.svg">
  <img src="benchmarks/preview-11/edits.svg" width="776" alt="Median time for a BUILD edit on Apple silicon was 18.42 ms with Banda and 44.65 ms with stock Bazel.">
</picture>

</details>

<a id="adding-native-compilers"></a>
<details>
<summary>Elide compiler workers on Linux</summary>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="benchmarks/preview-11/workers-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="benchmarks/preview-11/workers-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="benchmarks/preview-11/workers-dark.svg">
  <img src="benchmarks/preview-11/workers.svg" width="776" alt="Elide compiler workers reduced median edit time on five of six JVM targets. Closure Compiler took longer.">
</picture>

</details>

[Method and raw samples](benchmarks/preview-11) · [Linux results](benchmarks/preview-11/linux/upstream/summary.md) · [Mac results](benchmarks/preview-11/mac/upstream/summary.md) · [Previous release](benchmarks/preview-10)

## <a id="how-it-works"></a><a id="why-banda-is-fast"></a><a id="just-bazel"></a>🔩 How it works

| Layer | In Banda |
| --- | --- |
| Server | Bazel’s Java server, compiled ahead of time with GraalVM Native Image and profile-guided optimization |
| Starlark | [TruffleStar](https://github.com/elide-dev/trufflestar), a Truffle evaluator for Starlark, runs every BUILD and `.bzl` function |
| Memory | Shenandoah in `adaptive-svm` mode with compact heuristics and a 512 MiB default heap |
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

[Opt-in Keris credential helper](docs/keris.md)

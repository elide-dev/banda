# How Banda works

[Layers](#why-banda-is-fast) · [Toolchain](#toolchain) · [Compatibility](#just-bazel) · [Starlark](#how-preview-11-runs-starlark) · [Build from source](#build-from-source)

<a id="why-banda-is-fast"></a>

## Layers

Stock Bazel ships a C++ client, a server JAR and an embedded JDK. Every new server boots a JVM, loads thousands of classes and interprets bytecode until HotSpot compiles it. Banda does that work once, at release time.

| Layer | What Banda does | Built with |
| --- | --- | --- |
| Server | Compiles Bazel’s server ahead of time into one native executable. There is no JVM boot, class loading or bytecode warmup. A profile recorded from a build, query and edit session guides the optimizer. | GraalVM Native Image with PGO |
| Client | Builds Bazel’s own C++ client at `-O3` with ThinLTO and dead stripping. It polls for a new server every 10 ms for the first 400 ms instead of every 100 ms and skips a time zone lookup on quiet commands. | Elide LLVM, Clang and LLD |
| Memory | Uses a collector that returns pages to the OS, so hot RSS stays low. Thread-local allocation buffers start at 32 KiB because Bazel starts many short-lived workers. | Shenandoah |
| Starlark | Runs every resolved Starlark function as a tree of Truffle nodes. | TruffleStar on Truffle |
| Threads | Keeps Bazel’s virtual threads. Caps the pool that creates execution root symlinks at eight threads, down from 200, and sizes the filesystem checker to the host. | Elide continuations |
| Local RPC | Serves the client’s gRPC connection from a native listener and event loops. Netty still handles HTTP/2 framing and flow control. | Bemo, on Apple silicon and glibc Linux x86-64 |
| Command output | Writes stdout and stderr messages straight into a sized buffer from a plan compiled out of Bazel’s protobuf schema at build time. | TruffleData |
| Starlark JSON | Decodes `json.decode` input in one native pass and builds Starlark lists and dictionaries from the result. | TruffleData with Myna, on Apple silicon and glibc Linux |
| Native libraries | Links Bazel’s Unix JNI library and zstd-jni into the server, so nothing is extracted to a temporary directory at startup. | Static JNI |
| Incremental state | Reuses correct workspace symlinks instead of recreating them and skips an empty action cache journal write on a clean build. | Small patches to Bazel |

Most of the measured gain comes from the server, client and memory rows. See the [TruffleStar evaluator notes](https://github.com/elide-dev/trufflestar#how-trufflestar-runs-starlark) for standalone measurements.

## Toolchain

| Component | Role in Preview 11 |
| --- | --- |
| [TruffleStar](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.11/integration/bazel#which-evaluator-runs) | Executes resolved Starlark statements and expressions directly. |
| [Elide’s GraalVM fork 25.7.0-elide.20](https://github.com/elide-dev/graal/releases/tag/gvm-elide-25.7.0-elide.20) | Builds the profile-guided Native Image server with compact Shenandoah heuristics and a 512 MiB default heap in `adaptive-svm` mode, virtual threads and Truffle. |
| [Elide LLVM 2026.12.5](https://github.com/elide-dev/toolchain/releases/tag/v2026.12.5) | Supplies Clang, LLD and target libraries. The C++ client uses ThinLTO. The server links [Unix JNI and Zstandard](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#static-jni) statically. |
| [TruffleData 0.30.0](https://github.com/elide-dev/truffledata/tree/v0.30.0) | Compiles the Bazel command schema into a [build-time plan](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/protobuf/GenerateRunResponsePlan.java) for streaming stdout and stderr on all four distributions. |
| [Myna 0.30.0](https://github.com/elide-dev/myna/tree/v0.30.0) | Binds TruffleData’s native JSON decoder through Truffle cells on Apple silicon and glibc Linux. Static musl uses Bazel’s decoder. |
| [Bemo 0.7.0](https://github.com/elide-dev/bemo/tree/v0.7.0) | Handles local daemon sockets on Apple silicon and glibc Linux x86-64. Bazel still manages remote cache and execution connections. |

Each native path has a startup switch that selects Bazel’s original code, which makes it easy to isolate a problem. See the [transport and serialization guide](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#daemon-transport-and-serialization).

```sh
bazel --host_jvm_args=-Dtrufflestar.bemo=false query //...          # Bazel's Netty listener
bazel --host_jvm_args=-Dtrufflestar.truffledata=false query //...   # generated protobuf marshaller
bazel --host_jvm_args=-Dtrufflestar.json=false query //...          # Bazel's JSON decoder
```

[Constrained BUILD evaluation](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/bazel/sandbox.md) is opt-in for one selected package. Bazel still controls action isolation. [Release diagnostics](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#netty-release-settings) explain how to enable Netty leak detection on a separate daemon.

### Incremental builds

Banda reuses correct workspace symlinks in the execution root. The [filesystem checker](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#incremental-builds) defaults to one worker per host CPU up to eight. Use `--experimental_fsvc_threads=200` after `build` to compare the upstream limit. On Linux you can opt into `--watchfs` on a local workspace. On macOS Banda scans even with that flag because FSEvents could miss rapid edits.

<a id="just-bazel"></a>

## Compatibility

Banda is a different way to compile Bazel. It is neither a rewrite nor a compatible reimplementation. We can run Skyframe and the execution engine natively today and still pick up changes to them from upstream. [How the server works and where Rust fits](https://github.com/elide-dev/trufflestar/blob/main/docs/native-bazel.md).

**What stays upstream.** The release starts from the [Bazel 9.4.0 source](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) at a pinned, checksummed commit. The client is Bazel’s C++ client. It talks to one server per output base over Bazel’s gRPC command protocol. That server runs Bazel’s Skyframe, action cache, sandbox, persistent workers, remote cache, remote execution and build event stream. Your BUILD files, `.bzl` rules, `MODULE.bazel`, lockfile, flags and `.bazelrc` are read by the same code that reads them today. There is nothing to migrate and [switching back](install.md#switch-back) is a configuration change.

**The changes are small enough to read.** The patches against Bazel 9.4.0 total about 1,500 lines across 20 files in [integration/native](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.11/integration/native) and [integration/bazel](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.11/integration/bazel). The Native Image is compiled from Bazel’s release server JAR with those classes placed ahead of it. The rest is new code beside Bazel.

| What changed | How |
| --- | --- |
| How the server is compiled | [Native Image](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#how-the-build-works) instead of a JAR on an embedded JDK. The work draws on [Bazel PR 30282](https://github.com/bazelbuild/bazel/pull/30282). |
| Which evaluator runs Starlark | [TruffleStar](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.11/integration/bazel#which-evaluator-runs) executes every resolved function body. Bazel still parses and resolves the files, binds arguments, loads modules and supplies the builtins and native rules. |
| A few hot paths | Launcher polling, symlink reuse, thread pool sizes, the action cache journal and local RPC, each in its [own patch](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#native-lookup-paths). |
| What was added | [`bazel mcp`](tools.md#bazel-mcp), [Tern dashboards](tools.md#tern) and build debugging from [VS Code](tools.md#vs-code) over Bazel’s Starlark debug server, bound to loopback. |

**We check compatibility against stock Bazel.**

- Stock and Banda must produce [identical class and object bytes](../benchmarks/preview-11) on ten upstream targets with stock compilers before a benchmark counts.
- The [workspace check](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/bazel/check-workspace) compares query output, lockfiles, transitions, aspects, action contents and error stacks. It runs with Bazel’s interpreter classes removed from the server JAR, so a pass cannot come from a silent fallback.
- The [command check](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.11/integration/native/commands) compares test results, exit codes and complete JSON and binary build event streams.
- Separate checks cover [Java, Rust, Go, Swift and Android toolchains](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/toolchains/README.md), [TLS, remote cache and remote execution](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/remote/README.md), and sandboxed persistent workers.

**It follows upstream.** A new Bazel release means rebasing a set of small patches. The same overlay has been adapted to [Bazel 7.7.3, 8.9.0 and 10.0.0rc5](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) and built natively as qualification targets. New Bazel features and fixes arrive with the base they shipped in.

### How Preview 11 runs Starlark

**TruffleStar is the only Starlark evaluator in Preview 11.** It [executes every resolved Starlark body](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.11/integration/bazel#which-evaluator-runs), including BUILD files, loaded functions and repository callbacks. Run `bazel --host_jvm_args=-Dtrufflestar.trace=true query //app:all` with a package in your workspace to see which functions run. Skyframe can reuse cached results.

The native build removes Bazel’s stock interpreter before compiling the server. The release checks look for stock entry points before stripping symbols. The old `trufflestar.workspace` and `trufflestar.bzl` options no longer select an evaluator. To compare with stock, run an upstream Bazel binary with a separate output base.

## Build from source

The [Preview 11 source](https://github.com/elide-dev/trufflestar/tree/36b4674dec3432167fa0958b6b240fb87e85400a) pins the Bazel base, Java dependencies and GraalVM builder. Install Bazelisk as `bazel`, Python 3.11+, `curl`, `patch`, `tar` and a local C/C++ toolchain. On glibc Linux, also install `libc++-dev` and `libc++abi-dev` for the system toolchain. Run these commands on macOS or Linux.

```sh
git clone --branch v9.4.0-trufflestar.11 --depth 1 https://github.com/elide-dev/trufflestar.git
cd trufflestar
mkdir -p dist
curl -fLsS https://codeload.github.com/bazelbuild/bazel/tar.gz/ae695b6c4615882b8eb53c87ee9f324028f11776 -o dist/bazel.tar.gz
echo '0bd83cdc816029fc2fb999be1c1ffff4bc1efc819ea27e28839412231fb237b6  dist/bazel.tar.gz' | shasum -a 256 -c -
integration/native/build-bazel --bazel-archive dist/bazel.tar.gz --output dist/banda
dist/banda --version
```

This builds a local Community Edition image. Allow space for the SDK and temporary build tree, plus up to 18 GiB of builder heap. The script patches a temporary copy of the Bazel source, compiles the server with Native Image, builds the client and then checks the result against stock Bazel before it writes the executable. See the [optimized build](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.11/integration/native/README.md#optimized-build) for EE, profile-guided optimization and ThinLTO.

### Other platforms

The [host matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md) tracks work on Windows and Intel Macs. The experimental [offline bundle](install.md#offline-bundle) carries the Apple silicon and glibc Linux executables in one file. The [install script](install.md#rhun) downloads just the one your host needs.

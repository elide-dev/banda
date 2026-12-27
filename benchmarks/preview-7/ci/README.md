# Preview 7 on the Mac CI pool and Linux benchmark runner

On December 27, 2026, we compared the [published executables](../../../releases/v9.4.0-trufflestar.7/SHA256SUMS) with [stock Bazel 9.4.0](https://github.com/bazelbuild/bazel/releases/tag/9.4.0) and [Preview 6](../../../releases/v9.4.0-trufflestar.6/SHA256SUMS). Each report includes SHA-256 digests. The Linux binary uses glibc. [Static musl](../linux-x86_64.md) and the [earlier local M5 Max run](../README.md) are separate experiments.

| Runner | Processor | C++ | TruffleCEL edits | Java and Kotlin |
| --- | --- | --- | --- | --- |
| [macos-arm64-cipool](https://github.com/elide-dev/trufflestar/actions/runs/52140855731) | Apple M4 Max | [8 trials](macos-arm64-build.json) | [30 cycles](macos-arm64-edits.json) | [6 targets](macos-arm64-upstream.md) |
| [linux-amd64-hwbench](https://github.com/elide-dev/trufflestar/actions/runs/52141334379) | AMD Ryzen Threadripper PRO 9965WX | [8 trials](linux-amd64-build.json) | [30 cycles](linux-amd64-edits.json) | [6 targets](linux-amd64-upstream.md) |

The Linux host is a dedicated hardware benchmark runner. The Mac belongs to a CI pool. Jobs start in fresh directories with private homes and caches. We do not require a freshly booted machine, evict OS caches or certify exclusive use of the Mac. Compare binaries **within** each host. The toolchains and target CPUs differ.

## Server memory after collection

[Linux report](linux-amd64-retained.md) · [Raw samples](linux-amd64-retained.json) · [CI job](https://github.com/elide-dev/trufflestar/actions/runs/52152427546/job/161266223277)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../retained-dark.svg">
  <img src="../retained-light.svg" alt="Post-GC RSS and peak RSS across ten targets with Banda's first-tier threshold set to 5,000">
</picture>

This is a separate run of the [5,000 threshold experiment](#delaying-the-first-truffle-compilation). The ten targets use the same compilers as stock. All timed builds finish before we request a collection. In one `bazel info` call, the harness reads the server PID and the GC count, requests `used-heap-size-after-gc` and reads the count again. The PID must match the original server and the count must increase.

**Post-GC RSS** is server RSS after the request and 12 seconds idle. **Peak RSS** is the maximum sampled server RSS during the three builds of the same trial. The chart takes the median of each target’s three trials and then the median across the ten targets. Whiskers span the middle half of the target medians.

**RSS change after GC** is the settled reading minus the reading before the request, calculated for each trial. A negative number means less resident memory. It includes idle work and the time required to return pages to the OS. It cannot measure the size of discarded objects. See the [memory protocol](https://github.com/elide-dev/trufflestar/tree/main/tools/upstream#post-gc-rss-and-peak-rss).

The [Linux data](linux-amd64-retained.md) covers 60 daemon lifetimes. Banda used less post-GC memory on all ten targets, with median peak RSS below stock on Brotli, Snappy and RE2. Select `suite=upstream` and `first_tier=5000` in the release replay workflow to repeat this comparison.

## Java and Kotlin builds

[Linux report](linux-amd64-upstream.md) · [Raw samples](linux-amd64-upstream.json) · [Linux run](https://github.com/elide-dev/trufflestar/actions/runs/52135530593/job/161223832993)

[Mac report](macos-arm64-upstream.md) · [Raw samples](macos-arm64-upstream.json) · [Mac run](https://github.com/elide-dev/trufflestar/actions/runs/52141878972)

The revision at the top of each report identifies the benchmark harness. The Mac job fetched Preview 7 by its pinned release manifest. The Linux job reused the verified build artifact. Both SHA-256 digests match the public downloads.

The [upstream suite](https://github.com/elide-dev/trufflestar/tree/main/tools/upstream) measures six library targets in five pinned repositories. Three rounds rotate the order of stock Bazel, Banda with the same compilers and Banda with Elide 1.7.0-rc.3 and rules_elide at `b597d600`. Each trial builds in a disposable checkout with four jobs. CodSpeed profiles the cold build after fetching dependencies, the warm build after editing one source and the hot build with unchanged inputs.

The chart compares **Banda with the stock compilers** against stock Bazel. Each time cell is the median of three paired ratios (stock time divided by Banda time). The last column shows the median paired change in the Bazel server’s sampled peak RSS on unchanged builds. The client, compiler workers, actions and sampler are excluded. Sampling can miss short peaks. We retained the original server measurements from the CI artifacts and removed the separate worker and process tree fields. See the reports for absolute values, ranges, class comparisons and Elide worker routing.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../projects-dark.svg">
  <img src="../projects-light.svg" alt="Six upstream targets compared on first builds, source edits, unchanged builds and resident memory">
</picture>

## C and C++ projects

[Linux report](linux-amd64-native.md) · [Raw samples](linux-amd64-native.json) · [Mac report](macos-arm64-native.md) · [Raw samples](macos-arm64-native.json) · [Linux run](https://github.com/elide-dev/trufflestar/actions/runs/52150696287) · [Mac job](https://github.com/elide-dev/trufflestar/actions/runs/52145327890/job/161243528514)

Each pair uses the same host compiler and builds the same static library. The harness edits one C or C++ source on a disposable copy and verifies the member names and object bytes inside each archive. This covers the Brotli encoder, Snappy, RE2 and Abseil Strings. These four upstream targets were held out of PGO training. The first build, edit and unchanged build use the same timing and memory definitions as the Java and Kotlin chart.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../native-dark.svg">
  <img src="../native-light.svg" alt="Brotli, Snappy, RE2 and Abseil Strings compared with stock Bazel on Linux and macOS">
</picture>

## Delaying the first Truffle compilation

This experiment uses the published executable with one startup flag. During package loading, some macros run hundreds of times and then stop as Bazel reuses their results. Raising the first-tier threshold lets more of those macros finish without paying the memory cost of compilation. Hot code can still reach the optimizing tier.

```sh
bazel --host_jvm_args=-Dpolyglot.engine.FirstTierCompilationThreshold=5000 build //...
```

Keep startup settings the same between invocations to reuse the daemon. Changing the flag restarts the server. To keep the setting across commands, add this line to your personal `~/.bazelrc`.

```text
startup --host_jvm_args=-Dpolyglot.engine.FirstTierCompilationThreshold=5000
```

The [Mac run](https://github.com/elide-dev/trufflestar/actions/runs/52145889201) completed all 90 pairs with lower elapsed time and lower server RSS for Banda. See the [per-target report](macos-arm64-threshold.md) and [raw samples](macos-arm64-threshold.json). The narrowest lead was 1.01× on a Closure Compiler edit. Three rounds cannot establish a stable advantage that small.

The [Linux run](https://github.com/elide-dev/trufflestar/actions/runs/52151616863) also finished faster in 90 of 90 pairs, with lower sampled peak RSS in 23. On the unchanged builds, Brotli, Snappy and RE2 used less server memory. The other seven targets used more. See the [Linux report](linux-amd64-threshold.md) and [raw samples](linux-amd64-threshold.json).

| Host | Settings | Faster | Lower phase peak RSS | Both |
| --- | --- | ---: | ---: | ---: |
| Apple M4 Max | Default | 30/30 | 3/30 | 3/30 |
| Apple M4 Max | First tier at 5,000 | 30/30 | 30/30 | 30/30 |
| Linux x86-64 | Default | 30/30 | 0/30 | 0/30 |
| Linux x86-64 | First tier at 5,000 | 30/30 | 7/30 | 7/30 |

Each count covers ten targets and three phases, using the median of three pairs per target and phase. The defaults combine the two disjoint project suites above. These trials measured peak RSS only.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../threshold-dark.svg">
  <img src="../threshold-light.svg" alt="First build, source edit, unchanged build and server RSS with the experimental first-tier threshold set to 5,000">
</picture>

Both sides use the same compilers. Each ratio uses the stock trials from the same run. The defaults and the threshold experiment ran separately. Comparing their absolute times or RSS across runs also captures differences in machine load and stock JVM behavior. Select `suite=upstream` and `first_tier=5000` to repeat this experiment.

## C++ and TruffleCEL

Each C++ trial starts a new server with a fresh output base after fetching dependencies, then builds the same executable again. This small C++ fixture was also used for profile-guided optimization. Each TruffleCEL configuration uses its own warmed daemon for 30 cycles. Each cycle repeats the last build, changes a BUILD attribute, then edits a loaded module in a [pinned checkout](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7). This tests a single rule added by the harness. The full TruffleCEL Java library is measured separately above.

Wall time includes the client. The chart bars are medians, whiskers span the middle half of samples and speedups divide the two medians. The tables also include the full range and nearest-rank p95 for 30-cycle runs. RSS here is the median sampled peak of the server alone, in MiB. Instructions are medians of the client and server total, in millions. Linux counts user instructions from counter attachment. Darwin uses process resource counters. Further controls in the raw files include the same Banda executable with Bazel’s built-in evaluator.

### Apple M4 Max · 25.5.0

| Task | Version | Median ms | Min–max ms | p95 ms | RSS MiB | Instructions M |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| C++ first | Stock | 4,220.80 | 4,158.99–4,273.60 | — | 524.5 | 60,950.1 |
| C++ first | Preview 6 | 2,989.73 | 2,960.71–3,035.75 | — | 430.3 | 7,425.8 |
| C++ first | **Preview 7** | 2,922.44 | 2,886.49–2,975.47 | — | 373.0 | 15,236.7 |
| C++ unchanged | Stock | 85.83 | 80.44–89.27 | — | 419.4 | 2,082.1 |
| C++ unchanged | Preview 6 | 31.55 | 31.15–32.63 | — | 446.8 | 353.3 |
| C++ unchanged | **Preview 7** | 21.69 | 20.25–21.96 | — | 372.7 | 273.4 |
| TruffleCEL unchanged | Stock | 59.34 | 55.19–84.91 | 69.70 | 449.8 | 612.8 |
| TruffleCEL unchanged | Preview 6 | 30.87 | 29.06–38.11 | 36.41 | 809.8 | 277.5 |
| TruffleCEL unchanged | **Preview 7** | 19.19 | 18.24–23.64 | 23.61 | 236.8 | 180.0 |
| BUILD edit | Stock | 65.76 | 59.49–87.40 | 80.36 | 451.8 | 736.2 |
| BUILD edit | Preview 6 | 33.64 | 32.38–1,087.23 | 38.36 | 820.8 | 308.0 |
| BUILD edit | **Preview 7** | 22.01 | 20.59–27.44 | 26.58 | 236.9 | 208.2 |
| .bzl edit | Stock | 65.81 | 61.31–85.63 | 81.79 | 449.7 | 765.9 |
| .bzl edit | Preview 6 | 33.71 | 31.92–41.49 | 36.23 | 831.8 | 307.3 |
| .bzl edit | **Preview 7** | 21.96 | 20.77–28.13 | 26.61 | 236.9 | 207.3 |

### AMD Ryzen Threadripper PRO 9965WX 24-Cores · 6.8.0-155-generic

| Task | Version | Median ms | Min–max ms | p95 ms | RSS MiB | Instructions M |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| C++ first | Stock | 1,938.20 | 1,921.85–2,003.07 | — | 342.8 | 41,780.4 |
| C++ first | Preview 6 | 562.92 | 558.02–572.10 | — | 425.1 | 5,469.0 |
| C++ first | **Preview 7** | 567.74 | 540.21–596.48 | — | 514.1 | 10,268.7 |
| C++ unchanged | Stock | 78.44 | 72.13–82.22 | — | 363.1 | 1,551.6 |
| C++ unchanged | Preview 6 | 31.63 | 29.60–34.64 | — | 445.3 | 224.9 |
| C++ unchanged | **Preview 7** | 14.20 | 12.64–1,018.25 | — | 514.6 | 99.8 |
| TruffleCEL unchanged | Stock | 38.31 | 34.10–71.26 | 49.28 | 368.2 | 331.4 |
| TruffleCEL unchanged | Preview 6 | 20.57 | 18.53–37.46 | 30.63 | 681.0 | 104.4 |
| TruffleCEL unchanged | **Preview 7** | 8.43 | 7.73–15.11 | 12.92 | 308.7 | 69.9 |
| BUILD edit | Stock | 47.73 | 40.38–77.50 | 62.50 | 368.4 | 488.7 |
| BUILD edit | Preview 6 | 24.69 | 22.32–34.68 | 32.53 | 688.4 | 118.5 |
| BUILD edit | **Preview 7** | 11.19 | 10.19–17.99 | 17.07 | 308.7 | 80.7 |
| .bzl edit | Stock | 48.58 | 41.97–68.32 | 63.76 | 368.9 | 404.7 |
| .bzl edit | Preview 6 | 25.28 | 21.85–36.57 | 33.51 | 695.6 | 118.4 |
| .bzl edit | **Preview 7** | 11.07 | 10.23–20.01 | 17.32 | 308.7 | 80.6 |

The Linux unchanged C++ median hides one 1,018 ms Banda build. A separate [nine-trial run](../linux-x86_64.md) also saw a long pause. On the Mac, Preview 7 retired more than twice as many instructions as Preview 6 on the first C++ build, despite a slightly lower median time.

## Reproduce the comparison

In a [TruffleStar checkout](https://github.com/elide-dev/trufflestar), run the following on an idle Apple silicon Mac or Linux x86-64 machine with the host build tools installed. The [replay script](https://github.com/elide-dev/trufflestar/blob/main/tools/banda/benchmark_release.py) verifies the downloads against the release pins. Pick a fresh output directory. Linux instruction counters require access to perf events.

```sh
python3 tools/banda/benchmark_release.py dist/preview-7-replay \
  --tag v9.4.0-trufflestar.7 --baseline v9.4.0-trufflestar.6
tools/report-bench dist/preview-7-replay/build.json
```

Maintainers can dispatch [Benchmark published Banda releases](https://github.com/elide-dev/trufflestar/actions/workflows/release-benchmarks.yml) on main. Choose `macos-arm64`, `linux-amd64` or `both`. Select `fixtures` for the C++ example and TruffleCEL edits, `jvm` for the six Java and Kotlin targets, `native` for the four C and C++ targets or `upstream` for all ten. Leave `first_tier` at `default` to reproduce the release charts. Download the corresponding `published-<platform>` artifact. Only the fixtures include Preview 6.

To rebuild the light and dark charts from this repository, start at the **Banda** root. The [renderer](../render.py) uses the [TruffleData chart code and typefaces](https://github.com/elide-dev/truffledata/tree/7750c410277951b93d6c1f8c03dd091077398481/tools/bench) and checks the renderer digest, executable hashes and trial counts.

```sh
git clone --depth 1 --branch v0.30.0 https://github.com/elide-dev/truffledata.git ../truffledata
uv run benchmarks/preview-7/render.py ../truffledata --check
```

Omit `--check` to write the SVGs. See the [font notices](../../../THIRD_PARTY.md).

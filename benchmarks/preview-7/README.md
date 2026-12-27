# Banda Preview 7 benchmarks

**[Start with the Mac and Linux CI results](ci/README.md)** for the release comparison, raw data, ranges and reproduction commands. The local run below used a different machine with other activity during measurement. It is separate from the CI figures in the main README.

## Local Apple M5 Max run

On an Apple M5 Max, Preview 7 took **20.30 ms** after a BUILD edit on the TruffleCEL probe, down from **36.81 ms** in Preview 6 and **49.67 ms** in stock Bazel. Median sampled peak server memory fell to **227 MiB**, compared with **790 MiB** and **473 MiB** respectively.

The first C++ build finished 4% sooner than in Preview 6 and used 24% less server memory. It also retired **93% more instructions**. In a [control using the same Preview 7 binary](evaluator-control.csv), selecting Bazel’s built-in evaluator with `--host_jvm_args=-Dtrufflestar.workspace=false` reduced the median from 15.94 billion instructions to 8.19 billion. Elapsed time changed from 4.71 s to 4.68 s. The extra work is specific to the first build in this comparison. Preview 7 retired fewer instructions on all four incremental workloads.

[318 measurements](darwin-arm64.csv) cover the three distributions with their default evaluators. The last two columns show the change in Preview 7 relative to each baseline. Negative values mean less time, memory or work.

See [Linux x86-64](linux-x86_64.md) for the glibc and static musl runs on separate hardware.

## Median elapsed time in milliseconds

| Workload | Stock 9.4.0 | Preview 6 | Preview 7 | vs. stock | vs. Preview 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| C++ first | 6,123.65 | 4,904.80 | 4,710.11 | -23.1% | -4.0% |
| C++ unchanged | 68.34 | 31.89 | 22.02 | -67.8% | -31.0% |
| TruffleCEL unchanged | 42.52 | 33.02 | 17.57 | -58.7% | -46.8% |
| TruffleCEL BUILD edit | 49.67 | 36.81 | 20.30 | -59.1% | -44.8% |
| TruffleCEL .bzl edit | 49.78 | 36.11 | 21.27 | -57.3% | -41.1% |

## Median peak server RSS in MiB

| Workload | Stock 9.4.0 | Preview 6 | Preview 7 | vs. stock | vs. Preview 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| C++ first | 503.7 | 454.0 | 343.7 | -31.8% | -24.3% |
| C++ unchanged | 418.1 | 472.3 | 343.4 | -17.9% | -27.3% |
| TruffleCEL unchanged | 475.5 | 783.6 | 226.7 | -52.3% | -71.1% |
| TruffleCEL BUILD edit | 473.3 | 790.3 | 226.8 | -52.1% | -71.3% |
| TruffleCEL .bzl edit | 473.5 | 797.8 | 226.8 | -52.1% | -71.6% |

## Median client and server instructions in millions

| Workload | Stock 9.4.0 | Preview 6 | Preview 7 | vs. stock | vs. Preview 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| C++ first | 62,939.4 | 8,267.2 | 15,937.2 | -74.7% | +92.8% |
| C++ unchanged | 2,068.8 | 421.2 | 322.2 | -84.4% | -23.5% |
| TruffleCEL unchanged | 708.8 | 339.5 | 221.9 | -68.7% | -34.6% |
| TruffleCEL BUILD edit | 759.2 | 369.9 | 250.2 | -67.0% | -32.4% |
| TruffleCEL .bzl edit | 861.1 | 367.5 | 253.5 | -70.6% | -31.0% |

## 95th percentile elapsed time in milliseconds

| Workload | Stock 9.4.0 | Preview 6 | Preview 7 | vs. stock | vs. Preview 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| TruffleCEL unchanged | 67.36 | 66.39 | 20.15 | -70.1% | -69.6% |
| TruffleCEL BUILD edit | 94.21 | 50.76 | 24.30 | -74.2% | -52.1% |
| TruffleCEL .bzl edit | 71.84 | 44.62 | 24.85 | -65.4% | -44.3% |

## How we measured

We ran the [release harness](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/tools/bench-build) on 2026-12-27 on one Apple M5 Max running macOS 26 on ARM64 (Darwin 25.6.0). The results describe two small targets on this machine. The host also downloaded Linux build artifacts during the run.

- **First build and repeat.** Eight trials per distribution built a C++ executable and repeated the command on the same daemon. Each trial started with a fresh output base and primed downloads. The order rotated. This fixture also helped train Banda’s profile-guided build.
- **Incremental edits.** The [held-out harness](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/tools/bench_project.py) builds one [probe rule](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/tools/heldout/ts_probe.bzl) in a disposable copy of [TruffleCEL](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7). Each daemon ran 30 cycles of an unchanged build, a BUILD edit and a loaded module edit. The harness checked output and server identity after every invocation. Configurations ran in sequence, so background load can affect comparisons. The 95th percentile is the 29th sorted value of each 30-sample series.
- **Counters.** Wall time includes client startup through exit. The [sampler](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.7/tools/bench_metrics.py) reads server RSS at roughly 10 ms intervals and can miss brief peaks. Instruction counts sum the client and server task deltas for each command, including background work during the command. Both process metrics exclude compiler and worker subprocesses.

## Reproduce

From a [TruffleStar checkout](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7), set `STOCK`, `P6` and `P7` to the absolute paths of the three macOS arm64 executables. Use the direct binaries. The commands also collect evaluator controls. The tables above compare the distribution defaults.

| Executable | SHA-256 |
| --- | --- |
| [Stock Bazel 9.4.0](https://releases.bazel.build/9.4.0/release/bazel-9.4.0-darwin-arm64) | `e5c965578ee480a1f1ada75f8679db1e32a1b1a6740a5c11100b8f9cbc803266` |
| [Banda Preview 6](../../releases/v9.4.0-trufflestar.6/SHA256SUMS) | `a8ab49b5bff39ce5ef4cdd3afe93ce4be4b2ecf1314ef2eda5074ec5868ccab0` |
| [Banda Preview 7](../../releases/v9.4.0-trufflestar.7/SHA256SUMS) | `b778a1ed44155c370c8457a1539e9fa3d2bdbd795d2360404ac13d9409e18d8c` |

```sh
mkdir -p dist
tools/bench-build --release --runs 8 --require-metrics \
  --stock "$STOCK" --native "$P7" --baseline-native "$P6" --json dist/build.json
curl -fLsS https://codeload.github.com/elide-dev/trufflecel/tar.gz/b2d861b04420fa6640a98fe9a3390358fb4d76a7 \
  -o dist/heldout.tar.gz
tools/bench-build --held-out dist/heldout.tar.gz --runs 30 --require-metrics \
  --stock "$STOCK" --native "$P7" --baseline-native "$P6" --json dist/edits.json
```

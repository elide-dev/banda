# Banda 512 MiB compact Shenandoah benchmarks

30 December 2026 · macOS arm64 M5 Max, then Linux amd64 Threadripper PRO 9965WX

Preview 11 uses compact Shenandoah heuristics and a 512 MiB heap. Against Preview 10 defaults it cut peak server RSS 33% on Mac and 42% on Linux on the build fixture and 48% and 47% during the edit loop. Median BUILD and module edits cost an extra 1.0–1.3 ms. Benefits were smaller after forced collection and 12 seconds idle.

The baseline is optimized Preview 10 with its shipped defaults. The candidate (default in edit tables, Banda in build tables) uses the identical PGO binary with `--host_jvm_args=-Xmx512m --host_jvm_args=-XX:ShenandoahGCHeuristics=compact`. These measurements preceded the Preview 11 release build. The ten upstream targets compare against stock Bazel 9.4.0. Only the fixtures isolate the tuning effect. Measurements cover server RSS and exclude worker memory. Timed builds use persistent daemons. The batch fetch is untimed.

Each suite started after a 30-second window averaging at least 90% CPU idle with each five-second interval at least 85% idle. Hosts were shared. See [Mac idle samples](mac/idle.txt) and [Linux idle samples](linux/idle.txt).

The separate paired TruffleCEL test capped both heaps at 512 MiB. After 30 edit cycles and collection, median idle RSS across three matching-output pairs was 124 vs 457 MiB on [Mac](mac/heap.json) and 148 vs 556 MiB on [Linux](linux/heap.json) for Banda vs stock.

## Apple silicon

All 78 trials completed. RSS covers the server alone. Each RSS column gives the median across project medians in MiB. Speedups use the geometric mean of project median paired ratios. Above 1× favors Banda.

| Lane | Targets | Peak stock | Peak Banda | Post-GC stock | Post-GC Banda | Cold | Warm edit | Hot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| banda | 10 | 748.8 | 268.3 | 513.8 | 171.4 | 1.25× | 1.27× | 2.16× |
| elide | 6 | 766.5 | 335.3 | 550.7 | 200.1 | 0.66× | 1.67× | 2.16× |

TruffleCEL median times in ms across 30 cycles.

| Mode | Unchanged | BUILD edit | Module edit |
|---|---:|---:|---:|
| stock | 40.02 | 44.65 | 45.31 |
| baseline | 15.23 | 17.41 | 17.10 |
| default | 16.51 | 18.42 | 18.41 |

Eight-trial build fixture medians

| Mode | Cold ms | Unchanged ms | Peak MiB | Post-GC MiB |
|---|---:|---:|---:|---:|
| Stock, daemon | 5764.14 | 63.56 | 497.64 | 384.61 |
| Banda, daemon | 4568.65 | 19.09 | 195.38 | 144.13 |
| Banda interpreter, daemon | 5027.62 | 19.57 | 195.05 | 140.91 |
| Baseline 1, daemon | 4590.90 | 19.24 | 292.59 | 147.16 |

[Upstream details](mac/upstream/summary.md) · [Build data](mac/build.json) · [Edit retention](mac/edits.md) · [Edit data](mac/edits.json)

## Linux x86-64

All 78 trials completed. RSS covers the server alone. Each RSS column gives the median across project medians in MiB. Speedups use the geometric mean of project median paired ratios. Above 1× favors Banda.

| Lane | Targets | Peak stock | Peak Banda | Post-GC stock | Post-GC Banda | Cold | Warm edit | Hot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| banda | 10 | 1008.1 | 283.5 | 583.3 | 196.4 | 1.26× | 1.28× | 3.51× |
| elide | 6 | 1134.4 | 363.4 | 644.1 | 224.8 | 1.19× | 2.07× | 3.27× |

TruffleCEL median times in ms across 30 cycles.

| Mode | Unchanged | BUILD edit | Module edit |
|---|---:|---:|---:|
| stock | 34.99 | 42.58 | 43.41 |
| baseline | 10.81 | 14.24 | 14.12 |
| default | 11.22 | 15.50 | 15.17 |

Linux hardware instruction counts were unavailable. The standard reporter marks the run incomplete. This separate summary uses only recorded wall time and server RSS.

Eight-trial build fixture medians

| Mode | Cold ms | Unchanged ms | Peak MiB | Post-GC MiB |
|---|---:|---:|---:|---:|
| Stock, daemon | 1792.28 | 76.59 | 573.56 | 457.13 |
| Banda, daemon | 612.14 | 14.13 | 206.04 | 154.03 |
| Banda interpreter, daemon | 639.15 | 13.84 | 200.99 | 149.99 |
| Baseline 1, daemon | 688.51 | 15.01 | 355.42 | 167.73 |

[Upstream details](linux/upstream/summary.md) · [Build data](linux/build.json) · [Edit retention](linux/edits.md) · [Edit data](linux/edits.json)

## Reproducing the measurements

Check out [the harness](https://github.com/elide-dev/trufflestar/tree/3e01468608558376992234bbc870e758456347ab) and apply the patch for your host with `git apply`. Use the [optimized Preview 10 binaries](../../releases/v9.4.0-trufflestar.10/SHA256SUMS) for both the candidate and the baseline. The patches add the candidate startup flags. Run the [upstream suite](https://github.com/elide-dev/trufflestar/tree/3e01468608558376992234bbc870e758456347ab/tools/upstream) with JDK 25.0.2, four jobs and three rounds. For the matched heap comparison, use [the paired driver](measure.py) with stock Bazel and the same Preview 10 binary.

Run `uv run benchmarks/preview-11/charts.py --check` from the Banda repository root to verify the figures.

## Verification

Harness revision 3e0146860855. The [Mac patch](harness.patch) and [Linux patch](linux/harness.patch) record the isolated harness changes. All 468 timed upstream commands were checked for expected flags, and all 156 profiles were present. On Linux, the initial profiling attempt stalled because the profiler waited on the live daemon. The full Linux rerun measured retention and shut down the server after CodSpeed wrote the three timed results and before symbolication finished. The discarded attempt is excluded. Hardware instruction counters were inaccessible for the Linux fixtures. The separate fixture summary checks all eight pairs of time and RSS observations per configuration.

## Charts

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="heap-512-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="heap-512-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="heap-512-dark.svg">
  <img src="heap-512.svg" width="776" alt="With a 512 MiB heap on both servers, median Mac RSS after collection was 124.3 MiB for Banda and 456.5 MiB for stock Bazel.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="memory-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="memory-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="memory-dark.svg">
  <img src="memory.svg" width="776" alt="Across ten Linux targets, median peak server RSS fell from 1,008 to 284 MiB. After collection it fell from 583 to 196 MiB.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="timings-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="timings-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="timings-dark.svg">
  <img src="timings.svg" width="776" alt="Banda was faster in 89 of 90 paired Linux timings, including 29 of 30 source edits.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="edits-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="edits-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="edits-dark.svg">
  <img src="edits.svg" width="776" alt="Median time for a BUILD edit on Apple silicon was 18.42 ms with Banda and 44.65 ms with stock Bazel.">
</picture>

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="workers-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="workers-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="workers-dark.svg">
  <img src="workers.svg" width="776" alt="Elide compiler workers reduced median edit time on five of six JVM targets. Closure Compiler took longer.">
</picture>

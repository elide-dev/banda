# Banda Preview 10 on ten upstream targets

[Linux x86-64 report](linux-amd64-upstream.md) · [Linux trials](linux-amd64-upstream.json) · [Apple silicon report](macos-arm64-upstream.md) · [Mac trials](macos-arm64-upstream.json)

## Linux x86-64 with stock compilers

Banda finished first in **90 of 90 paired timings** with the same compilers as stock Bazel 9.4.0. Across the ten targets, all 2,873 class files and 61 object files matched byte for byte.

| Phase | Faster with Banda | Range of per-target median speedups |
| --- | ---: | ---: |
| First build | 30 of 30 | 1.12–1.63× |
| Source edit | 30 of 30 | 1.02–1.99× |
| Unchanged | 30 of 30 | 2.22–5.65× |

Each target ran three rounds. A round starts a server, builds the target, rebuilds after a source edit and rebuilds unchanged. Each ratio divides stock time by Banda time for the same target and round. The range spans the ten per-target medians.

Banda had lower median peak and post-collection server RSS on all ten targets. Across target medians, peak RSS fell from 544.9 to 393.4 MiB and post-collection RSS fell from 513.5 to 183.1 MiB. The sampler measures the server process alone every 10 ms and can miss short peaks. The post-collection reading follows a confirmed collection and 12 seconds of idle time.

## Java and Kotlin source edits

Median rebuild times in milliseconds after a source edit on Linux x86-64. The last column also switches compiler workers. Closure Compiler took longer with the Elide workers in this run.

| Target | Stock Bazel | Banda | Banda + Elide |
| --- | ---: | ---: | ---: |
| Guice | 1,370.4 | 1,283.5 | 775.5 |
| Flogger | 248.2 | 163.4 | 130.4 |
| Flogger checks | 188.6 | 94.7 | 40.2 |
| Closure Compiler | 5,687.9 | 5,590.3 | 5,902.1 |
| Dagger · Hilt | 1,003.6 | 906.3 | 328.8 |
| TruffleCEL | 1,254.5 | 1,112.5 | 951.1 |

| Server memory across these six targets (MiB) | Stock Bazel | Banda | Banda + Elide |
| --- | ---: | ---: | ---: |
| Peak RSS | 550.4 | 401.4 | 435.8 |
| Hot RSS | 535.7 | 188.0 | 208.8 |

## Method and verification

The [harness](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.10/tools/upstream) used four jobs and three rounds per project. Each host ran 78 trials covering 234 builds. The Elide worker comparison checks public signatures and class names for Dagger because its compiler settings differ. The other outputs must match byte for byte.

Run `python3 verify.py` here to check the Linux [CI artifact](https://github.com/elide-dev/trufflestar/actions/runs/52725495500/artifacts/18239783843) against its recorded JSON digest, the release checksums, compiler routes, outputs and tables. The Apple silicon run used the same source commit on an Apple M5 Max development machine. Compare configurations within a host.

# Banda Preview 7 on Linux x86-64

We built a small C++ executable and repeated the command on the same server. The glibc and static musl trials ran in separate jobs on the dedicated AMD Ryzen Threadripper PRO 9965WX host. Each job measured its own stock Bazel 9.4.0 baseline. Compare each package to its own baseline.

The table shows medians across nine trials. Time includes the client. Memory is sampled peak server RSS in MiB. The final column shows median client and server instructions combined, in millions. Each row gives the full wall time range to make slow trials visible.

| Job | Command | Distribution | Time (ms) | Range (ms) | RSS (MiB) | Instructions (M) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| musl | First | Stock | 1,927.39 | 1,892.39–1,959.18 | 344.1 | 41,728.1 |
| musl | First | Preview 7 | 524.92 | 513.00–552.23 | 592.5 | 10,181.3 |
| musl | First | Preview 7 control | 434.60 | 425.39–448.75 | 395.6 | 3,934.7 |
| musl | Unchanged | Stock | 76.44 | 72.16–535.40 | 366.0 | 1,510.5 |
| musl | Unchanged | Preview 7 | 16.09 | 14.59–868.47 | 596.6 | 103.7 |
| musl | Unchanged | Preview 7 control | 15.79 | 14.40–21.94 | 396.0 | 103.7 |
| glibc | First | Stock | 1,930.62 | 1,919.11–1,942.84 | 345.0 | 42,072.2 |
| glibc | First | Preview 7 | 520.06 | 501.02–532.88 | 517.8 | 10,354.2 |
| glibc | First | Preview 7 control | 434.32 | 429.46–447.39 | 310.1 | 3,943.5 |
| glibc | Unchanged | Stock | 79.24 | 75.37–84.56 | 363.3 | 1,579.2 |
| glibc | Unchanged | Preview 7 | 14.33 | 13.53–1,069.91 | 518.2 | 104.7 |
| glibc | Unchanged | Preview 7 control | 13.50 | 12.36–16.43 | 310.5 | 105.0 |

The glibc build was faster at the median than stock Bazel on both commands, but used 173 MiB more server memory on the first build. Unchanged rebuilds also had long outliers. The slowest took 1,070 ms with glibc and 868 ms with musl. Nine trials are too few to estimate how frequently these delays occur.

The control selects Bazel’s built-in evaluator with `--host_jvm_args=-Dtrufflestar.workspace=false` in the same native executable. In all other respects the Banda settings are the same.

## Method and raw measurements

Trials used fresh output bases and primed downloads. This C++ fixture also helped train the native image. The harness rotates the configurations and verifies daemon reuse. RSS samples every 10 ms can miss short peaks. Linux counts user instructions from counter attachment and can miss early startup. Both counters exclude compiler subprocesses. The [Apple silicon comparison](README.md) uses different instruction counters and hardware.

- [musl measurements and binary hashes](linux-x86_64-musl.json) from [run 52135531388](https://github.com/elide-dev/trufflestar/actions/runs/52135531388).
- [glibc measurements and binary hashes](linux-x86_64-glibc.json) from [run 52135530593](https://github.com/elide-dev/trufflestar/actions/runs/52135530593).

Use the [tagged harness](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.7/tools) and set `STOCK` and `P7` to absolute paths to the corresponding Linux x86-64 executables. Run separately for each package.

```sh
tools/bench-build --release --runs 9 --require-metrics \
  --stock "$STOCK" --native "$P7" --json release.json
tools/report-bench release.json
```

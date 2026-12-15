# Preview 3 measurements

The [glibc](glibc.csv) and [static musl](musl.csv) files contain all seven configurations measured in each Linux x86-64 run. Each row pairs the initial and unchanged builds for one trial. Each run used the same stock Bazel executable. The musl chart compares static Banda against standard stock Bazel.

## Workload

The target was `//app:hello`, a C++ executable linked to a small greeting library using `rules_cc` 0.2.17. The harness primed Bazel installations and downloads, checked JIT compilation outside the timer, then rotated configuration order across five trials. It ignored rc files, used four build jobs, disabled the disk cache and repository downloads, and checked the program output and absence of build actions on the unchanged run.

The charts pair `Native TruffleStar JIT` with `Stock` in each mode. The JIT configuration passed `--host_jvm_args=-Dtrufflestar.package=//app` to compile the selected BUILD file. The CSVs also include Banda with Bazel’s built-in evaluator and a daemon configuration with TruffleStar compilation disabled. The comparisons measure the complete distributions, so the time differences cannot be attributed to the JIT alone.

## Reading the data

- `cold_s` and `warm_s` give elapsed seconds for the first invocation with a fresh output base and the unchanged repeat. Filesystem caches were not flushed.
- The charts convert seconds to milliseconds and bytes to MiB. Speedups divide the stock median by the Banda median. Memory changes divide the Banda median by the stock median and subtract one. Ratios use unrounded values.
- `rss_bytes` columns give sampled peak resident memory during each invocation. Sampling normally occurs every 10 ms and can miss short peaks. The measurement covers the daemon server or the batch process. Compiler subprocesses and workers are excluded.
- Instruction counts cover user-space execution from attachment and can miss early startup. Separate client columns apply only to daemon mode.

## Binary identity

Both runs used Linux 6.8.0-147-generic on an AMD Ryzen Threadripper PRO 9965WX. The native SHA-256 values recorded by hwbench match the [published checksums](https://github.com/elide-dev/banda/releases/download/v9.3.3-trufflestar.3/SHA256SUMS).

| Executable | SHA-256 |
| --- | --- |
| Stock Bazel 9.3.3 | `24f30faa845410547a4fdeaa8d083e2eb9e95438b996ca76a0102ff8ef171334` |
| Banda glibc | `4a6bcf4f64c3e9135f16c4d00f362b16fd55eaed0d63a2733c1e3229fbe6f6a7` |
| Banda static musl | `93f7944a861d931490d91f5de6af9fe5632756e6aad9de919bb5ed7bb9be147d` |

The charts embed subsets of [Instrument Sans](fonts/OFL-InstrumentSans.txt), [Inter](fonts/OFL-Inter.txt), and [JetBrains Mono](fonts/OFL-JetBrainsMono.txt) under the SIL Open Font License.

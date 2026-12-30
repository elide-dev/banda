# Banda Preview 9 on ten upstream targets

[Full Linux report](linux-amd64-upstream.md) · [All 78 trials](linux-amd64-upstream.json) · [Run the suite](https://github.com/elide-dev/trufflestar/tree/b73ac5a57f804d6d5c27f7c338405d9e37628733/tools/upstream#run-locally)

Banda finished first in **88 of 90 paired timings** with the same compilers as stock Bazel 9.4.0. Across the ten targets, all 2,873 class files and 61 object files matched byte for byte.

| Phase | Faster with Banda | Range of per-target median speedups |
| --- | ---: | ---: |
| First build | 30 of 30 | 1.13–1.74× |
| Source edit | 28 of 30 | 1.02–2.17× |
| Unchanged | 30 of 30 | 2.76–6.39× |

Each trial measures all three phases. We paired the 30 stock trials with the 30 Banda trials by target and round. For each target we took the median of its three stock-to-Banda time ratios. The last column spans those ten medians. The other 18 trials add Elide workers and appear separately below. [Reproduce the counts and tables](verify.py) with `python3 -B verify.py` in this directory.

Peak server RSS rose on seven targets and hot RSS fell on all ten. Across target medians, peak RSS went from 524.6 to 710.2 MiB and hot RSS from 521.5 to 197.5 MiB.

## Java and Kotlin source edits

Median rebuild time in milliseconds after adding a comment to one source file. The last column adds [rules_elide](https://github.com/elide-dev/rules_elide/tree/091d8906e7869c6ebd4e8ebb7fa43405a929babf) with [Elide 1.7.0-rc.4](https://github.com/elide-dev/elide/releases/tag/v1.7.0-rc.4) and tuned compiler workers.

| Target | Stock Bazel | Banda | Banda + Elide |
| --- | ---: | ---: | ---: |
| Guice | 1,520.5 | 1,397.0 | 876.8 |
| Flogger | 299.3 | 234.4 | 143.5 |
| Flogger checks | 193.5 | 97.2 | 49.0 |
| Closure Compiler | 5,650.1 | 5,564.1 | 5,924.6 |
| Dagger · Hilt | 999.6 | 937.8 | 357.5 |
| TruffleCEL | 1,456.3 | 1,172.1 | 1,019.3 |

Elide compiled all six targets. The Java class bytes matched stock. For the three-source Dagger Hilt IR library, all 26 class names and public JVM signatures matched, but the bytes differed. Its Elide edit times ranged from 351 to 849 ms. Closure Compiler edits took longer with Elide in all three rounds.

## Server memory on those six targets

| Median across targets, MiB | Stock Bazel | Banda | Banda + Elide |
| --- | ---: | ---: | ---: |
| Peak RSS | 548.6 | 769.4 | 1,216.6 |
| Hot RSS | 539.3 | 201.4 | 225.8 |

Peak RSS is the highest server sample across all three builds in each trial. Sampling every 10 ms can miss short peaks. Hot RSS is a separate measurement after a confirmed garbage collection and 12 idle seconds. Both exclude clients, compiler workers and actions. Each target contributes its median of three trials.

## Method and verification

The [harness](https://github.com/elide-dev/trufflestar/tree/b73ac5a57f804d6d5c27f7c338405d9e37628733/tools/upstream#measurement-and-checks) timed local library builds on Linux x86-64 with four jobs. Three rounds rotated the order. Each trial started a fresh server after fetching dependencies. Remote cache performance and repository-wide tests are outside this comparison.

The [upstream comparison job](https://github.com/elide-dev/trufflestar/actions/runs/52184863897/job/161379398101) passed. The overall workflow failed when a [separate fixture job](https://github.com/elide-dev/trufflestar/actions/runs/52184863897/job/161378861769) reported `Expected compiled BUILD file`. That fixture [passed on replay](https://github.com/elide-dev/trufflestar/actions/runs/52188461837/job/161382298865) after a [harness fix](https://github.com/elide-dev/trufflestar/commit/2f04692a0ce2515bb3a34c8fefd3afca05488ced).

The JSON is the original `results.json` from [artifact 18009335881](https://github.com/elide-dev/trufflestar/actions/runs/52184863897/artifacts/18009335881). From this directory run `python3 -B verify.py` to check the sample digest, [release checksum](../../../releases/v9.4.0-trufflestar.9/SHA256SUMS), compiler routes, outputs, GC records and tables.

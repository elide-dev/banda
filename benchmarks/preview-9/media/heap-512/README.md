# TruffleCEL with a 512 MiB heap limit

[Raw measurements](results.json) · [Run the comparison](measure.py) · [TruffleCEL revision](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7)

<picture>
  <source media="(max-width: 565px) and (prefers-color-scheme: dark)" srcset="../heap-512-mobile-dark.png">
  <source media="(max-width: 565px)" srcset="../heap-512-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="../heap-512-dark.png">
  <img src="../heap-512.png" alt="With both heaps limited to 512 MiB, Banda’s median hot RSS was 135.2 MiB, 70.9% below stock Bazel’s 464.6 MiB.">
</picture>

| Server hot RSS (MiB) | Bazel 9.4.0 | Banda Preview 9 |
| --- | ---: | ---: |
| Run 1 | 464.59 | 136.66 |
| Run 2 | 446.88 | 135.22 |
| Run 3 | 465.48 | 134.56 |
| **Median** | **464.59** | **135.22** |

Each pair ran concurrently on macOS ARM64 with fresh workspaces, separate servers and `--host_jvm_args=-Xmx512m`. The limit applies to the Java heap. RSS covers the entire server process.

After an initial build of [the TruffleCEL probe](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.9/tools/heldout), each server ran 30 cycles. Each cycle rebuilt unchanged, changed a value in `BUILD.bazel` and rebuilt, then changed a string in `ts_probe.bzl` and rebuilt. The two servers produced identical output across all 91 builds in each pair.

The [measurement code](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/upstream/metrics.py#L39-L84) requests GC, checks that the collection count advances on the same server PID and samples RSS after 12 idle seconds. The percentage compares the medians of the three readings per server.

## Reproduce

Use Python 3.12 or newer and the two macOS ARM64 binaries identified by SHA-256 in [results.json](results.json). Run from this directory.

```sh
git clone --depth 1 --branch v9.4.0-trufflestar.9 https://github.com/elide-dev/trufflestar.git
curl -fsSL https://codeload.github.com/elide-dev/trufflecel/tar.gz/b2d861b04420fa6640a98fe9a3390358fb4d76a7 -o cel.tar.gz
python3 measure.py trufflestar cel.tar.gz /path/to/bazel-9.4.0 /path/to/banda > local.json
```

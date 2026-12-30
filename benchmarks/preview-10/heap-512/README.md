# TruffleCEL with a 512 MiB heap limit

[Raw measurements](results.json) · [Run the comparison](measure.py) · [TruffleCEL revision](https://github.com/elide-dev/trufflecel/tree/b2d861b04420fa6640a98fe9a3390358fb4d76a7)

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="heap-512-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="heap-512-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="heap-512-dark.svg">
  <img src="heap-512-light.svg" width="960" alt="With both servers limited to a 512 MiB heap, median hot RSS was 123.0 MiB with Banda and 431.7 MiB with Bazel 9.4.0, 71.5% lower, across three paired runs of the TruffleCEL edit loop on macOS ARM64.">
</picture>

| Server hot RSS (MiB) | Bazel 9.4.0 | Banda Preview 10 |
| --- | ---: | ---: |
| Run 1 | 449.53 | 122.41 |
| Run 2 | 430.34 | 123.28 |
| Run 3 | 431.70 | 123.05 |
| **Median** | **431.70** | **123.05** |

Each pair ran concurrently on macOS ARM64 with fresh workspaces, separate servers and `--host_jvm_args=-Xmx512m`. Both servers reported `536MB` for `bazel info max-heap-size`. The limit applies to the Java heap. RSS covers the entire server process. The [uncapped edit timings](../macos-arm64-edits.md) come from a separate run.

After an initial build of [the TruffleCEL probe](https://github.com/elide-dev/trufflestar/tree/v9.4.0-trufflestar.10/tools/heldout), each server ran 30 cycles. Each cycle rebuilt unchanged, changed a value in `BUILD.bazel` and rebuilt, then changed a string in `ts_probe.bzl` and rebuilt. The two servers produced identical output across all 91 builds in each pair.

The [measurement code](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.10/tools/upstream/metrics.py#L39-L84) requests GC, checks that the collection count advances on the same server PID and samples RSS after 12 idle seconds. The percentage compares the medians of the three readings per server.

## Reproduce

On macOS ARM64 with Python 3.12 or newer, run these commands from this directory. They download the two release binaries, check their SHA-256 digests against [results.json](results.json) and write a new report to a temporary directory.

```sh
(
set -e
here="$PWD"
cd "$(mktemp -d)"
echo "Working directory: $PWD"
git clone --depth 1 --branch v9.4.0-trufflestar.10 https://github.com/elide-dev/trufflestar.git
curl -fsSL https://codeload.github.com/elide-dev/trufflecel/tar.gz/b2d861b04420fa6640a98fe9a3390358fb4d76a7 -o cel.tar.gz
curl -fsSL https://releases.bazel.build/9.4.0/release/bazel-9.4.0-darwin-arm64 -o stock
curl -fsSL https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.10/bazel-9.4.0-trufflestar-native-darwin-arm64 -o banda
python3 - "$here/results.json" <<'PY' | shasum -a 256 -c -
import json, sys
with open(sys.argv[1]) as f:
    results = json.load(f)
for binary in ("stock", "banda"):
    print(results[binary]["sha256"], binary, sep="  ")
PY
chmod +x stock banda
python3 "$here/measure.py" trufflestar cel.tar.gz ./stock ./banda > local.json
echo "Results: $PWD/local.json"
)
```

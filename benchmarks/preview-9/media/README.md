# Banda Preview 9

[Install Banda](../../../README.md) · [Linux measurements](../ci/README.md) · [macOS measurements](../macos-arm64-edits.md)

<picture>
  <source media="(max-width: 565px) and (prefers-color-scheme: dark)" srcset="architecture-mobile-dark.png">
  <source media="(max-width: 565px)" srcset="architecture-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.png">
  <img src="architecture.png" alt="Banda runs in GraalVM Native Image with Shenandoah GC and native virtual threads. Bemo handles local TCP via Myna bindings. Netty and gRPC use TruffleData as the Protobuf Codec. Bazel’s Skyframe calls TruffleStar, the Starlark Engine.">
</picture>

## Local builds on Linux

Each dot compares the same target in the same round with the same compilers. The [raw timings](../ci/linux-amd64-upstream.json) include both edits where stock Bazel finished first.

<picture>
  <source media="(max-width: 565px) and (prefers-color-scheme: dark)" srcset="timings-mobile-dark.png">
  <source media="(max-width: 565px)" srcset="timings-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="timings-dark.png">
  <img src="timings.png" alt="Banda was faster in 88 of 90 paired Linux timings. Two source edits took longer. Each dot represents one paired measurement.">
</picture>

## Warm builds on Apple silicon

Each server handled 30 cycles of the same [TruffleCEL rule](../fixtures.md#local-macos-comparison).

<picture>
  <source media="(max-width: 565px) and (prefers-color-scheme: dark)" srcset="edits-mobile-dark.png">
  <source media="(max-width: 565px)" srcset="edits-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="edits-dark.png">
  <img src="edits.png" alt="Median wall time for unchanged builds, BUILD edits and loaded module edits on Apple silicon.">
</picture>

## Server memory

Hot RSS measures how much server memory stays resident between builds. The two collectors can run at different times, and the harness sets no common server memory limit. After the timed builds, we [requested GC on each server](https://github.com/elide-dev/trufflestar/blob/v9.4.0-trufflestar.9/tools/upstream/metrics.py#L39-L84), verified that the GC count rose on the same PID and measured RSS after 12 idle seconds.

Hot RSS fell on all ten Linux targets. [Peak RSS](../ci/README.md) rose on seven.

<picture>
  <source media="(max-width: 565px) and (prefers-color-scheme: dark)" srcset="memory-mobile-dark.png">
  <source media="(max-width: 565px)" srcset="memory-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="memory-dark.png">
  <img src="memory.png" alt="Across ten Linux targets, median hot server RSS was 197.5 MiB with Banda and 521.5 MiB with stock Bazel, a 62.1% reduction.">
</picture>

[TruffleCEL with a 512 MiB heap limit](heap-512) compares hot RSS on macOS with both servers set to `-Xmx512m`.

## Compiler workers

The [worker comparison](../ci/README.md#java-and-kotlin-source-edits) adds native compiler workers to Banda. Closure Compiler took longer. Hilt produced the same public signatures with different class file bytes.

<picture>
  <source media="(max-width: 565px) and (prefers-color-scheme: dark)" srcset="workers-mobile-dark.png">
  <source media="(max-width: 565px)" srcset="workers-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="workers-dark.png">
  <img src="workers.png" alt="Compiler workers improved median rebuilds on five targets. Closure Compiler took longer.">
</picture>

## TruffleCEL in Tern

The recording shows a Rhun install, a build and 100 tests running on BuildBuddy. At 1:33 a separate take shows all 100 results coming from the local cache. Both recordings run at the original speed.

https://github.com/user-attachments/assets/e7e8370b-c144-4ebb-9afe-8b6f78155aaf

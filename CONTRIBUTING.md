# Contributing to Banda

Use this repository for installation issues, distribution documentation and release measurements. The [TruffleStar repository](https://github.com/elide-dev/trufflestar) contains the native client, server integration and benchmark harness.

For a bug, include the exact version, OS and CPU architecture, installer, minimal reproduction and expected result. Compare against the matching stock Bazel release and, if possible, Banda with `--host_jvm_args=-Dtrufflestar.workspace=false` before the command. Remove credentials, private repository names and personal paths from logs.

For a documentation change, test the instructions from a clean directory. For benchmark changes, retain the raw samples, binary hashes, host details and reproduction command. Keep old results labeled by version.

Contributions of original work are offered under both [Apache-2.0](LICENSE-APACHE) and [MIT](LICENSE-MIT), so recipients can choose either. Preserve third-party notices.

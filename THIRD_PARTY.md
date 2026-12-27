# Third-party components

The [dual license](LICENSE) covers original Banda work. Binary distributions include Bazel, TruffleStar, runtime libraries and embedded tools with their own licenses.

For **Preview 9**, see [THIRD-PARTY-NOTICES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/THIRD-PARTY-NOTICES.txt) and [BAZEL-LICENSES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.9/BAZEL-LICENSES.txt). The executable also contains `rpc-notices.txt`. The [build sources](https://github.com/elide-dev/trufflestar/tree/b73ac5a57f804d6d5c27f7c338405d9e37628733) pin the dependencies. Verify the downloads against the [release checksums](releases/v9.4.0-trufflestar.9/SHA256SUMS). Preserve applicable notices when redistributing a release.

For **Preview 8**, see [THIRD-PARTY-NOTICES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.8/THIRD-PARTY-NOTICES.txt) and [BAZEL-LICENSES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.8/BAZEL-LICENSES.txt). The executable also contains `rpc-notices.txt`. The [build sources](https://github.com/elide-dev/trufflestar/tree/8e7f0bbd93dd297ade845e00b7bd4f7b6583d1f6) pin the dependencies. Verify the downloads against the [release checksums](releases/v9.4.0-trufflestar.8/SHA256SUMS). Preserve applicable notices when redistributing a release.

For Preview 7, see the [native release](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.7) and its separate [Rhun installer](https://github.com/elide-dev/banda/releases/tag/installer-v9.4.0-trufflestar.7).

For Preview 6, see the [Bazel license bundle](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.6/BAZEL-LICENSES.txt), the embedded `rpc-notices.txt` and the [build sources](https://github.com/elide-dev/trufflestar/tree/ede00814969d0bc7bb6f6c88475a15d42b11077a).

The [Preview 3](benchmarks/preview-3), [Preview 7](benchmarks/preview-7), [Preview 8](benchmarks/preview-8) and [Preview 9](benchmarks/preview-9) charts include fonts licensed under the SIL Open Font License 1.1. The original notices accompany [Instrument Sans](benchmarks/preview-3/fonts/OFL-InstrumentSans.txt), [Inter](benchmarks/preview-3/fonts/OFL-Inter.txt) and [JetBrains Mono](benchmarks/preview-3/fonts/OFL-JetBrainsMono.txt).

The [Preview 9 online installer](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.9) uses the [Rhun 0.12](https://github.com/elide-dev/rhun/tree/0.12) Cosmopolitan installer stage. Use `sh ./banda-install.exe --licenses` to inspect the stage’s embedded dependency notices. The selected native archive carries the release notices under `share/banda`.

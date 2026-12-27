# Third-party components

The [dual license](LICENSE) covers original Banda work. Binary distributions include Bazel, TruffleStar, runtime libraries and embedded tools with their own licenses.

For **Preview 7**, see [THIRD-PARTY-NOTICES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/THIRD-PARTY-NOTICES.txt) and [BAZEL-LICENSES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/BAZEL-LICENSES.txt). The executable also contains `rpc-notices.txt`. The [build sources](https://github.com/elide-dev/trufflestar/tree/8612e324fa4a6e86cd093b54d49914e4ee5e13c0) pin the dependencies. Verify the downloads against the [release checksums](releases/v9.4.0-trufflestar.7/SHA256SUMS). Preserve applicable notices when redistributing a release.

For Preview 6, see the [Bazel license bundle](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.6/BAZEL-LICENSES.txt), the embedded `rpc-notices.txt` and the [build sources](https://github.com/elide-dev/trufflestar/tree/ede00814969d0bc7bb6f6c88475a15d42b11077a).

The [Preview 3](benchmarks/preview-3) and [Preview 7](benchmarks/preview-7) charts include fonts licensed under the SIL Open Font License 1.1. The original notices accompany [Instrument Sans](benchmarks/preview-3/fonts/OFL-InstrumentSans.txt), [Inter](benchmarks/preview-3/fonts/OFL-Inter.txt) and [JetBrains Mono](benchmarks/preview-3/fonts/OFL-JetBrainsMono.txt).

The [online installer](https://github.com/elide-dev/banda/releases/tag/installer-v9.4.0-trufflestar.7) uses the [Rhun 0.12](https://github.com/elide-dev/rhun/tree/0.12) Cosmopolitan installer stage. Use `sh ./banda-install.exe --licenses` to inspect the stage’s embedded dependency notices. The selected native archive carries the release notices under `share/banda`.

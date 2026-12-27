# Release provenance

| Banda tag | TruffleStar source | Bazel base | Public checksums |
| --- | --- | --- | --- |
| [v9.4.0-trufflestar.6](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.6) | [ede0081](https://github.com/elide-dev/trufflestar/tree/ede00814969d0bc7bb6f6c88475a15d42b11077a) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.6/SHA256SUMS) |

Banda and TruffleStar use the same release tag in separate repositories. The Banda tag identifies the distribution documentation. The TruffleStar tag identifies the build sources.

## Check an individual download

From a trusted checkout of this repository, set `asset` to the file for your platform. This example downloads the Apple silicon binary into a fresh directory and checks it before running it. Linux users can substitute `linux-arm64`, `linux-x86_64` or `linux-x86_64-musl`.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.6
  asset=bazel-9.4.0-trufflestar-native-darwin-arm64
  sums="$PWD/releases/$tag/SHA256SUMS"
  cd "$(mktemp -d)"
  curl -fLsS "https://github.com/elide-dev/banda/releases/download/$tag/$asset" -o "$asset"
  awk -v name="$asset" '$2 == name' "$sums" | shasum -a 256 -c -
  chmod +x "$asset"
  "./$asset" --version
  pwd
)
```

The final line prints the download directory. A checksum confirms a match with the reviewed file. It does not provide a publisher signature.

## Prepare the next preview

The [Bazel version matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) is manual and disabled by default. The 7.x, 8.x and 10 RC entries track compatibility work. Keep installer examples on the verified release until each new version passes native qualification.

Check the [CPU targets](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#cpu-targets) for the candidate. Test the same AMD64 package with and without AVX-512. Record the hardware and binary digest alongside the measurements.

1. Record the source commit, Bazel version, GraalVM and LLVM releases, build flags and supported CPU targets. Use a new tag for changed artifacts.
2. Run the [native verification suite](https://github.com/elide-dev/trufflestar/tree/main/integration/native) on each target. Check the macOS pressure regression and Linux glibc and static builds separately.
3. Compare the final binaries against stock Bazel and the previous public release. Save the raw samples and report both latency and memory. Label candidate measurements until the published hashes match.
4. Review the dependency notices, SBOM and distribution terms for each build. Include applicable license files with the release. Keep debugging symbols and local build reports separate.
5. Generate `SHA256SUMS` over the public files only, verify the downloaded assets and commit the exact public manifest here. The optional Cloud workflow in TruffleStar uses a separate manifest.
6. Update the table, installer examples and benchmark links together. Smoke-test Bazelisk and mise using empty caches.

# Release provenance

| Banda tag | TruffleStar source | Bazel base | Public checksums |
| --- | --- | --- | --- |
| [v9.4.0-trufflestar.7](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.7) | [8612e32](https://github.com/elide-dev/trufflestar/tree/8612e324fa4a6e86cd093b54d49914e4ee5e13c0) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.7/SHA256SUMS) |
| [v9.4.0-trufflestar.6](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.6) | [ede0081](https://github.com/elide-dev/trufflestar/tree/ede00814969d0bc7bb6f6c88475a15d42b11077a) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.6/SHA256SUMS) |

Banda and TruffleStar use the same release tag in separate repositories. The Banda tag identifies the distribution documentation. The TruffleStar tag identifies the build sources.

Preview 7 ships four Banda executables, [THIRD-PARTY-NOTICES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/THIRD-PARTY-NOTICES.txt) and [BAZEL-LICENSES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.7/BAZEL-LICENSES.txt). The [VS Code extension](https://github.com/elide-dev/trufflestar/releases/download/v9.4.0-trufflestar.7/trufflestar-0.1.0.vsix) ships separately with TruffleStar. See the [Preview 7 benchmarks](../benchmarks/preview-7/README.md) for the Apple silicon comparison.

Projects pinned to Bazel 9.3.3 can use [Preview 5](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5).

## Check an individual download

From the root of a trusted checkout of this repository, set `asset` to the file for your platform. This example downloads the Apple silicon binary into a fresh directory and checks it before running it. Linux users can replace `darwin-arm64` with `linux-arm64`, `linux-x86_64` or `linux-x86_64-musl`.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.7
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

The executable should print `bazel 9.4.0-trufflestar.7`. The final line prints the download directory. A checksum confirms a match with the reviewed file. It does not provide a publisher signature.

## Verify the signed tag

The Preview 7 Git tag in this repository signs the distribution commit and includes the SHA-256 digest of Banda’s `SHA256SUMS`. With the release signing key already trusted, run these commands in the Banda checkout before using the manifest above.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.7
  git verify-tag "$tag"
  git show "${tag}:releases/$tag/SHA256SUMS" | cmp - "releases/$tag/SHA256SUMS"
  digest=$(shasum -a 256 "releases/$tag/SHA256SUMS" | cut -d' ' -f1)
  git for-each-ref --format='%(contents)' "refs/tags/$tag" | grep -Fx "SHA256SUMS digest $digest"
)
```

TruffleStar’s signed tag covers its own manifest, which also lists the VS Code extension and server software inventories. The two manifests have different digests. The four executable hashes match across both releases.

## Prepare the next preview

The [Bazel version matrix](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#bazel-version-qualification) is manual and disabled by default. The 7.x, 8.x and 10 RC entries track compatibility work. Keep installer examples on the verified release until each new version passes native qualification.

Check the [CPU targets](https://github.com/elide-dev/trufflestar/blob/main/integration/native/platforms/README.md#cpu-targets) for the candidate. Test the same AMD64 package with and without AVX-512. Record the hardware and binary digest alongside the measurements.

1. Record the source commit, Bazel version, GraalVM and LLVM releases, build flags and supported CPU targets. Use a new tag for changed artifacts.
2. Run the [native verification suite](https://github.com/elide-dev/trufflestar/tree/main/integration/native) on each target. Check the macOS pressure regression and Linux glibc and static builds separately.
3. Compare the final binaries against stock Bazel and the previous public release. Save the raw samples and report both latency and memory. Label candidate measurements until the published hashes match.
4. Review the dependency notices, SBOM and distribution terms for each build. Include applicable license files with the release. Keep debugging symbols and local build reports separate.
5. Generate `SHA256SUMS` over the public files only, verify the downloaded assets and commit the exact public manifest here. The optional Cloud workflow in TruffleStar uses a separate manifest.
6. [Package the signed Rhun installer](#build-and-publish-the-rhun-installer) and update the action. Refresh the table, installer examples and benchmark links together. Smoke-test Bazelisk, mise and Rhun using empty caches.

## Build and publish the Rhun installer

The [installer release](https://github.com/elide-dev/banda/releases/tag/installer-v9.4.0-trufflestar.7) has a separate signed tag. The original Bazelisk and mise downloads, tag and checksum manifest stay unchanged. [Rhun 0.12](https://github.com/elide-dev/rhun/releases/tag/0.12) produces one portable installer. The architecture-specific ZIPs contain the original executable as `bin/bazel` and the corresponding licenses under `share/banda`. No installer runs on subsequent Bazel commands.

After publishing the native release, use a trusted checkout with its signed tag, Python 3.11+, curl, GnuPG and a [Rhun-compatible primary signing key](https://github.com/elide-dev/rhun/blob/0.12/docs/guide.md#sign-a-release). Verify the expected native publisher fingerprint before building. Run from the Banda repository root on macOS or Linux. Use a fresh output directory outside the checkout.

```sh
tag=v9.4.0-trufflestar.7
out="$(mktemp -d)/publish"
git verify-tag "$tag"
python3 tools/installer.py --tag "$tag" --output "$out" \
  --signing-key "$(git config --get user.signingkey)"
(cd "$out" && shasum -a 256 -c SHA256SUMS)
sh "$out/banda-install.exe" --plan --json --no-path
```

The [packager](../tools/installer.py) checks the pinned Rhun builder, compares the release manifest with the signed Git tag and verifies every input. Use `--builder PATH` or `--payloads DIR` for local copies. It calls Rhun’s prepare, seal and verify commands and signs the prepared stage with GnuPG. Regenerating a signature can change the installer hash. Keep the exact verified output for publication.

1. Test the matching local ZIP with `--archive FILE --prefix NEW_DIRECTORY --no-path`. Verify the installed digest against the original release, the Bazel version and a real query. Test the packager with `python3 -B -m unittest discover -s tools`.
2. Commit `banda.rhun` and `SHA256SUMS` from the output under `releases/$tag/installer/`. Update the action version, tests and README pin together. Check the [action matrix](../.github/workflows/action.yml) covers every payload.
3. Sign the distribution commit as `installer-$tag` and push that tag. Create a draft prerelease with `gh release create "installer-$tag" --verify-tag --prerelease --latest=false --draft "$out"/*`. Compare all GitHub asset digests with the local files before publishing. Keep the native release as the default download.
4. Test a fresh online install, then push main and require the four action jobs to pass. Check `command -v bazel`, the action outputs, and the local target in each job. Use a new version for changed artifacts.

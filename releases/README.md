# Release provenance

| Banda tag | TruffleStar source | Bazel base | Public checksums |
| --- | --- | --- | --- |
| [v9.4.0-trufflestar.11](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.11) | [36b4674](https://github.com/elide-dev/trufflestar/tree/36b4674dec3432167fa0958b6b240fb87e85400a) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.11/SHA256SUMS) |
| [v9.4.0-trufflestar.10](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.10) | [3d95937](https://github.com/elide-dev/trufflestar/tree/3d9593756e01d326e2c6f8797d54cafc3a825d90) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.10/SHA256SUMS) |
| [v9.4.0-trufflestar.9](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.9) | [b73ac5a](https://github.com/elide-dev/trufflestar/tree/b73ac5a57f804d6d5c27f7c338405d9e37628733) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.9/SHA256SUMS) |
| [v9.4.0-trufflestar.8](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.8) | [8e7f0bb](https://github.com/elide-dev/trufflestar/tree/8e7f0bbd93dd297ade845e00b7bd4f7b6583d1f6) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.8/SHA256SUMS) |
| [v9.4.0-trufflestar.7](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.7) | [8612e32](https://github.com/elide-dev/trufflestar/tree/8612e324fa4a6e86cd093b54d49914e4ee5e13c0) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.7/SHA256SUMS) |
| [v9.4.0-trufflestar.6](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.6) | [ede0081](https://github.com/elide-dev/trufflestar/tree/ede00814969d0bc7bb6f6c88475a15d42b11077a) | [9.4.0](https://github.com/bazelbuild/bazel/tree/ae695b6c4615882b8eb53c87ee9f324028f11776) | [SHA256SUMS](v9.4.0-trufflestar.6/SHA256SUMS) |

Banda and TruffleStar use the same release tag in separate repositories. The Banda tag identifies the distribution, setup action and installation instructions. The TruffleStar tag identifies the build sources.

Preview 11 ships four Banda executables, the [signed Rhun installer](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/banda-install.exe), its four platform archives and license files including [THIRD-PARTY-NOTICES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/THIRD-PARTY-NOTICES.txt) and [BAZEL-LICENSES.txt](https://github.com/elide-dev/banda/releases/download/v9.4.0-trufflestar.11/BAZEL-LICENSES.txt). The [VS Code extension](https://github.com/elide-dev/trufflestar/releases/download/v9.4.0-trufflestar.11/trufflestar-0.1.2.vsix) ships separately with TruffleStar. See the [Preview 11 benchmarks](../benchmarks/preview-11/README.md) for Linux x86-64 and Apple silicon.

Projects pinned to Bazel 9.3.3 can use [Preview 5](https://github.com/elide-dev/banda/releases/tag/v9.3.3-trufflestar.5).

## Experimental offline bundle

[Cosmo Preview 11](https://github.com/elide-dev/banda/releases/tag/cosmo-v9.4.0-trufflestar.11) carries the three Preview 11 binaries for Apple silicon and glibc Linux. See the [checksums](cosmo-v9.4.0-trufflestar.11/SHA256SUMS) and [installation instructions](../docs/install.md#offline-bundle).

[Cosmo Preview 10](https://github.com/elide-dev/banda/releases/tag/cosmo-v9.4.0-trufflestar.10) carries the three Preview 10 binaries for Apple silicon and glibc Linux. See the [checksums](cosmo-v9.4.0-trufflestar.10/SHA256SUMS) and [installation instructions](../docs/install.md#offline-bundle).

[Cosmo Preview 9](https://github.com/elide-dev/banda/releases/tag/cosmo-v9.4.0-trufflestar.9) has its own signed tag and [manifest](cosmo-v9.4.0-trufflestar.9/SHA256SUMS). The [build](https://github.com/elide-dev/trufflestar/tree/6a1f0d727468473ef7a7c667ef8889879417f842/tools/banda/cosmo) wraps three original binaries in a Cosmopolitan launcher. [One CI bundle](https://github.com/elide-dev/trufflestar/actions/runs/52672513072) passed installation, digest and query checks on Apple silicon and glibc Linux ARM64 and x86-64.

From a trusted Banda checkout, with both release files downloaded into the current directory, run the following checks.

```sh
(
  set -eu
  tag=cosmo-v9.4.0-trufflestar.11
  git verify-tag "$tag"
  git show "${tag}:releases/$tag/SHA256SUMS" | shasum -a 256 -c -
)
```

See [offline installation](../docs/install.md#offline-bundle). The ordinary Preview 11 tag and manifest continue to cover the individual native downloads.

## Check an individual download

From the root of a trusted checkout of this repository, set `asset` to the file for your platform. This example downloads the Apple silicon binary into a fresh directory and checks it before running it. Linux users can replace `darwin-arm64` with `linux-arm64`, `linux-x86_64` or `linux-x86_64-musl`.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.11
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

The executable should print `bazel 9.4.0-trufflestar.11`. The final line prints the download directory. A checksum confirms a match with the reviewed file. It does not provide a publisher signature.

## Verify the signed tag

The Preview 11 Git tag in this repository signs the distribution commit and includes the SHA-256 digest of Banda’s `SHA256SUMS`. With the release signing key already trusted, run these commands in the Banda checkout before using the manifest above.

```sh
(
  set -eu
  tag=v9.4.0-trufflestar.11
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
5. Create the TruffleStar manifest over the native binaries, notices, software inventories and VS Code extension. Sign the source commit with an annotated tag that records the manifest digest. The separate Cloud workflow also uses this manifest.
6. [Package the Rhun installer](#build-and-publish-the-rhun-installer) and update the setup action. Check the version table, installer examples and benchmark links together.

## Build and publish the Rhun installer

Starting with Preview 8, **one signed Banda tag** covers the setup action, raw binaries, [Rhun 0.12](https://github.com/elide-dev/rhun/releases/tag/0.12) installer and platform archives. Each ZIP contains the corresponding executable as `bin/bazel` and notices under `share/banda`. Rhun runs at installation time. Bazelisk and mise still download the raw executable directly. [Preview 7](https://github.com/elide-dev/banda/releases/tag/installer-v9.4.0-trufflestar.7) used a separate installer tag.

Run from the Banda repository root on macOS or Linux with Python 3.11+, curl, GnuPG and a [Rhun-compatible primary key](https://github.com/elide-dev/rhun/blob/0.12/docs/guide.md#sign-a-release). Point `source` to a trusted TruffleStar checkout with the signed source tag and `payloads` to its staged release files. Verify the publisher’s key fingerprint before trusting the tag.

```sh
set -eu
tag=v9.4.0-trufflestar.11
source=../trufflestar
payloads="$source/dist/release"
out="$(mktemp -d)/publish"
git -C "$source" verify-tag "$tag"
python3 tools/installer.py --tag "$tag" --output "$out" \
  --source-repo "$source" --payloads "$payloads" \
  --signing-key "$(git config --get user.signingkey)"
(cd "$out" && shasum -a 256 -c SHA256SUMS)
sh "$out/banda-install.exe" --plan --json --no-path
```

The [packager](../tools/installer.py) compares the manifest against the signed tag, checks each input it uses and verifies the pinned Rhun builder. Omit `--payloads` to download assets from the corresponding release. Omit `--source-repo` to reproduce the inputs from an existing signed Banda release. Pass `--builder PATH` to use a local Rhun copy. Keep the exact output after signing. A new signature can change the installer digest.

1. Install the matching ZIP with `--archive FILE --prefix NEW_DIRECTORY --no-path`. Check the binary digest against the source manifest, run `bazel --version` and query a local target.
2. Commit `banda.rhun` and `SHA256SUMS` from the output under `releases/$tag/`. Update the version, action, docs and tests. Run `python3 -B -m unittest discover -s tools` and `python3 -I -B .github/test_install.py`.
3. Sign the Banda commit with `git tag -s "$tag" -m "Banda $tag" -m "SHA256SUMS digest $(shasum -a 256 "$out/SHA256SUMS" | cut -d' ' -f1)"`. Verify it as above and push the new tag.
4. Create a draft with `gh release create "$tag" --verify-tag --prerelease --latest=false --draft "$out"/*`. Check every remote attachment’s name, size and digest before publication. Verify public downloads again after publishing.
5. Test Bazelisk, mise and Rhun using empty caches. Push main and confirm that all four native targets install successfully in the [action test](../.github/workflows/action.yml). Then move the action’s major tag with `git tag -f -s v1 -m "Banda setup action v1" && git push -f origin v1` and rerun the test to check the external `elide-dev/banda@v1` reference. Use a new version for changed artifacts.

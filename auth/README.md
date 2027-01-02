# Keris device cache pilot

Build with `cargo build --locked --bin banda-device`. This is an opt-in WSL
client for an enrolled Engineering certificate. Keep the public issuer PEM
alongside the Keris profile. The certificate must match the TPM P-384 key.
Provision the wrapped ML-DSA-87 seed once using `provision DIR SUBJECT`
before operator approval. Use `check DIR SUBJECT` to verify the composite
proof locally. The PQ signature is computed in software after TPM unwrap.

For Komodo, from its workspace, with a verified GitHub numeric subject:

```sh
profile="$HOME/.config/keris/engineering-r3"
banda-device cache "$profile" "$subject" "$profile/engineering-r3.pem" \
  bazelisk --batch --ignore_all_rc_files build \
  --experimental_isolated_extension_usages --noremote_local_fallback \
  --remote_cache_compression --remote_upload_local_results \
  //src/dev/elide/kotlin/runtime:jvm_runtime_core_ExceptionValue
```

The helper starts a private Unix socket for the child build and closes it
on exit. Bazel uses plaintext HTTP/2 on that socket. Bemo uses TLS 1.3
with TPM client authentication to rbc.elide.dev. Proofs refresh during
long builds. Cache RPCs alone are enabled for the Komodo instance. Do not
combine the pilot with a separate cache credential, executor or downloader.

# Keris credentials for Banda

This opt-in credential helper is for testing against a Keris-enabled gateway.
It changes no installer defaults. Deploy the gateway policy before enabling this
profile. Keep all configuration in the user's home directory.

For enrollment-free reads, load a previously authorized SSH key in your existing
agent. Use absolute executable paths and its public key in
`~/.config/banda/keris.json`. For example

```json
{
  "keris": "/opt/bin/keris",
  "ssh_keygen": "/usr/bin/ssh-keygen",
  "subject": "github:123",
  "login": "example",
  "services": {
    "rbc.elide.dev": {"mode": "ssh", "key": "/home/example/.ssh/id_ed25519.pub"}
  }
}
```

Install the executable helper in a user-controlled directory. A personal bazelrc
can opt in for a project with an authorized cache instance.

```text
build:keris-read --credential_helper=rbc.elide.dev=/absolute/path/to/keris_helper.py
build:keris-read --remote_cache=grpcs://rbc.elide.dev
build:keris-read --remote_instance_name=PROJECT
build:keris-read --noremote_upload_local_results
build:keris-read --remote_executor=
```

Use this profile without other remote or BuildBuddy credentials. The gateway
enforces read permissions. The helper requests a five-minute token, returns a
four-minute cache expiry and only allows SSH for the cache authority.

For integration testing on macOS, a service entry can use `mode` of `device`,
`key` pointing to a Secure Enclave handle file and `certificate` pointing to
the corresponding public client certificate. This requires a TLS transport
presenting that same leaf. The helper supplies metadata only. It does not install
a TLS provider or enroll hardware. PIV and TPM 2.0 minting still need Keris CLI
providers. Never convert device keys to software key files.

## Embedding in Banda

The Rust library in [auth](../auth) pins the Keris crates for native integration.
It supplies service audiences, fresh nonces, SSH cache credentials and
certificate-bound device token inputs. Under WSL the library delegates P-384
signing to Keris through the Windows TPM. The embedder supplies an enrolled
handle and a protected ML-DSA-87 signer. No Keris CLI is needed by this library.
The published Bazel binary does not yet link it. The Python helper above is
an independent compatibility path.

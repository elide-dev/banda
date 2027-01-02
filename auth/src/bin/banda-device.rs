//! Prepare a local TPM-backed Keris identity or check both halves without transmitting a token.
#[cfg(target_os = "linux")]
mod cache;
#[cfg(target_os = "linux")]
fn main() -> Result<(), Box<dyn std::error::Error>> {
    use keris_core::{Algorithm, CompositePublicKey, KeyRole};
    use keris_minter::wsl::{TpmDevice, WrappedDeviceKey};
    use keris_verifier::{ClientCertificate, Context, DeviceToken, PinnedKey};
    use rustls_pki_types::{CertificateDer, pem::PemObject};
    use std::{
        env, fs,
        io::Write,
        os::unix::fs::OpenOptionsExt,
        time::{SystemTime, UNIX_EPOCH},
    };
    let mut args = env::args().skip(1);
    let op = args.next().ok_or("expect provision, check or cache")?;
    let folder = std::path::PathBuf::from(args.next().ok_or("expect device directory")?);
    let sub = args.next().ok_or("expect github subject")?.parse()?;
    if op != "cache" && (args.next().is_some() || !matches!(op.as_str(), "provision" | "check")) {
        return Err("invalid arguments".into());
    }
    let handle = u128::from_str_radix(fs::read_to_string(folder.join("handle"))?.trim(), 16)?;
    let cert = CertificateDer::from_pem_file(folder.join("device.pem"))?;
    let peer = ClientCertificate::from_der(&cert)?;
    let dev = TpmDevice::restore(handle, peer.public_key().clone());
    let state = folder.join("device.ml-dsa");
    let jwk = folder.join("device.jwk");
    if op == "provision" {
        if state.try_exists()? || jwk.try_exists()? {
            return Err("already provisioned".into());
        }
        let mut file = fs::OpenOptions::new()
            .write(true)
            .create_new(true)
            .mode(0o600)
            .open(&state)?;
        let wrapped = WrappedDeviceKey::create(handle)?;
        file.write_all(wrapped.wrapped())?;
        file.sync_all()?;
        let key = CompositePublicKey::new(
            Algorithm::Es384MlDsa87,
            dev.public_key().clone(),
            wrapped.public_key().clone(),
        )?;
        fs::OpenOptions::new()
            .create_new(true)
            .mode(0o600)
            .write(true)
            .open(&jwk)?
            .write_all(key.to_json().as_bytes())?;
    }
    let key = CompositePublicKey::from_json(&fs::read(jwk)?)?;
    let blob = fs::read(state)?
        .try_into()
        .map_err(|_| "invalid wrapped key")?;
    let wrapped = WrappedDeviceKey::restore(handle, blob, key.pq().clone());
    let mint = || -> Result<String, Box<dyn std::error::Error>> {
        let now = SystemTime::now().duration_since(UNIX_EPOCH)?.as_secs();
        let input = banda_keris::device_input(
            "rbc.elide.dev",
            sub,
            now,
            &cert,
            &key,
            banda_keris::Hardware::Tpm2,
        )?;
        let ec = dev.sign_device(&input)?;
        let pq = wrapped.sign_device(&input)?;
        let token = input.finish(&ec, &pq)?;
        let pin = PinnedKey {
            key: &key,
            sub,
            expires_at: now + 301,
            revoked: false,
        };
        let ctx = Context::new(now, "https://rbc.elide.dev").with_client_certificate(&peer);
        DeviceToken::parse(&token)?
            .verify(&pin, &ctx)?
            .into_reusable()
            .map_err(|_| "expected reusable device token")?;
        Ok(token)
    };
    let token = mint()?;
    if op == "cache" {
        let ca = args.next().ok_or("missing Engineering CA PEM")?;
        cache::run(
            cert.clone(),
            handle,
            std::path::Path::new(&ca),
            token,
            || mint().map_err(|e| std::io::Error::other(e.to_string())),
            args.collect(),
        )
        .map_err(|e| e.to_string())?;
        return Ok(());
    }
    println!(
        "Verified {} bytes of certificate-bound Keris metadata for {}",
        token.len() + 7,
        key.kid(KeyRole::Device)
    );
    Ok(())
}
#[cfg(not(target_os = "linux"))]
fn main() {
    eprintln!("WSL required");
    std::process::exit(1);
}

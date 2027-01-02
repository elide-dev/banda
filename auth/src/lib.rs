//! Keris credentials for embedding into Banda. No CLI or helper process for token assembly.
//! The caller supplies current enrollment state and the leaf used by its connection.

use keris_core::{Algorithm, CompositePublicKey, KeyRole, Subject};
use keris_minter::{DeviceTokenBuilder, Jti, SshSigner, SshTokenBuilder, UnsignedCompositeToken};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

fn nonce() -> Result<Jti> {
    let mut bytes = [0; 16];
    getrandom::fill(&mut bytes).map_err(std::io::Error::other)?;
    Ok(Jti::from_random_bytes(&bytes)?)
}

/// SSH is scoped to the cache even when the same account has other grants.
pub fn cache_read(sub: Subject, login: &str, now: u64, signer: &dyn SshSigner) -> Result<String> {
    Ok(
        SshTokenBuilder::new(sub, login, "https://rbc.elide.dev", now, nonce()?)
            .lifetime(300)
            .build(&signer.public_key())?
            .sign_with(signer)?,
    )
}

/// Exact service audience. Never forward a credential to a redirect or an alias.
pub fn audience(host: &str) -> Result<&'static str> {
    match host {
        "rbc.elide.dev" => Ok("https://rbc.elide.dev"),
        "rbe.elide.dev" => Ok("https://rbe.elide.dev"),
        "bes.elide.dev" => Ok("https://bes.elide.dev"),
        "rdl.elide.dev" => Ok("https://rdl.elide.dev"),
        _ => Err("unknown Elide service".into()),
    }
}

#[derive(Clone, Copy)]
pub enum Hardware {
    Piv,
    Tpm2,
    AppleSecureEnclave,
}

pub fn device_input(
    host: &str,
    sub: Subject,
    now: u64,
    peer_der: &[u8],
    key: &CompositePublicKey,
    hardware: Hardware,
) -> Result<UnsignedCompositeToken> {
    let alg = match hardware {
        Hardware::Piv | Hardware::Tpm2 => Algorithm::Es384MlDsa87,
        Hardware::AppleSecureEnclave => Algorithm::Es256MlDsa87,
    };
    if key.alg() != alg || peer_der.is_empty() {
        return Err("incompatible device profile".into());
    }
    Ok(DeviceTokenBuilder::new(sub, audience(host)?, now, nonce()?)
        .lifetime(300)
        .mtls_bound(peer_der)
        .build(alg, key.kid(KeyRole::Device))?)
}

/// Use the Windows TPM with an enrolled handle and a separate ML-DSA provider.
/// The latter receives the same JWS bytes and the required Keris context.
#[cfg(target_os = "linux")]
pub fn wsl_token(
    input: UnsignedCompositeToken,
    handle: u128,
    key: &CompositePublicKey,
    sign_pq: impl FnOnce(&[u8], &[u8]) -> Result<Vec<u8>>,
) -> Result<String> {
    if input.kid() != &key.kid(KeyRole::Device) {
        return Err("wrong enrollment".into());
    }
    let device = keris_minter::wsl::TpmDevice::restore(handle, key.ec().clone());
    let classical = device.sign_device(&input)?;
    let pq = sign_pq(input.signing_input(), input.ml_dsa_context())?;
    Ok(input.finish(&classical, &pq)?)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn scopes() {
        for service in ["rbc", "rbe", "rdl", "bes"] {
            let host = format!("{service}.elide.dev");
            assert_eq!(audience(&host).unwrap(), format!("https://{host}"));
        }
        for host in [
            "rbc.elide.dev.evil",
            "elide.dev",
            "example.com",
            "rbe.elide.dev:80",
        ] {
            assert!(audience(host).is_err());
        }
        assert_ne!(nonce().unwrap(), nonce().unwrap());
    }

    #[test]
    fn hardware_profiles_and_binding() {
        use keris_core::{Curve, EcPublicJwk, MlDsa87PublicJwk};
        for (curve, size, alg) in [
            (Curve::P384, 48, Algorithm::Es384MlDsa87),
            (Curve::P256, 32, Algorithm::Es256MlDsa87),
        ] {
            let key = CompositePublicKey::new(
                alg,
                EcPublicJwk::new(curve, &vec![1; size], &vec![2; size]).unwrap(),
                MlDsa87PublicJwk::new(&[3; 2592]).unwrap(),
            )
            .unwrap();
            for hardware in [Hardware::Piv, Hardware::Tpm2, Hardware::AppleSecureEnclave] {
                let make = |der: &[u8]| {
                    device_input(
                        "rbc.elide.dev",
                        "github:123".parse().unwrap(),
                        123,
                        der,
                        &key,
                        hardware,
                    )
                };
                assert!(make(&[]).is_err());
                assert_eq!(
                    make(&[42]).is_ok(),
                    matches!(hardware, Hardware::AppleSecureEnclave) == (curve == Curve::P256)
                );
            }
        }
    }
}

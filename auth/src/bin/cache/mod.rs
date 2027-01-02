use base64ct::{Base64, Encoding};
use bemo::tls::{
    device::{Device, DeviceClient},
    engine::{Engine, Handshake, Input, Status},
};
use hyper::{
    Request,
    body::Incoming,
    header::{AUTHORIZATION, HeaderValue},
    service::service_fn,
};
use hyper_util::rt::{TokioExecutor, TokioIo};
use rustls::{
    SignatureAlgorithm, SignatureScheme,
    sign::{CertifiedKey, Signer, SigningKey},
};
use rustls_pki_types::{CertificateDer, SubjectPublicKeyInfoDer, pem::PemObject};
use std::{
    io::{self, Write},
    path::Path,
    process::{Command, Stdio},
    sync::Arc,
};
use tokio::{
    io::{AsyncReadExt, AsyncWriteExt},
    net::{TcpStream, UnixListener, UnixStream},
};
type Error = Box<dyn std::error::Error + Send + Sync>;
const HOST: &str = "rbc.elide.dev";
const SCHEME: SignatureScheme = SignatureScheme::ECDSA_NISTP384_SHA384;
#[derive(Clone)]
struct Key(u128, Vec<u8>);
impl std::fmt::Debug for Key {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("Windows TPM")
    }
}
impl SigningKey for Key {
    fn algorithm(&self) -> SignatureAlgorithm {
        SignatureAlgorithm::ECDSA
    }
    fn public_key(&self) -> Option<SubjectPublicKeyInfoDer<'_>> {
        Some(self.1.as_slice().into())
    }
    fn choose_scheme(&self, offered: &[SignatureScheme]) -> Option<Box<dyn Signer>> {
        offered
            .contains(&SCHEME)
            .then(|| Box::new(self.clone()) as Box<dyn Signer>)
    }
}
impl Signer for Key {
    fn scheme(&self) -> SignatureScheme {
        SCHEME
    }
    fn sign(&self, msg: &[u8]) -> Result<Vec<u8>, rustls::Error> {
        self.sign_tls(msg)
            .map_err(|_| rustls::Error::General("TPM TLS signature failed".into()))
    }
}
impl Key {
    fn sign_tls(&self, msg: &[u8]) -> Result<Vec<u8>, Error> {
        let mut p = Command::new("/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe")
            .env_clear()
            .env("PATH", "/usr/bin:/bin")
            .args([
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                include_str!("tls.ps1"),
            ])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::null())
            .spawn()?;
        writeln!(
            p.stdin.take().ok_or("pipe")?,
            "{:032x}\n{}",
            self.0,
            Base64::encode_string(msg)
        )?;
        let out = p.wait_with_output()?;
        if !out.status.success() {
            return Err("TPM refused TLS proof".into());
        }
        let raw = Base64::decode_vec(std::str::from_utf8(&out.stdout)?.trim())
            .map_err(|_| "bad signature")?;
        Ok(p384::ecdsa::Signature::from_slice(&raw)?
            .to_der()
            .as_bytes()
            .to_vec())
    }
}

// Bemo owns TLS. Only authenticated HTTP/2 plaintext reaches Hyper.
async fn pump(mut engine: Engine, mut pipe: tokio::io::DuplexStream) -> Result<(), Error> {
    let mut tcp = TcpStream::connect((HOST, 443)).await?;
    tcp.set_nodelay(true)?;
    engine.begin()?;
    let mut wire = vec![0; 131072];
    let mut out = vec![0; 131072];
    let mut data = vec![0; 65536];
    let mut n = 0;
    loop {
        if let Some(e) = engine.failure() {
            return Err(io::Error::other(e.to_owned()).into());
        }
        if engine.handshake_status() == Handshake::NeedWrap {
            let r = engine.wrap(&[], &mut out)?;
            if r.produced == 0 {
                return Err("TLS handshake stalled".into());
            }
            tcp.write_all(&out[..r.produced]).await?;
            continue;
        }
        if !engine.is_handshaking() && engine.alpn_protocol() != Some(b"h2") {
            return Err("no h2".into());
        }
        if n > 0 {
            let r = engine.unwrap(Input::Mutable(&mut wire[..n]), &mut out)?;
            if r.status == Status::Closed {
                return Ok(());
            }
            if r.produced > 0 {
                pipe.write_all(&out[..r.produced]).await?;
            }
            if r.consumed + r.produced > 0 {
                wire.copy_within(r.consumed..n, 0);
                n -= r.consumed;
                continue;
            }
        }
        tokio::select! {
         read=tcp.read(&mut wire[n..])=>{let k=read?;if k==0{return Ok(())} n+=k;}
         read=pipe.read(&mut data),if !engine.is_handshaking()=>{
          let k=read?;if k==0{return Ok(())}
          let mut pos=0;
          while pos<k{
           let r=engine.wrap(&data[pos..k],&mut out)?;
           if r.produced==0{return Err("TLS output stalled".into())}
           tcp.write_all(&out[..r.produced]).await?;
           pos+=r.consumed;
          }
         }
        }
    }
}

async fn serve(
    stream: UnixStream,
    engine: Engine,
    token: tokio::sync::watch::Receiver<HeaderValue>,
) -> Result<(), Error> {
    let (io, pipe) = tokio::io::duplex(256 * 1024);
    tokio::spawn(async move {
        if let Err(e) = pump(engine, pipe).await {
            eprintln!("Bemo: {e}")
        }
    });
    let (tx, conn) = hyper::client::conn::http2::handshake::<_, _, Incoming>(
        TokioExecutor::new(),
        TokioIo::new(io),
    )
    .await?;
    tokio::spawn(conn);
    let service = service_fn(move |mut req: Request<Incoming>| {
        let mut tx = tx.clone();
        let token = token.borrow().clone();
        async move {
            if req.method() != hyper::Method::POST
                || req.uri().query().is_some()
                || req.headers().contains_key("x-buildbuddy-api-key")
                || req.headers().contains_key(AUTHORIZATION)
            {
                return Err(io::Error::other("unexpected cache credentials or method"));
            }
            *req.uri_mut() = format!("https://{HOST}{}", req.uri().path())
                .parse()
                .map_err(io::Error::other)?;
            req.headers_mut().remove("host");
            req.headers_mut().insert(AUTHORIZATION, token);
            tx.send_request(req).await.map_err(|e| {
                eprintln!("Cache upstream: {e}");
                io::Error::other(e)
            })
        }
    });
    hyper::server::conn::http2::Builder::new(TokioExecutor::new())
        .serve_connection(TokioIo::new(stream), service)
        .await?;
    Ok(())
}

pub fn run(
    cert: CertificateDer<'static>,
    handle: u128,
    ca: &Path,
    token: String,
    mint: impl Fn() -> io::Result<String>,
    args: Vec<String>,
) -> Result<(), Error> {
    let spki = x509_parser::parse_x509_certificate(&cert)?
        .1
        .public_key()
        .raw
        .to_vec();
    let chain = CertifiedKey::new(
        vec![cert, CertificateDer::from_pem_file(ca)?],
        Arc::new(Key(handle, spki)),
    );
    let roots = rustls::RootCertStore::from_iter(webpki_roots::TLS_SERVER_ROOTS.iter().cloned());
    let client = DeviceClient::new(HOST, roots, chain, Device::Tpm2)?;
    fn bearer(token: String) -> Result<HeaderValue, Error> {
        let mut value = HeaderValue::from_str(&format!("Bearer {token}"))?;
        value.set_sensitive(true);
        Ok(value)
    }
    let (renew, value) = tokio::sync::watch::channel(bearer(token)?);
    let dir = tempfile::Builder::new()
        .prefix("banda-")
        .tempdir_in("/tmp")?;
    use std::os::unix::fs::PermissionsExt;
    std::fs::set_permissions(dir.path(), std::fs::Permissions::from_mode(0o700))?;
    let path = dir.path().join("cache.sock");
    let (program, argv) = args.split_first().ok_or("missing Bazel command")?;
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(3)
        .enable_all()
        .build()?;
    runtime.block_on(async {
        let listener=UnixListener::bind(&path)?;
        let mut child=tokio::process::Command::new(program)
            .args(argv)
            .env_remove("BUILDBUDDY_API_KEY")
            .arg(format!("--remote_proxy=unix:{}",path.display()))
            .args(["--remote_cache=grpc://localhost","--remote_executor=",
                   "--noremote_cache_async","--remote_instance_name=elide-dev/komodo/rin20261007"])
            .kill_on_drop(true).spawn()?;
        let mut refresh=tokio::time::interval(std::time::Duration::from_secs(220));
        refresh.tick().await;
        loop {
            tokio::select! {
                _ = refresh.tick() => {
                    renew.send_replace(bearer(mint()?)?);
                },
                res = child.wait() => {
                    return if res?.success() { Ok(()) } else { Err::<(),Error>("Bazel failed".into()) };
                },
                accepted = listener.accept() => {
                    let (stream, _) = accepted?;
                    let engine = client.connect()?;
                    let token = value.clone();
                    tokio::spawn(async move {
                        if let Err(e) = serve(stream, engine, token).await {
                            eprintln!("Cache session: {e}");
                        }
                    });
                }
            }
        }
    })
}

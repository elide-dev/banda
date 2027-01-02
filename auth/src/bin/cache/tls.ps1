$ErrorActionPreference = 'Stop'
$handle = [Console]::ReadLine()
if ($handle -cnotmatch '^[a-f0-9]{32}$') { throw 'Invalid device' }
$inputBytes = [Convert]::FromBase64String([Console]::ReadLine())
$prefix = (' ' * 64) + 'TLS 1.3, client CertificateVerify' + [char]0
if (($inputBytes.Length -notin ($prefix.Length+32),($prefix.Length+48)) -or
    [Text.Encoding]::ASCII.GetString($inputBytes,0,$prefix.Length) -cne $prefix) { throw 'Expected TLS 1.3 client proof' }
$provider = [Security.Cryptography.CngProvider]::new('Microsoft Platform Crypto Provider')
$key = [Security.Cryptography.CngKey]::Open("Keris.Device.$handle",$provider)
try {
 if ($key.ExportPolicy -ne 0 -or $key.KeySize -ne 384 -or $key.KeyUsage -ne [Security.Cryptography.CngKeyUsages]::Signing) {throw 'Wrong key policy'}
 $signer = [Security.Cryptography.ECDsaCng]::new($key)
 [Console]::WriteLine([Convert]::ToBase64String($signer.SignData($inputBytes,[Security.Cryptography.HashAlgorithmName]::SHA384)))
} finally { if($signer){$signer.Dispose()}; $key.Dispose() }

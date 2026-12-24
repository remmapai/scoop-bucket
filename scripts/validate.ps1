#Requires -Version 5.1
<#
.SYNOPSIS
  Validate every Scoop manifest in bucket/: JSON syntax, official Scoop schema, URL reachability, SHA256 hash.
#>
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$manifests = Get-ChildItem -Path (Join-Path $root 'bucket') -Filter '*.json' | Sort-Object Name
if ($manifests.Count -eq 0) { Write-Error 'no manifests found in bucket/'; exit 1 }

$schemaPath = Join-Path ([System.IO.Path]::GetTempPath()) 'scoop-schema.json'
Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/ScoopInstaller/Scoop/master/schema.json' -OutFile $schemaPath

$failures = 0
foreach ($m in $manifests) {
    $raw = Get-Content -LiteralPath $m.FullName -Raw
    try { $json = $raw | ConvertFrom-Json } catch { Write-Host "FAIL $($m.Name): invalid JSON: $($_.Exception.Message)"; $failures++; continue }

    $schemaOk = $true
    try {
        if ($PSVersionTable.PSVersion.Major -ge 6) {
            $schemaOk = Test-Json -Json $raw -SchemaFile $schemaPath -ErrorAction Stop
        } else {
            $schemaOk = Test-Json -Json $raw -SchemaFile $schemaPath -ErrorAction Stop
        }
    } catch { $schemaOk = $false; Write-Host "FAIL $($m.Name): schema: $($_.Exception.Message)" }
    if (-not $schemaOk) { $failures++; continue }

    foreach ($field in 'version', 'description', 'homepage', 'license', 'url', 'hash') {
        if (-not $json.$field) { Write-Host "FAIL $($m.Name): missing $field"; $failures++ }
    }
    if ($json.license -ne 'MIT') { Write-Host "FAIL $($m.Name): license is not MIT"; $failures++ }

    $tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("scoop-" + $m.BaseName + ".download")
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $json.url -OutFile $tmp -UserAgent 'remmap-scoop-bucket-ci'
    } catch { Write-Host "FAIL $($m.Name): download error: $($_.Exception.Message)"; $failures++; continue }
    $digest = (Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash.ToLowerInvariant()
    $size = (Get-Item -LiteralPath $tmp).Length
    Remove-Item -LiteralPath $tmp -Force
    $expected = ($json.hash -replace '^sha256:', '').ToLowerInvariant()
    if ($digest -eq $expected) {
        Write-Host "OK   $($m.Name): schema valid, $size bytes, sha256 $digest"
    } else {
        Write-Host "FAIL $($m.Name): sha256 mismatch (expected $expected, got $digest)"
        $failures++
    }
}
if ($failures -gt 0) { exit 1 }
Write-Host "All $($manifests.Count) manifests valid."

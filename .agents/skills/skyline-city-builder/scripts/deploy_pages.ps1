<#
.SYNOPSIS
  Safe production bundler & Cloudflare Pages deployer for Skyline 3D multi-city site.
  Automatically excludes >24MB raw local GLBs and verifies direct HTTP 200 OK (no 308 redirect).
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .agents/skills/skyline-city-builder/scripts/deploy_pages.ps1 -Slug otaru
#>
param(
  [string]$Slug = "",
  [string]$ProjectName = "shanghai-lujiazui-3d",
  [string]$Domain = "https://shanghai.kunkun1023.xyz"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..\..\..")
$WebRoot  = Join-Path $RepoRoot "web_viewer"
$StageDir = Join-Path $env:TEMP "skyline_cf_dist"

if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
Copy-Item $WebRoot $StageDir -Recurse -Force

# Exclude oversized local raw meshes & dev helper scripts
Remove-Item (Join-Path $StageDir "lujiazui_1to1.glb") -ErrorAction SilentlyContinue
Remove-Item (Join-Path $StageDir "serve_viewer.py") -ErrorAction SilentlyContinue
Remove-Item (Join-Path $StageDir "start_viewer.bat") -ErrorAction SilentlyContinue

$oversize = Get-ChildItem $StageDir -Recurse -File | Where-Object { $_.Length -gt 24MB }
if ($oversize.Count -gt 0) {
  Write-Error ("Aborting deploy: found files > 24MB: " + (($oversize | Select-Object -ExpandProperty Name) -join ", "))
  exit 1
}

$totalMB = [math]::Round(((Get-ChildItem $StageDir -Recurse -File | Measure-Object Length -Sum).Sum / 1MB), 2)
Write-Host "Staged clean bundle ($totalMB MB, 0 oversized files). Deploying to Cloudflare Pages..."

Push-Location $RepoRoot
try {
  npx wrangler pages deploy "$StageDir" --project-name="$ProjectName" --branch=main --commit-dirty=true
} finally {
  Pop-Location
}

# Verify direct HTTP 200 OK (zero 308 redirects)
$checkUrls = @(
  "$Domain/",
  "$Domain/tokyo",
  "$Domain/skyline_portal.js",
  "$Domain/audio/bgm_cathy_sax.mp3"
)
if ($Slug -ne "") {
  $cleanSlug = $Slug.Trim("/")
  $checkUrls += "$Domain/$cleanSlug"
  $checkUrls += "$Domain/$cleanSlug?from=shanghai&lang=en"
}

Write-Host "`nVerifying live endpoints (MaximumRedirection=0)..."
foreach ($u in $checkUrls) {
  $r = Invoke-WebRequest -Uri $u -Method Head -MaximumRedirection 0 -UseBasicParsing -TimeoutSec 15
  Write-Host ("OK " + $r.StatusCode + "  " + $u)
}

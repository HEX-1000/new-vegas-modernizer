# Extract each downloaded archive into its own empty staging folder (outside MO2).
$ErrorActionPreference = "Stop"
$z = "C:\Program Files\7-Zip\7z.exe"
$stage = "D:\Modding\FNV\_staging"
New-Item -ItemType Directory -Force $stage | Out-Null
$skip = @("VNV Pre-Generated Objects LOD*", "*- TTW-*", "PipBoyOn Node Fixes TTW*")
$sources = @()
$sources += Get-ChildItem "D:\Modding\FNV\MO2\downloads" -File | Where-Object { $_.Extension -in ".7z", ".zip", ".rar" }
$sources += Get-ChildItem "D:\Modding\FNV\_downloads\manual" -File | Where-Object { $_.Extension -in ".7z", ".zip", ".rar" }
$sources += Get-ChildItem "D:\Modding\FNV\_downloads\github" -File -Filter *.7z
foreach ($f in $sources) {
    $bad = $false; foreach ($s in $skip) { if ($f.Name -like $s) { $bad = $true } }
    if ($bad) { "SKIP  $($f.Name)"; continue }
    $out = Join-Path $stage $f.BaseName
    if (Test-Path $out) { "HAVE  $($f.Name)"; continue }
    New-Item -ItemType Directory $out | Out-Null
    & $z x $f.FullName "-o$out" -y -bso0 -bsp0
    if ($LASTEXITCODE -ne 0) { "FAIL  $($f.Name) exit $LASTEXITCODE" } else { "OK    $($f.Name)" }
}
"DONE"

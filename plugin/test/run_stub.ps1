# Runs the stub test's three parts at the same time (test_stub.cpp, ReadPart), each in a folder of its own beside
# build\stub, and prints their output one after the other. Exit code 0 only when every part passed. Called by
# plugin\build.cmd; -Build names another build folder that holds NVCombat.dll and stub\test_stub.exe.
param([string]$Build = (Join-Path $PSScriptRoot '..\build'))
$ErrorActionPreference = 'Stop'
$Build = (Resolve-Path $Build).Path
$runs = foreach ($part in 'core', 'rivals', 'tactics') {
	$dir = Join-Path $Build "stub_$part"
	New-Item -ItemType Directory -Force $dir | Out-Null
	Copy-Item (Join-Path $Build 'stub\test_stub.exe'), (Join-Path $Build 'stub\test_stub_body.dll') $dir -Force
	$env:NVC_STUB_PART = $part
	$out = Join-Path $dir 'out.txt'
	$p = Start-Process (Join-Path $dir 'test_stub.exe') -WorkingDirectory (Split-Path $Build) -NoNewWindow -PassThru `
		-RedirectStandardOutput $out
	$null = $p.Handle   # without it the exit code is lost
	# high since version 20: the test paces its frames by the clock
	try { $p.PriorityClass = 'High' } catch { Write-Host "the part $part runs at normal priority: $_" }
	[pscustomobject]@{ Part = $part; Process = $p; Out = $out }
}
$env:NVC_STUB_PART = $null
$bad = 0
foreach ($r in $runs) {
	$r.Process.WaitForExit()
	Write-Host "-- the part $($r.Part)"
	Get-Content $r.Out | Write-Host
	$last = Get-Content $r.Out -Tail 1
	if ($r.Process.ExitCode -ne 0 -or $last -ne 'STUB TEST PASSED') {
		Write-Host "the part $($r.Part) did not pass (exit code $($r.Process.ExitCode))"
		$bad++
	}
}
if ($bad) { Write-Host 'STUB TEST FAILED'; exit 1 }
Write-Host 'STUB TEST PASSED: all three parts'
exit 0

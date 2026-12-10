# Final pass, Part A item 7 and Part B step 6: version 37's host test and stub test, built in a scratch folder,
# the stub test run on the INSTALLED NVCombat.dll (copied beside the stub's folder; test_stub.cpp loads
# ..\NVCombat.dll). No DLL is built and nothing is installed. Expected: "ALL TESTS PASSED" and "STUB TEST PASSED",
# and the installed DLL's SHA-256 starting 6A05D62293321923.
#   powershell -NoProfile -File tools\final_unit_tests.ps1 -Scratch <empty folder>
param([Parameter(Mandatory = $true)][string]$Scratch)
$ErrorActionPreference = "Stop"
$plugin = Join-Path $PSScriptRoot "..\plugin"
$dll = "C:\Modlists\FNV Wild Card\mods\[NoDelete] MU NVCombat\NVSE\Plugins\NVCombat.dll"
New-Item -ItemType Directory -Force $Scratch | Out-Null
Copy-Item -Recurse -Force (Join-Path $plugin "src"), (Join-Path $plugin "test") $Scratch
Copy-Item -Force (Join-Path $plugin "NVCombat.ini"), (Join-Path $plugin "NVCombat_F10.txt"), (Join-Path $plugin "NVCombat_Rivals.txt") $Scratch
$cmd = @"
@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b 1
cd /d "%~dp0"
if not exist build\stub mkdir build\stub
cl /nologo /O2 /MT /EHsc /W4 /Fo"build\\" /Fe"build\test_math.exe" test\test_math.cpp test\test_probe.cpp test\test_guard.cpp >build\cl_host.txt
if errorlevel 1 exit /b 1
build\test_math.exe
if not "%errorlevel%"=="0" exit /b 1
copy /y "$dll" build\NVCombat.dll >nul
cl /nologo /O1 /MD /EHsc /W3 /LD /Fo"build\\" /Fe"build\stub\test_stub_body.dll" test\test_stub.cpp /link /IMPLIB:build\test_stub_body.lib >build\cl_body.txt
if errorlevel 1 exit /b 1
cl /nologo /O1 /MD /EHsc /W3 /Fo"build\\" /Fe"build\stub\test_stub.exe" test\test_stub_host.cpp build\test_stub_body.lib /link /BASE:0x400000 /FIXED /DYNAMICBASE:NO >build\cl_hostexe.txt
if errorlevel 1 exit /b 1
start "" /b /wait /high build\stub\test_stub.exe
if not "%errorlevel%"=="0" exit /b 1
"@
Set-Content -Encoding ascii -LiteralPath (Join-Path $Scratch "run_tests.cmd") -Value $cmd
cmd /c "`"$(Join-Path $Scratch 'run_tests.cmd')`" > `"$(Join-Path $Scratch 'out.txt')`" 2>&1"
$code = $LASTEXITCODE
Select-String -LiteralPath (Join-Path $Scratch "out.txt") -Pattern "ALL TESTS PASSED|TESTS FAILED|STUB TEST PASSED|STUB TEST FAILED" | ForEach-Object { $_.Line }
"exit $code"
"installed NVCombat.dll SHA-256 " + (Get-FileHash -LiteralPath $dll).Hash

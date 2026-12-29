@echo off
rem Builds NVCombat.dll (x86) with Visual Studio Build Tools 2019 and stages the MO2 mod layout in
rem plugin\dist\NVCombat. Runs the host test first; the DLL is not built if a test fails.
rem   plugin\build.cmd
setlocal
set "VSDIR=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools"
if not exist "%VSDIR%\VC\Auxiliary\Build\vcvarsall.bat" (
  echo Visual Studio Build Tools 2019 not found at "%VSDIR%"
  exit /b 1
)
call "%VSDIR%\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b 1
cd /d "%~dp0"
if not exist build mkdir build

echo == host test
rem version 36: test_probe.cpp, the load watch (src\probe.h), in its own file because it needs windows.h
rem version 37: test_guard.cpp, the guard at Set3D (src\set3d_guard.h), likewise
cl /nologo /O2 /MT /EHsc /W4 /Fo"build\\" /Fe"build\test_math.exe" test\test_math.cpp test\test_probe.cpp test\test_guard.cpp
if errorlevel 1 exit /b 1
rem "if errorlevel 1" is false for a negative exit code, which is what a crash gives (0xC00000FD, a stack
rem overflow, on 2026-12-01: the test printed nothing and the build went on). So the code is compared with 0.
build\test_math.exe
if not "%errorlevel%"=="0" exit /b 1

echo == NVCombat.dll
cl /nologo /O2 /MT /EHsc /W3 /LD /Fo"build\\" src\main.cpp /link /OUT:build\NVCombat.dll /IMPLIB:build\NVCombat.lib kernel32.lib user32.lib
if errorlevel 1 exit /b 1
dumpbin /nologo /headers build\NVCombat.dll | findstr /c:"machine (" /c:"DLL"
dumpbin /nologo /exports build\NVCombat.dll | findstr /c:"NVSEPlugin_"

echo == stub test (the DLL in a fake game image; about 5 minutes)
if not exist build\stub mkdir build\stub
rem Since version 30 the test is two files: test_stub_body.dll holds the test (test\test_stub.cpp), and
rem test_stub.exe (test\test_stub_host.cpp) holds only the fake image, linked at the game's base. Until version 29
rem the test was one exe, and its own code lay in the game's low addresses: the fake image had to start under
rem 0x0043FA70 (so /MD since version 16), then under 0x00435DC0 (so /O1 since version 27), and version 30 calls a
rem game function at 0x00410220. Both parts are /MD, so they share one C runtime and one stdout. The DLL under
rem test stays /MT /O2.
cl /nologo /O1 /MD /EHsc /W3 /LD /Fo"build\\" /Fe"build\stub\test_stub_body.dll" test\test_stub.cpp /link /IMPLIB:build\test_stub_body.lib
if errorlevel 1 exit /b 1
cl /nologo /O1 /MD /EHsc /W3 /Fo"build\\" /Fe"build\stub\test_stub.exe" test\test_stub_host.cpp build\test_stub_body.lib /link /BASE:0x400000 /FIXED /DYNAMICBASE:NO
if errorlevel 1 exit /b 1
rem /high since version 20: the test paces its frames by the clock, and another process that takes the CPU for
rem a tenth of a second fails a check that catches a value on its way (four runs on 2026-11-30, each with other
rem old camera checks failed, 1 to 4 of them).
rem Since version 49 the test runs in three parts at the same time, each a process of its own at high priority
rem (test\run_stub.ps1): one process took over 10 minutes. build\stub\test_stub.exe on its own still runs all of it.
powershell -NoProfile -ExecutionPolicy Bypass -File test\run_stub.ps1 -Build build
if not "%errorlevel%"=="0" exit /b 1

echo == dist
set "OUT=dist\NVCombat\NVSE\Plugins"
if not exist "%OUT%\tweaks\inis" mkdir "%OUT%\tweaks\inis"
copy /y build\NVCombat.dll "%OUT%\NVCombat.dll" >nul
copy /y NVCombat.ini "%OUT%\NVCombat.ini" >nul
rem version 30: F10's table of kinds and bases (made by tools\f10_table.py); the plugin reads it beside its INI
copy /y NVCombat_F10.txt "%OUT%\NVCombat_F10.txt" >nul
rem version 34: F7's table of rivals (made by tools\f7_table.py), read beside the F10 table
copy /y NVCombat_Rivals.txt "%OUT%\NVCombat_Rivals.txt" >nul
copy /y NVCombat_Tweaks.ini "%OUT%\tweaks\inis\NVCombat_Tweaks.ini" >nul
rem version 51: the camera sliders' page for lStewieAl's Tweaks (pause menu, Settings, Tweaks)
if not exist "%OUT%\tweaks\MenuConfig" mkdir "%OUT%\tweaks\MenuConfig"
copy /y NVCombat.json "%OUT%\tweaks\MenuConfig\NVCombat.json" >nul
dir /s /b dist\NVCombat
endlocal

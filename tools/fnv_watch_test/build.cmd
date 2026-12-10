@echo off
rem Builds watch_target.exe (x86) with the plugin's toolchain, Visual Studio Build Tools 2019 (plugin\build.cmd).
rem   tools\fnv_watch_test\build.cmd
setlocal
set "VSDIR=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools"
call "%VSDIR%\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b 1
cd /d "%~dp0"
if not exist build mkdir build
cl /nologo /O2 /MT /W4 /Fo"build\\" /Fe"build\watch_target.exe" watch_target.c /link /NXCOMPAT
if errorlevel 1 exit /b 1
dumpbin /nologo /headers build\watch_target.exe | findstr /c:"machine (" /c:"NX compatible"
endlocal

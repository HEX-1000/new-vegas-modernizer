@echo off
rem Builds zMUAnimList.dll (x86), the fix of D29 with the cure and probe of D28 (docs/modern-into-needs-on.md, Part 1n
rem item 2; the earlier forms were Part 1l item 2 and Part 1m item 3), with Visual Studio Build Tools 2019, and stages
rem it in plugin\dist\MUAnimList\NVSE\Plugins. The plugin's NVSE name, MUAnimList.ini and MUAnimList.log keep their names.
rem The z (D30): xNVSE calls a message's listeners in load order, and the name sorts after nvse_stewie_tweaks.dll.
rem Runs the host test of the rule for the passes and of the fix's choice first; the DLL is not built if it fails. NVCombat's build
rem (build.cmd) and its output are not touched.
rem fixes\modern-settings\build.py's step cure takes the DLL from plugin\dist\MUAnimList.
rem   plugin\build_animlist.cmd
setlocal
set "VSDIR=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools"
if not exist "%VSDIR%\VC\Auxiliary\Build\vcvarsall.bat" (
  echo Visual Studio Build Tools 2019 not found at "%VSDIR%"
  exit /b 1
)
call "%VSDIR%\VC\Auxiliary\Build\vcvarsall.bat" x86 >nul
if errorlevel 1 exit /b 1
cd /d "%~dp0"
if not exist build\animlist mkdir build\animlist

echo == host test (the rule for the passes)
cl /nologo /O2 /MT /EHsc /W4 /Fo"build\\animlist\\" /Fe"build\animlist\test_animlist.exe" test\test_animlist.cpp
if errorlevel 1 exit /b 1
build\animlist\test_animlist.exe
if not "%errorlevel%"=="0" exit /b 1

echo == zMUAnimList.dll
cl /nologo /O2 /MT /EHsc /W4 /LD /Fo"build\\animlist\\" src\animlist.cpp /link /OUT:build\animlist\zMUAnimList.dll /IMPLIB:build\animlist\zMUAnimList.lib kernel32.lib
if errorlevel 1 exit /b 1
dumpbin /nologo /headers build\animlist\zMUAnimList.dll | findstr /c:"machine (" /c:"DLL"
dumpbin /nologo /exports build\animlist\zMUAnimList.dll | findstr /c:"NVSEPlugin_"

echo == dist
set "OUT=dist\MUAnimList\NVSE\Plugins"
if not exist "%OUT%" mkdir "%OUT%"
if exist "%OUT%\MUAnimList.dll" (
  del /f /q "%OUT%\MUAnimList.dll"
  echo deleted the staged MUAnimList.dll of before D30
)
copy /y build\animlist\zMUAnimList.dll "%OUT%\zMUAnimList.dll" >nul
dir /s /b dist\MUAnimList
endlocal

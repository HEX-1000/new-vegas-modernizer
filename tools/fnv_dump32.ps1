param([int]$ProcessId, [string]$Out)
# Writes a minidump of one 32-bit process (flags 0x1024: handles, unloaded modules, thread info), as
# reference/wildcard/d1/part4/heap/scripts/write_dump.ps1 did for the 2026-12-01 freeze, but for a given
# process ID. Run it from 32-bit PowerShell
# (C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe), so the dump is a 32-bit dump that
# tools/mdmp_read.py reads. tools/fnv_watch.py calls it while the target is held at a debug event.
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class Dbg32 {
    [DllImport("dbghelp.dll", SetLastError = true)]
    public static extern bool MiniDumpWriteDump(IntPtr hProcess, uint processId, SafeFileHandle hFile, uint dumpType,
        IntPtr exceptionParam, IntPtr userStreamParam, IntPtr callbackParam);
}
'@
if ([IntPtr]::Size -ne 4) { throw "not 32-bit PowerShell" }
$p = Get-Process -Id $ProcessId
$fs = [System.IO.File]::Create($Out)
try {
    $ok = [Dbg32]::MiniDumpWriteDump($p.Handle, [uint32]$p.Id, $fs.SafeFileHandle, [uint32]0x1024, [IntPtr]::Zero, [IntPtr]::Zero, [IntPtr]::Zero)
    $err = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
} finally { $fs.Close() }
"pid {0} ok {1} error {2} bytes {3}" -f $p.Id, $ok, $err, (Get-Item $Out).Length

# Process image of FalloutNV.exe

Made 2026-11-25 with `python tools/fnv_mem.py dump`, the game running profile `lab` at the main menu.

- `FalloutNV_image.bin`: the exe's image as it stood in memory, from address 0x00400000 (file offset =
  address - 0x400000). The code section is encrypted on disk (Steam stub), so engine code can only be read
  from the running process.
- `modules.txt`: base, size and path of every module loaded at that moment. A call that leaves the exe can
  be named with it (`fnv_mem.py who <address>`).

It holds the hooks the plugins of `lab` had written at that moment (xNVSE, JIP LN, kNVSE, Stewie's Tweaks,
NVCombat 4 and others). A call into a DLL at an address is that plugin's hook, not the game's code.

This is the user's own game image. It stays on this machine and is never part of a release. Make it
again after the mod list changes, if a site's owner matters.

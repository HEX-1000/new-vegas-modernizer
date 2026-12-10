# Third-party sources

NVCombat's code is written new. It uses facts about FalloutNV.exe 1.4.0.525 (addresses, offsets,
which call does what) that other projects found, and two techniques from Modern Camera.

## Modern Camera (xNVSE) 2.1, MIT

Source archive from Nexus mod 100077 ("2.1 Source"). Taken from it:

- Facts: the `UpdateCamera` call sites, the list of `SetCameraFOV` call sites, the camera node
  layout, the player view flags, the chase distance and vanity globals, the menu and Pip-Boy state
  addresses.
- Techniques, rewritten here: patching a call site and keeping the previous target; one small hook
  function per `SetCameraFOV` call site; putting the replaced FOV into player+0x670 for the length
  of the passed-on call and restoring it after (its 2.0.2 fix for JohnnyGuitar's projection check).

Its notice, as required by its licence:

    MIT License

    Copyright (c) 2026 Modern Camera (xNVSE) author

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.

Credit the author on any release.

## JIP LN NVSE (GPL-3) and xNVSE

Read for facts only: field offsets of the player, the process and the weapon record, game setting
addresses, vtable addresses, the frame time global, and the layout of the xNVSE plugin interface
and its message numbers. No code from either is in NVCombat.

## Advanced 3rd Person Camera 2.03

Read for which game settings it writes. The tweaks fragment `NVCombat_Tweaks.ini` sets three of the
keys its own fragment sets.

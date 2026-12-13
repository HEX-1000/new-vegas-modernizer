# The clinic and the shop (docs/final-pass-needs-on.md, N-A item 5)

Read 2026-12-13 with `cells.py` (this folder; it uses `tools/esp_records.py`'s field reader and tracks the cell
of each reference through the GRUP tree), read-only:

    python reference/wildcard/final-needs-on/offline/cells.py npc "$M\[NoDelete] Stock New Vegas\Data\FalloutNV.esm" NVMedicalStudentAM
    python reference/wildcard/final-needs-on/offline/cells.py shop "$M\mods\[Classic] [O] [DUST] Another Millenia Shop Add-on NV\mil-Shop.esp"

## The New Vegas Medical Clinic (N-C step 5)

- Cell `NewVegasMedicalClinicInterior`, 000ED19F (FalloutNV.esm): `coc NewVegasMedicalClinicInterior`.
- NPC `NVMedicalStudentAM` 000ED4E0, "Followers Medical Student". The active plugins that hold the NPC_ record in
  needs-on (`esp_records.py who`): FalloutNV.esm and `New Vegas Redesigned II CKR.esm` (index 78).
- Its reference 000ED4DF, placed at (2023.8, 25.4, 10112.0), rotation z 4.783 rad, in FalloutNV.esm. `who` reads
  top-level records only, so an override of this reference by another plugin is not read: N-C reads its position in
  the game (`000ED4DFref.GetPos`) before the player is put 300 units in front of it.
- `OutfitFollowersDoctor` is an ARMO record, 0010C876 (FalloutNV.esm), not an outfit record (the game has none).

## The Another Millenia shop (N-C step 6)

- `mil-Shop.esp` stands at index 0x53 in needs-on's `plugins.txt` (83 of 239 plugins; `mil.esp` 0x51).
- Cell `aaaMilleniaShopNV`, "Millenia Arms", 0700186D in the plugin: `coc aaaMilleniaShopNV`.
- Vendor `aaaMilleniaShopNVVendor`, "Century", base 0700BFE2, reference 0700C5DB in the plugin, so 5300C5DB in the
  game, at (2233.7, 1479.1, 8064.0).
- Four guards in the cell (`aaaMilleniaShopGuardNVInt1` to `Int4`, references 07009013, 07009014, 07009015,
  0700A208) and one outside (`aaaMilleniaShopGuardNVExt`, 07012B63).

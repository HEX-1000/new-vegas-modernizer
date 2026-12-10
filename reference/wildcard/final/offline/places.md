# Travel lines for the test path

Source: `C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\Data\FalloutNV.esm` (the `gamePath` of
`C:\Modlists\FNV Wild Card\ModOrganizer.ini`; checked, 245 MB, no DLC file read). Parsed with
`tools/esp_records.py` (`subrecords`, `text`) plus a group walker that tracks the WRLD of each exterior CELL.
Exterior grid is the XCLC value. Form IDs are the ESM's own (master index 00).
No exterior CELL in this file has a FULL name; the EDID is the only name, and most exterior cells have none.

| # | Place | Console line | Record (form ID, EDID, FULL, int/ext, worldspace, grid) |
|---|-------|--------------|----------------------------------------------------------|
| 1 | Primm main street | `coc PrimmCentral` | 000E1A0B PrimmCentral, no FULL, ext, WastelandNV, (-14,-13) |
| 2 | Bison Steve Hotel lobby | `coc BisonSteve01` | 000D6FAF BisonSteve01, "The Bison Steve Hotel", int |
| 3 | NCR Correctional Facility yard | `cow WastelandNV -9 -7` (same as `coc NCRCF`) | 000E19D6 NCRCF, no FULL, ext, WastelandNV, (-9,-7) |
| 4 | Goodsprings | `coc Goodsprings` | 000DAEBB Goodsprings, no FULL, ext, WastelandNV, (-18,0) |
| 5 | Prospector Saloon | `coc GSProspectorSaloonInterior` | 00106185 GSProspectorSaloonInterior, "Prospector Saloon", int |
| 6 | Nipton | `coc Nipton` | 000E195D Nipton, no FULL, ext, WastelandNV, (-8,-23) |
| 7 | Novac | `coc Novac` | 0008434B Novac, no FULL, ext, WastelandNV, (5,-9) |
| 8 | Boulder City | `coc BoulderCity` | 000DDE2F BoulderCity, no FULL, ext, WastelandNV, (12,5) |
| 9 | Camp McCarran front (exterior) | `cow WastelandNVmini 1 -6` | 001498CD, no EDID, no FULL, ext, WastelandNVmini, (1,-6); see note |
| 10 | Freeside | `coc FreesideCentral` | 0010BF00 FreesideCentral, no FULL, ext, FreesideWorld, (-1,0) |
| 11 | The Strip | `coc StripStation` | 0013B3CE StripStation, no FULL, ext, TheStripWorldNew, (0,0) |
| 12 | The Tops casino floor | `coc TOPSCasino` | 0010D2D4 TOPSCasino, "The Tops Casino Main Floor", int |
| 13 | The Fort (Fortification Hill) | `coc TheFort` | 000DDCFD TheFort, no FULL, ext, WastelandNV, (22,11) |

Worldspaces read from WRLD (EDID, FULL): WastelandNV "Mojave Wasteland" 000DA726; WastelandNVmini
"Mojave Wasteland" 00148C05; FreesideWorld "Freeside" 0010BEEA; FreesideNorthWorld "Freeside" 0012D94D;
FreesideFortWorld "Old Mormon Fort" 0012D94E; TheStripWorldNew "The Strip" 0013B308; TheFortWorld "Caesar's Tent"
0013C0B6; BoulderCityWorld "Boulder City Ruins" 0014C723; GamorrahWorld "Courtyard" 00110628; Lucky38World
"Lucky 38" 0016D714.

## Notes per place

Evidence for "where the town is" comes from the exterior door destinations of the town's interior cells
(XTEL to the partner door, then its position, floor(x/4096), floor(y/4096)).

1. Primm. Exterior cells with EDID: PrimmCentral (-14,-13), Primm (-14,-14), PrimmBisonHotel (-13,-13),
   PrimmParkingLot (-14,-12), PrimmNCRBase (-16,-14), PrimmHouses/2/3 (-13,-16)/(-13,-15)/(-14,-16).
   Chosen PrimmCentral: the door of The Vikki and Vance Casino (VikkiAndVance, 000D7845) leads to it, and the
   Bison Steve front door is one cell east. Rejected: `Primm` (000E1A13, (-14,-14)): the cell that carries the
   name, holds the Nash residence door and three more house doors, the south part of town; use it if the test
   wants the cell literally named Primm. PrimmParkingLot: Sheriff's door only. SLPrimmPass (-5,-13): a pass far
   east, not the town. Judgement call between PrimmCentral and Primm; records do not say which is "main street".
2. Bison Steve lobby. Two interiors share FULL "The Bison Steve Hotel": BisonSteve01 (000D6FAF) and BisonSteve02
   (000D6FA8). Only BisonSteve01 has a door to the street cell PrimmBisonHotel (-13,-13) (front entrance);
   BisonSteve02 has an exterior door at grid (-12,-14) and the two connect by doors. The records do not say which
   is "the lobby"; BisonSteve01 is the entrance cell. Fallback: `coc BisonSteve02`.
3. NCRCF. Lab spot: no `fight*-place.json` has a key "player". The player position is in the key
   `player_aside` of `D:\Projects\mash-ups\reference\wildcard\f3\step7b\r1\fight8-place.json` (also step5, step7,
   step7b/r1b): before = x -33183.62, y -26005.25, z 5917.14; after = x -33783.60, y -26005.25, z 5915.25.
   No heading is stored there. Grid (floor division) for both: x -33183.62 // 4096 = -9, -33783.6 // 4096 = -9,
   y -26005.25 // 4096 = -7. So the cell is (-9,-7) in WastelandNV, which is the NCRCF cell. The project already
   used `cow wastelandnv -9 -7` for the same spot (`docs/feature-plan.md` line 12169).
4. Goodsprings. Exactly one CELL has EDID "Goodsprings" (000DAEBB, exterior, WastelandNV, (-18,0)); the other
   match is GoodspringsSource (000E19CD, (-16,-5)), rejected. The saloon's exterior doors are in cells (-17,0)
   and (-17,1), which have no EDID, so `coc Goodsprings` lands one cell west of the saloon cell; houses and the
   gas station doors also use (-18,-1), (-17,-1), (-18,0). Alternative with a saloon-cell landing:
   `cow WastelandNV -17 0`.
5. Prospector Saloon. Rejected: SLprospectorsDenINT (00153680) and SLprospectorsDenINT02 (00171CF3), FULL "The
   Prospector's Den", a different place; the SLProspectorCamp01/02/03 and SLProspectorsDen exterior cells.
6. Nipton. Cell `Nipton` has 4 interior door arrivals; neighbours (-9,-23) and (-9,-24), (-8,-24) have no EDID.
   Rejected: SLNiptonRoadPitStop (-13,-24) and SLNiptonRoadReststop (-18,-21), roadside stops.
7. Novac. EDID cells: Novac (5,-9), NovacDiner (4,-9), NovacHotel (5,-8). The motel front desk and most of
   Novac's interior doors arrive in NovacHotel (9 arrivals); Novac itself has none but is the cell named for the
   town. Chosen Novac as asked by name; fallback `coc NovacHotel` (00084348, (5,-8)).
8. Boulder City. WastelandNV cell BoulderCity (12,5). The train station door arrives at (12,6) and the Big Horn
   Saloon at (11,5), both with no EDID, so the town spans three cells. BoulderCityWorld "Boulder City Ruins" has
   no cell with an EDID (use `cow BoulderCityWorld x y` if ever needed); only the Great Khan Hideout interior
   leads there. Rejected: BoulderBeachCampground (13,9).
9. Camp McCarran. The terminal building's exterior doors (CampMCTermInt02, 000F4025) arrive in WastelandNVmini
   (not WastelandNV) at grid (1,-6) (about 8 doors) and (0,-6) (about 3 doors); neither cell has an EDID, so
   `cow WastelandNVmini 1 -6`. The EDID cell next to it is CampMcCarranTermMini (001498E0, WastelandNVmini,
   (0,-5)): `coc CampMcCarranTermMini` is a one-token alternative, one cell north of the doors. The WastelandNV
   cells CampMcCarranGate (-5,18), CampMcCarranMonorail (-3,17), CampMcCarranNorth (-4,17) are the north side
   and the monorail, rejected. Interior fallback: CampMCTermInt01 "Camp McCarran Concourse" (000F1893); the
   project notes say `coc CampMCTermInt01` puts the player outside the rooms in the dark
   (`NOTES.md` line 1172), so it is not advised. Check the exact grid in game with a position read (the cow
   cell is derived from door positions, not from a named cell).
10. Freeside. Two live worldspaces: FreesideWorld (interior doors of Silver Rush, Atomic Wrangler, King's House
    arrive there) and FreesideNorthWorld (Mick and Ralph's, Robot Shop, Supply Drop House); FreesideFortWorld is
    the Old Mormon Fort. FreesideWorld cells have EDIDs ending in OLD plus FreesideCentral (-1,0),
    FreesideKingsCorner (0,-1), FreesideNorthGateIntersection (0,0), FreesideRobotBuild (-2,-2),
    FreesideSouthGate (-2,-3). Chosen FreesideCentral (251 references, the largest). Not one unambiguous
    "Freeside" cell: a doubt remains between FreesideWorld and FreesideNorthWorld (alternative
    `coc FreesideNorthSideDoor`, 0012DA17, (-1,0), or `coc FreesideBusNorth`, 0012DA79, (0,0)). Rejected:
    WastelandNV cell `Freeside` (000DABF4, (-5,26)), which is the wasteland outside the gate, and
    FreesideExtNorthGate/EastGate (WastelandNV).
11. The Strip. TheStripWorldNew has StripStation (0,0, 175 references), StripTops (-1,0, 139), StripLucky38 (0,1,
    54), StripUltraLuxe (0,-1), StripEmbassy (0,-2), StripGomorrah (-1,1), StripVault21 (-1,-1), StripMA (-1,-2),
    StripFSGate (0,2). Chosen StripStation as the busiest cell at the origin; any of them is valid. Rejected:
    Lucky38World, GamorrahWorld (courtyards).
12. The Tops casino floor. TOPSCasino is "The Tops Casino Main Floor". Rejected: 2ETopsPresidentialSuite,
    2ETopsBennysFloor (13th floor), TOPSRestaurant, TOPSAcesTheater. Its doors lead to StripTops (-1,0).
13. The Fort. WastelandNV cells TheFort (22,11, 271 references), TheFortCaesarTents (21,11), TheFortRear (22,10),
    TheFortView (19,10). `NOTES.md` line 1172 also states the Fort's camp is the Mojave world's cell `TheFort`.
    TheFortWorld (Caesar's Tent) holds only TheFortSummit (0013C714, (0,0)), the tent area, rejected; TheFortSum (00140C31) is a dummy interior.

## Quest state

Nothing in the records shows an unreachable-by-flag cell for these places. The ESM cannot show script gates
(for example doors locked by quest), so none is claimed.

## `coc` on an exterior cell EDID

The project's logs show `coc Goodsprings` (Goodsprings is an exterior cell) loading in game more than once:
`docs/wildcard-port.md` line 260: "the two passes with Dragbody off reached 398.5 MiB in every load and did not
freeze" after "`coc Goodsprings` from the Correctional Facility"; `MODLOG.md` line 8380 shows the same command
issued (that run froze at the heap limit, not at the command). `docs/final-pass.md` lines 118 and 165 plan
`coc Goodsprings` from the yard. No doc states it in a sentence like "coc works on exterior cells"; the evidence is
the repeated use. `cow wastelandnv -9 -7` is used in `docs/feature-plan.md` line 12169; `NOTES.md` line 1348
says the console stays open after `cow` (tap Right Ctrl once).
`coc CampMCTermInt01` is stated in `NOTES.md` line 1172 to leave the player outside the rooms in the dark.

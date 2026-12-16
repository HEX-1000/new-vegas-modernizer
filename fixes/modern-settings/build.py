r"""The settings of Modern's mods in needs-on: the mod "[NoDelete] MU Modern Settings" (docs/modern-into-needs-on.md,
decision D4, Part 1 item 2).

The mod stands directly above "[NoDelete] MU Settings" and is on only where M.U.X. is (step t1 of
tools/trial_profile.py). "[NoDelete] MU Settings" is not changed. Each file below is built from the file that wins
it in needs-on (read 2026-12-13; its size and SHA-256 are fixed here, and another file stops the build) or written
new, and only the named keys change; line ends and every other byte are kept.

  step t1  Config\OX Toolkit\Mod Configuration\MUX.ini   the winning file's bytes (FNV Wild Card Hardcore INI Tweaks),
                                                         so that M.U.X.'s settings menu writes here, not into the
                                                         list's mod
           NVSE\Plugins\Tweaks\INIs\MU_MUX.ini           new: [Tweaks] bArmorConditionLabel = 0 (Modern's value)
           Config\ccc_prefs.ini                          the winning file with AntiOverlap=1 (Modern's value); the
                                                         result must be the bytes of Modern Mode Hardcore INI Tweaks'
                                                         file
  step t2  Config\JustMods.ini                           "[NoDelete] MU Settings"' file with [JDC] JDCLengthMin,
                                                         JDCLengthMax, JDCWidth from --jdc (D5's ranges: width 4 to 8,
                                                         minimum 8 to 16, maximum 24 to 72)
  step t3  Config\Scope Aim Tweaks.ini                   the winning file (Wild Card Base INI Tweaks) with
                                                         bRadialBlur=0, bFadeInFromBlack=0
  step t5  Config\EFOV_Config.ini                        the winning file (Wild Card Base INI Tweaks) with
                                                         Viewmodel=80, Pipboy=47, ISAdjust=0 ([FOV]) and
                                                         Notifications=1 ([ScopeSwitching])
  (step t4 has no file)
  step back  needs-on's winning bytes of the paths      the split legs of D18 (Part 1c item 1): $X wins every path,
             --back names, or t1/t2's setting files     so a path it holds with needs-on's winner's bytes is "put
             left out                                   back". The groups: prefabs (3 prefabs M.U.X. replaces),
                                                         jdc (7 JDC textures of M.U.X.), vui (30 menus of Vanilla UI
                                                         Extension), and set (MU_MUX.ini, ccc_prefs.ini,
                                                         JustMods.ini: left out of the build, so needs-on's settings
                                                         win; named only with t1 or t2 in --steps). --back takes
                                                         group names and single paths of these groups. Each
                                                         source's path, size and SHA-256 are in BACK (needs-on's
                                                         winners by tools/vfs_winners.py, read 2026-12-13 night)
  step probe NVSE\plugins\scripts\gr_MUProbe.txt and     the probe of D17 (docs/modern-into-needs-on.md, Part 1b):
             gl_MUProbe.txt, NVSE\user_defined_          two keys that read and lift a lock of the player, and
             functions\MUProbe\*.txt                     the trace of D19 (Part 1d). The files are this folder's
                                                         probe\ tree (PROBE_FILES), with CRLF line ends. probe
                                                         goes with t1 (start A3) or alone
                                                         (start R, step x of tools/trial_profile.py)
  step c   Config\Dynamic_Controller_Mod.ini             leg C of D21 (Part 1f item 2): "[NoDelete] MU Pad Tap"'s
                                                         file with Hold_Active and every [Buttons] key whose name
                                                         does not end in c or k at 0, so Dynamic Controller is idle
                                                         while its plugin stays; goes with t1 (step c of
                                                         tools/trial_profile.py switches MU Pad Tap off)
  step pad Config\Dynamic_Controller_Mod.ini and         legs P1 to P3 of D23 (Part 1g item 2): the made file is
           MU Pad Tap's six other files (PAD_COPIES)     step c's source with the keys of --pad at 0 (rb: bLB, hLB,
                                                         dLB, bB; b: bB; rbh: rb's four and Hold_Active), RB's pair
                                                         and Button_Timer checked (PAD_KEEP); the six files are
                                                         "[NoDelete] MU Pad Tap"'s bytes. Goes with t1, never with
                                                         c (list step p switches MU Pad Tap off). --pad-scripts off
                                                         (leg P4 of D24, Part 1h item 3) leaves MU Pad Tap's four
                                                         script files (PAD_SCRIPTS) out and keeps its two settings
                                                         files and the made file
  --refresh  NVSE\plugins\scripts\gr_MUProbeRefresh.txt  D26 (Part 1k item 3, fact 69): with step probe, the two
             and NVSE\user_defined_functions\MUProbe\    files of probe_refresh\ (REFRESH_FILES, CRLF ends); the
             refresh.txt                                 runner file carries the seconds of --refresh (after every
                                                         load line the candidate on the player), --reload (once,
                                                         that many seconds after the first load line, the save
                                                         FinalStart loaded again; 0 or left out: none) and
                                                         --candidate (1 PlayerRef.RefreshAnimData, the default; 2
                                                         UpdatePlayer3D). Without --refresh the build holds neither
                                                         file and the probe's files are as before
  step cure  NVSE\Plugins\zMUAnimList.dll and            D27, D28 (Part 1l item 3, Part 1m item 4): the cure's
             NVSE\Plugins\MUAnimList.ini                 plugin, the bytes of
                                                         plugin\dist\MUAnimList\NVSE\Plugins\zMUAnimList.dll (made by
                                                         plugin\build_animlist.cmd; the z of D30 makes it load after
                                                         nvse_stewie_tweaks.dll; a MUAnimList.dll of before is not of
                                                         the build: --status names it, an install deletes it), and
                                                         its settings, written new:
                                                         iMode from --mode (0 off, 1 the log only, 2 the cure, 3 the
                                                         probe and then the cure; the default 2), iMaxPasses=12,
                                                         bWatch=1 and bFixEmptyTest from --fix (D29, Part 1n item 3:
                                                         1 the fix at 0x8256D0 on; 0 or left out: off). Goes with t1,
                                                         or with the probe alone (M1-0 of D28: S-0's lists). --mode
                                                         and --fix go only with cure

Usage:
  python build.py --steps t1[,t2,t3,t5][,probe][,back][,c|,pad] [--jdc <min> <max> <width>] [--back <groups,paths>]
                  [--pad rb|b|rbh [--pad-scripts on|off]]
  python build.py --steps t1,t2,probe,c --jdc 8 24 6                         leg C of D21
  python build.py --steps t1,t2,probe,pad --pad rb --jdc 8 24 6              leg P1 of D23
  python build.py --steps t1,t2,probe,pad --pad rbh --pad-scripts off --jdc 8 24 6   leg P4 of D24
  python build.py --steps t1,t2,probe --jdc 8 24 6 --refresh 12.0             K1 of D26
  python build.py --steps t1,t2,probe --jdc 8 24 6 --refresh 1.0 --reload 18.0   K2 of D26, starts 7 to 9
  python build.py --steps t1,t2,probe,cure --jdc 8 24 6                       L1 of D27 (the cure, mode 2)
  python build.py --steps t1,t2,probe,cure --jdc 8 24 6 --mode 1              L1's second row: the log only
  python build.py --steps t1,t2,probe,cure --mode 3 --jdc 8 24 6              M1-full of D28 (the probe)
  python build.py --steps probe,cure --mode 3                                 M1-0 of D28 (S-0's lists)
  python build.py --steps t1,t2,probe,cure --mode 3 --fix 1 --jdc 8 24 6      N1 of D29 (the fix, the probe)
  python build.py --steps t1,t2,probe,cure --mode 1 --fix 1 --jdc 8 24 6      L3 of D29 (the fix, the log only)
  python build.py --steps probe                                               the probe alone (start R)
  python build.py --steps probe,back --back prefabs,jdc,vui                   leg K of D18
  python build.py --steps t1,t2,probe,back --jdc 8 24 6 --back prefabs        a leg with set as t1 has it
  python build.py --steps ... [--jdc ...] --check                             build and print; write nothing
  python build.py --steps ... [--jdc ...] --status                            compare the installed mod with a build
Install writes the build's files into the mod folder and deletes every other file there but meta.ini at its top
(MO2's own), with the folders left empty. It writes nothing while MO2 or the game runs.
Exit code: 0 done (status: equal), 1 status: differs, 2 stopped, nothing written.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

ROOT = r"C:\Modlists\FNV Wild Card"
MOD = "[NoDelete] MU Modern Settings"
DST = os.path.join(ROOT, "mods", MOD)
PROBE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe")
# the probe's files, inside the mod and inside PROBE_DIR; check them with check_probe.py after a change
PROBE_FILES = (r"NVSE\plugins\scripts\gr_MUProbe.txt",
               r"NVSE\plugins\scripts\gl_MUProbe.txt",
               r"NVSE\user_defined_functions\MUProbe\key_read.txt",
               r"NVSE\user_defined_functions\MUProbe\key_lift.txt",
               r"NVSE\user_defined_functions\MUProbe\key_hide.txt",
               r"NVSE\user_defined_functions\MUProbe\part_ctl.txt",
               r"NVSE\user_defined_functions\MUProbe\part_input.txt",
               r"NVSE\user_defined_functions\MUProbe\part_actor.txt",
               r"NVSE\user_defined_functions\MUProbe\part_aux.txt",
               r"NVSE\user_defined_functions\MUProbe\part_ui.txt",
               r"NVSE\user_defined_functions\MUProbe\trace.txt",
               r"NVSE\user_defined_functions\MUProbe\trace_jvs.txt")
# the refresh of D26 (Part 1k item 3), only with --refresh; inside the mod and inside REFRESH_DIR
REFRESH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe_refresh")
P_RF_RUNNER = r"NVSE\plugins\scripts\gr_MUProbeRefresh.txt"
REFRESH_FILES = (P_RF_RUNNER, r"NVSE\user_defined_functions\MUProbe\refresh.txt")
# the runner file's three lines that carry the values, by aux variable
RF_VARS = {"refresh": "*_MUPR_RfAt", "reload": "*_MUPR_RlAt", "candidate": "*_MUPR_RfCand"}
RF_RANGE = {"refresh": (0.5, 60.0), "reload": (5.0, 120.0)}
# the cure of D27 (Part 1l item 3): the plugin as plugin\build_animlist.cmd stages it, and its two paths in the mod
CURE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugin",
                        "dist", "MUAnimList")
# D30: the DLL's file name sorts after nvse_stewie_tweaks.dll, so its PostPostLoad listener runs after Stewie's write;
# the INI keeps its name (the plugin opens it by a fixed name)
P_CURE_DLL = r"NVSE\Plugins\zMUAnimList.dll"
P_CURE_INI = r"NVSE\Plugins\MUAnimList.ini"
# the DLL's name before D30: not of any build; --status names it, an install deletes it
P_CURE_OLD = r"NVSE\Plugins\MUAnimList.dll"
CURE_MODES = (0, 1, 2, 3)
CURE_MAX_PASSES = 12
CURE_WATCH = 1

# the winning file of each path in "[NoDelete] MU Hardcore Performance Needs On", read 2026-12-13
SOURCES = {
    "mux": (r"mods\FNV Wild Card Hardcore INI Tweaks\Config\OX Toolkit\Mod Configuration\MUX.ini", 20623,
            "61877F914A99CDA8F7B0847D36909CB78C20D53EEAA9C29B62CEE957DA44A359"),
    "ccc": (r"mods\FNV Wild Card Hardcore INI Tweaks\Config\ccc_prefs.ini", 485,
            "07ED8123E191811A12A9FF8D207EA364BAB4451E2D875BA75DCF8F972B8A1516"),
    "jm": (r"mods\[NoDelete] MU Settings\Config\JustMods.ini", 3646,
           "8F488171F6CE60460AB1027E9154AA79A8754EEA1E3C38DA29DF9FED2DDECB05"),
    "sat": (r"mods\Wild Card Base INI Tweaks\Config\Scope Aim Tweaks.ini", 122,
            "B125BCBAD91D8A6635CDA76DA38E19AC8B684F1D91D63F8DE8BA5D061190E89A"),
    "efov": (r"mods\Wild Card Base INI Tweaks\Config\EFOV_Config.ini", 2460,
             "BB4A8848C5ECC4797ADB8AA659FC4D0BAB59D2E2662649BE886057362AAFA363"),
    # step c (D21, Part 1f item 2), read 2026-12-14
    "dcm": (r"mods\[NoDelete] MU Pad Tap\Config\Dynamic_Controller_Mod.ini", 1349,
            "5E8205CBCD8AA65DA078063431539F9DFADEB5E802FC1505D70423BBCC6BD913"),
}
# step pad (D23, Part 1g item 2): "[NoDelete] MU Pad Tap"'s six other installed files, put into the mod byte for byte
# while list step p switches MU Pad Tap off; (path inside the mod, source, size, SHA-256), read 2026-12-14
PAD_COPIES = (
    (r"Config\MUPadTap.ini", r"mods\[NoDelete] MU Pad Tap\Config\MUPadTap.ini", 706,
     "695691C9250A52C6E019C62A5EBFB46189AD599DDE322ED11EE37153F6490BAE"),
    (r"NVSE\plugins\Controller Support.ini", r"mods\[NoDelete] MU Pad Tap\NVSE\plugins\Controller Support.ini", 713,
     "65FAE989E3E6CA8BA7CD4DE3D30124138986742126EC31A48E040433A3C6325B"),
    (r"NVSE\plugins\scripts\gr_MUPadTap.txt", r"mods\[NoDelete] MU Pad Tap\NVSE\plugins\scripts\gr_MUPadTap.txt",
     2311, "3122B9D0BF45ABD19BAF971093E79D5BF67A7215A3211B5839BA0245039B905D"),
    (r"NVSE\plugins\scripts\gr_MUPadTapQS.txt", r"mods\[NoDelete] MU Pad Tap\NVSE\plugins\scripts\gr_MUPadTapQS.txt",
     1744, "93A577197A410EBE392420F6A2FC66C41DD8FB50D2587A6914D9FFCC175C5DB8"),
    (r"NVSE\user_defined_functions\MUPadTap\frame.txt",
     r"mods\[NoDelete] MU Pad Tap\NVSE\user_defined_functions\MUPadTap\frame.txt", 1041,
     "4A59C57DDA1D3E33A160024913DA666DCCD541C2F51D721E221E0B90662F5579"),
    (r"NVSE\user_defined_functions\MUPadTap\qs_frame.txt",
     r"mods\[NoDelete] MU Pad Tap\NVSE\user_defined_functions\MUPadTap\qs_frame.txt", 693,
     "5CBE03E6B64296A0DCFBF6C2FD01B1954ACCB93807CFCA7DD2457F836D7DAA67"),
)
# the four of PAD_COPIES that --pad-scripts off leaves out (D24's leg P4, Part 1h item 3): MU Pad Tap's scripts
PAD_SCRIPTS = (r"NVSE\plugins\scripts\gr_MUPadTap.txt", r"NVSE\plugins\scripts\gr_MUPadTapQS.txt",
               r"NVSE\user_defined_functions\MUPadTap\frame.txt", r"NVSE\user_defined_functions\MUPadTap\qs_frame.txt")
# the keys --pad sets to 0 in the made Dynamic_Controller_Mod.ini (D23's legs P1, P2, P3)
PAD_KEYS = {
    "rb": [("Buttons", "bLB"), ("Buttons", "hLB"), ("Buttons", "dLB"), ("Buttons", "bB")],
    "b": [("Buttons", "bB")],
    "rbh": [("Buttons", "bLB"), ("Buttons", "hLB"), ("Buttons", "dLB"), ("Buttons", "bB"), ("Options", "Hold_Active")],
}
# RB's pair and the timer stand in every made file (the user's wish, D23)
PAD_KEEP = (("Buttons", "bRB", "2"), ("Buttons", "bRBk", "100"), ("Buttons", "hRB", "2"), ("Buttons", "hRBk", "45"),
            ("Options", "Button_Timer", "13"))
# step back (D18): (group, path inside the mod, needs-on's winning file, size, SHA-256); found with tools/vfs_winners.py
# --profile "[NoDelete] MU Hardcore Performance Needs On" over the files of M.U.X. Series - Interface Overhaul and of
# Vanilla UI Extension, 2026-12-13 night: the paths each displaces, without the HUD pair (hud_main_menu.xml,
# vats_menu.xml) and MUX.ini
BACK = (
    # prefabs: 3
    ("prefabs", r"menus\prefabs\B42 RWMS\B42_RWMS.xml",
     r"mods\[ESP] [1k-] Realtime Weapon Modding System\menus\prefabs\B42 RWMS\B42_RWMS.xml", 12803,
     "32750760BBC0BF02A49FC87C227BB1C97EE7109CBB980A5764A7176043210914"),
    ("prefabs", r"menus\prefabs\B42Descriptions\B42DWorld.xml",
     r"mods\[ESP] [INI] [1k-] B42 Descriptions aka Pip-Info\menus\prefabs\B42Descriptions\B42DWorld.xml", 6522,
     "46AC2776FC91A32B975F98EFBDDF4C72A3CA4E1BB2864E2CBA0E7381EC68C0C4"),
    ("prefabs", r"menus\prefabs\JLM\JLM.xml",
     r"mods\[1k-] JAM - Just Assorted Mods\menus\prefabs\JLM\JLM.xml", 54460,
     "862C813424C33D1BD183F9B70D66C640071917670D4157972082B4CFB45F07E0"),
    # jdc: 7
    ("jdc", r"textures\Interface\JDC\JDCCircle.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCCircle.dds", 32896,
     "D8E1AC2605A7D013BC05121EEA9FCB508914A795EC9F3813B19CE9D37167C103"),
    ("jdc", r"textures\Interface\JDC\JDCCirclePrompt.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCCirclePrompt.dds", 16512,
     "7F0508E527685683085943AD656821F814B88AC7ACEFAE4DEDFC59FD20DD2878"),
    ("jdc", r"textures\Interface\JDC\JDCDefault.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCDefault.dds", 3200,
     "5C976F27E595F949222F565EF17FC734085FB86E15FE224B088DA24732A7798B"),
    ("jdc", r"textures\Interface\JDC\JDCDot.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCDot.dds", 1152,
     "BC4D52603ED0C8BF5E6DF77B72F25F3F6B5B08B7A147CF4DFC6D66DBE0CDB875"),
    ("jdc", r"textures\Interface\JDC\JDCDotBig.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCDotBig.dds", 1152,
     "7E61E9EAF2D41FB82AE8C737CCD5A8FACD4165D107BF7EF258FB7BB2CFD640C3"),
    ("jdc", r"textures\Interface\JDC\JDCVanilla.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCVanilla.dds", 16512,
     "7F8C51FD63C00FE01B6C9A6ED078C680B4B5DCF230673165084BBF1E8348D8D7"),
    ("jdc", r"textures\Interface\JDC\JDCVanillaPrompt.dds",
     r"mods\[1k] Clean Just Assorted Mods (JAM)\textures\Interface\JDC\JDCVanillaPrompt.dds", 16512,
     "66C7CC43084878AC77F36624E14F85BDFBF4D1F6657FDF4EBE3D2E2B44015FEF"),
    # vui: 30
    ("vui", r"Menus\barter_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\barter_menu.xml", 26375,
     "3190596934E03E2028225F43D5E2B766B8FE52051F335E33C9CA8D26228460C6"),
    ("vui", r"Menus\black_jack_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\black_jack_menu.xml", 7875,
     "6C0C8E020A36900475695A2630A60808D954184FF8CEFAC54D27493A31878C81"),
    ("vui", r"Menus\Chargen\char_gen_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Chargen\char_gen_menu.xml", 19014,
     "CF15EE4C3D78789A6A3BC63D420496F77789494B4F3470240BA9049516A4B8D0"),
    ("vui", r"Menus\companion_wheel_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\companion_wheel_menu.xml", 23987,
     "EBE52A3D8BCEF365D78085B03189E42BCFA668343F065B7B14788E6DF5D4EF59"),
    ("vui", r"Menus\container_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\container_menu.xml", 21019,
     "CBE5052B77D532E79045C4673005065B113396F96CA8A73DA20CA1AEEF80F431"),
    ("vui", r"Menus\Dialog\dialog_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Dialog\dialog_menu.xml", 10964,
     "9D5D12D01E1E99F37922BE35C8896F72AFB961935640DF61BC75D51C7AA15164"),
    ("vui", r"Menus\Dialog\texteditmenu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Dialog\texteditmenu.xml", 2667,
     "45C598F8ADD5E1E9FF4BCB62E7111336F3BF072B9912E8E4815925D843B6832D"),
    ("vui", r"Menus\globals.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\globals.xml", 6627,
     "A1AAD36C6CE3192A7BE53756A0EB963A06C7D3B1A03084FD6338DE19DAD0D27D"),
    ("vui", r"Menus\item_mod_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\item_mod_menu.xml", 10990,
     "8DD1D95FE3E9BCDCA2BE47DCAFEDE6DE82BC0E0C73DADC2A1D41CEE2DBFA2D77"),
    ("vui", r"Menus\levelup_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\levelup_menu.xml", 19033,
     "F6B0017B4841685413866D3B637A3CC2872D32321E1176B82C2970FE4EC62B36"),
    ("vui", r"Menus\lockpick_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\lockpick_menu.xml", 13209,
     "CA20699DFFB098FF5DC88FCA511E377F76D34D6B226DECB6D8BED262FF8335FA"),
    ("vui", r"Menus\Main\inventory_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Main\inventory_menu.xml", 22700,
     "0394F7825F988C36DC836555A3AB430A2BA38B9765B9EB05AE71DB50B0B07236"),
    ("vui", r"Menus\Main\map_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Main\map_menu.xml", 62172,
     "6AFDE70A9F023F7A093FD02D679E38AE9BCED0793DCA7458C903D9724DF6837A"),
    ("vui", r"Menus\Main\stats_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Main\stats_menu.xml", 108486,
     "1F92012FA1E387C2B7C5D974F07D3C6B16C5DD9313ABFE6AC0E1F7E867C8155E"),
    ("vui", r"Menus\message_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\message_menu.xml", 11163,
     "9D1EA1D4772EB723605CEFC4DFEC98B151752C86EEDC8FD36EB241BFFA57DFD5"),
    ("vui", r"Menus\Prefabs\card_info.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Prefabs\card_info.xml", 6531,
     "7C509953408AF9CB7FCBC16DB82B0AAFA37FBB0F0D20CFCD05A4A4D902DBF17E"),
    ("vui", r"Menus\Prefabs\item_stats_display.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Prefabs\item_stats_display.xml", 14244,
     "7453DC2DB1DCAC332EE143BA2984000DFA536A0D2A6B4B470AFC5A42C8D145DF"),
    ("vui", r"Menus\Prefabs\text_box.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Prefabs\text_box.xml", 14978,
     "D0C3CE9601004D5713F0ECC04EB891631CCCF7E8368CECB8253AC8C2E22E5E7B"),
    ("vui", r"Menus\Prefabs\VUI+\background.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Prefabs\VUI+\background.xml", 2685,
     "FC36A92BBAC688B4F840B57F3EC4C393ED1328E0AE633AEFD780FC41776202F7"),
    ("vui", r"Menus\Prefabs\VUI+\fonts.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Prefabs\VUI+\fonts.xml", 2722,
     "88D377E0B050A385329A796C92AFCBC3B90B50C2D205910D0D9E18FF0F213130"),
    ("vui", r"Menus\Prefabs\VUI+\settings.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Prefabs\VUI+\settings.xml", 4226,
     "D178D158CC1E45B3459AF8E5CD250385A35CE0F076605514D746315284242653"),
    ("vui", r"Menus\quantity_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\quantity_menu.xml", 8347,
     "D0549F6B8B34913C1418E0ABA7ECC5B0CE610B093633013B978710DEDC334EEC"),
    ("vui", r"Menus\recipe_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\recipe_menu.xml", 20798,
     "CC0BBFFDE5CDCC5A6036C51B2971D52CB09F9EDC14EB1F1128823BD7CDE28866"),
    ("vui", r"Menus\repair_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\repair_menu.xml", 19040,
     "CA76E75110CE6B485FA094A3C14D6674651D233286006772741029322AF8E2FF"),
    ("vui", r"Menus\repair_services_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\repair_services_menu.xml", 18730,
     "09CD192F2ADA125947EBB7B6B4466130C86A2A272592751B3F635E6ED970FC47"),
    ("vui", r"Menus\roulette_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\roulette_menu.xml", 8075,
     "4DD104F2C1D50053439909E17DB233DE2903CD32A825949678D26E9155BC54B1"),
    ("vui", r"Menus\sleep_wait_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\sleep_wait_menu.xml", 5129,
     "3923BE7D87E4E615E715F43F4AB8728761159D339787850E7621AEA6ADFABDF3"),
    ("vui", r"Menus\slot_machine_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\slot_machine_menu.xml", 7377,
     "C5A7B6EBE9FFBAE8AB474115EDB576066542B45223BBE32B4AB1B465E3F4BFC2"),
    ("vui", r"Menus\trait_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\trait_menu.xml", 10332,
     "A20CB8D0DB9CC128FB5BD10007F7BD5537C188ECD95FB08107D48768329F6321"),
    ("vui", r"Menus\tutorial_menu.xml",
     r"mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\tutorial_menu.xml", 12311,
     "F686501FB645F8642BA183E9090876EBB5EFFC8338A8F13B7F4D659CAA339749"),
)
BACK_GROUPS = ("prefabs", "jdc", "vui", "set")

# Modern Mode Hardcore INI Tweaks\Config\ccc_prefs.ini: the t1 build of ccc_prefs.ini must be these bytes
CCC_MODERN_SHA256 = "FC8244827F91DC7EE369A0F938B5F53C7C2731673E36218613A8B60EC18397A4"

P_MUX = r"Config\OX Toolkit\Mod Configuration\MUX.ini"
P_STEWIE = r"NVSE\Plugins\Tweaks\INIs\MU_MUX.ini"
P_CCC = r"Config\ccc_prefs.ini"
P_JM = r"Config\JustMods.ini"
P_SAT = r"Config\Scope Aim Tweaks.ini"
P_EFOV = r"Config\EFOV_Config.ini"
P_DCM = r"Config\Dynamic_Controller_Mod.ini"

STEWIE_TEXT = (
    "; MU (2026-12-13, docs/modern-into-needs-on.md, decision D4): M.U.X. holds the HUD and draws the weapon block\r\n"
    "; itself, so Stewie's armor condition label is off, as Modern Mode has it (Modern Mode Hardcore INI Tweaks,\r\n"
    "; nvse_stewie_tweaks.ini: bArmorConditionLabel = 0; the list's Wild Card file has 1).\r\n"
    "; Built by fixes/modern-settings/build.py; not edited by hand.\r\n"
    "\r\n"
    "\r\n"
    "[Tweaks]\r\n"
    "bArmorConditionLabel = 0\r\n")

STEPS = ("t1", "t2", "t3", "t4", "t5", "probe", "back", "c", "pad", "cure")
# the setting files of t1 and t2 that the group set of step back leaves out (MUX.ini holds needs-on's bytes already)
SET_PATHS = {P_STEWIE: "t1", P_CCC: "t1", P_JM: "t2"}
JDC_RANGE = {"min": (8, 16), "max": (24, 72), "width": (4, 8)}       # D5
PROCESSES = ("ModOrganizer.exe", "FalloutNV.exe", "nvse_loader.exe")


class Fail(Exception):
    pass


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()


# ---- key edits

def set_key(raw: bytes, section: str, key: str, value: str) -> bytes:
    """raw with the one line `key=...` of [section] set to value. The spacing around '=', the line end and every other
    byte are kept. Raises Fail when the section or the key is not there exactly once."""
    lines = raw.split(b"\n")
    secs = [i for i, ln in enumerate(lines) if ln.strip().lower() == f"[{section}]".lower().encode()]
    if len(secs) != 1:
        raise Fail(f"[{section}] stands {len(secs)} times, expected once")
    end = next((i for i in range(secs[0] + 1, len(lines)) if lines[i].strip().startswith(b"[")), len(lines))
    pat = re.compile(rb"^(\s*" + re.escape(key.encode()) + rb"\s*=\s*)([^\r]*?)(\s*)(\r?)$", re.IGNORECASE)
    hits = [i for i in range(secs[0] + 1, end) if pat.match(lines[i])]
    if len(hits) != 1:
        raise Fail(f"[{section}] {key} stands {len(hits)} times, expected once")
    m = pat.match(lines[hits[0]])
    assert m is not None
    lines[hits[0]] = m.group(1) + value.encode() + m.group(3) + m.group(4)
    return b"\n".join(lines)


def get_key(raw: bytes, section: str, key: str) -> str | None:
    """The value of `key` in [section], or None when the section or the key is not there exactly once."""
    lines = raw.split(b"\n")
    secs = [i for i, ln in enumerate(lines) if ln.strip().lower() == f"[{section}]".lower().encode()]
    if len(secs) != 1:
        return None
    end = next((i for i in range(secs[0] + 1, len(lines)) if lines[i].strip().startswith(b"[")), len(lines))
    pat = re.compile(rb"^\s*" + re.escape(key.encode()) + rb"\s*=\s*([^\r]*?)\s*\r?$", re.IGNORECASE)
    hits = [m for m in (pat.match(lines[i]) for i in range(secs[0] + 1, end)) if m]
    return hits[0].group(1).decode("latin1") if len(hits) == 1 else None


def edit(raw: bytes, changes: list[tuple[str, str, str]]) -> bytes:
    for sec, key, val in changes:
        raw = set_key(raw, sec, key, val)
    return raw


def idle_dcm(raw: bytes) -> bytes:
    """Dynamic Controller's settings file made idle (step c): Hold_Active and every key of [Buttons] whose name does
    not end in c or k (the action values; c is the control, k the key) set to 0, every other byte kept. Raises Fail
    when [Buttons] is not there once or holds no action key."""
    raw = set_key(raw, "Options", "Hold_Active", "0")
    lines = raw.split(b"\n")
    secs = [i for i, ln in enumerate(lines) if ln.strip().lower() == b"[buttons]"]
    if len(secs) != 1:
        raise Fail(f"[Buttons] stands {len(secs)} times, expected once")
    end = next((i for i in range(secs[0] + 1, len(lines)) if lines[i].strip().startswith(b"[")), len(lines))
    pat = re.compile(rb"^(\s*([A-Za-z]+)\s*=\s*)([^\r]*?)(\s*)(\r?)$")
    n = 0
    for i in range(secs[0] + 1, end):
        m = pat.match(lines[i])
        if not m or m.group(2).endswith((b"c", b"k")):
            continue
        n += 1
        lines[i] = m.group(1) + b"0" + m.group(4) + m.group(5)
    if not n:
        raise Fail("[Buttons] holds no action key")
    return b"\n".join(lines)


def pad_dcm(raw: bytes, pad: str) -> bytes:
    """Dynamic Controller's settings file for --pad (step pad): the keys of PAD_KEYS[pad] at 0, every other byte kept.
    Raises Fail when a named key is not there once, or when a key of PAD_KEEP does not hold its value afterwards."""
    out = edit(raw, [(sec, key, "0") for sec, key in PAD_KEYS[pad]])
    for sec, key, val in PAD_KEEP:
        got = get_key(out, sec, key)
        if got != val:
            raise Fail(f"--pad {pad}: [{sec}] {key} is {got!r} in the made file, expected {val}")
    return out


# ---- the build

def parse_steps(arg: str, jdc: list[int] | None) -> list[str]:
    steps = [s.strip() for s in arg.split(",") if s.strip()]
    bad = [s for s in steps if s not in STEPS]
    if bad:
        raise Fail(f"no step {bad}; the steps are {', '.join(STEPS)}")
    if "t1" not in steps and not (steps and set(steps) <= {"probe", "back"}) and \
            not ("probe" in steps and set(steps) <= {"probe", "cure"}):
        raise Fail("t1 must be named: the mod is on only where M.U.X. is (or the probe and back alone: start R, "
                   "the split legs; or the probe and cure alone: M1-0 of D28)")
    if ("t2" in steps) != (jdc is not None):
        raise Fail("--jdc goes with step t2, and t2 needs --jdc")
    if jdc is not None:
        lo, hi, wd = jdc
        for name, v in (("min", lo), ("max", hi), ("width", wd)):
            a, b = JDC_RANGE[name]
            if not a <= v <= b:
                raise Fail(f"--jdc {name} {v} is outside D5's range {a} to {b} (Hand up)")
        if lo >= hi:
            raise Fail(f"--jdc min {lo} is not below max {hi}")
    return steps


def parse_back(arg: str | None, steps: list[str]) -> list[str]:
    """The paths step back puts back, from --back's groups and paths (without case), in BACK's order and then
    SET_PATHS'. Raises Fail for --back without step back or the reverse, an unknown name, or a setting file whose
    step is not built (it is out already)."""
    if ("back" in steps) != bool(arg and arg.strip()):
        raise Fail("--back goes with step back, and back needs --back")
    if not arg:
        return []
    by_low = {rel.lower(): rel for _, rel, *_ in BACK}
    by_low.update({rel.lower(): rel for rel in SET_PATHS})
    want: set[str] = set()
    for item in (x.strip() for x in arg.split(",")):
        if not item:
            continue
        if item.lower() in BACK_GROUPS:
            g = item.lower()
            want |= set(SET_PATHS) if g == "set" else {rel for grp, rel, *_ in BACK if grp == g}
        elif item.lower().replace("/", "\\") in by_low:
            want.add(by_low[item.lower().replace("/", "\\")])
        else:
            raise Fail(f"--back {item!r} is neither a group ({', '.join(BACK_GROUPS)}) nor a path of one")
    for rel in sorted(want & set(SET_PATHS)):
        if SET_PATHS[rel] not in steps:
            raise Fail(f"--back {rel}: step {SET_PATHS[rel]} is not built, so the file is out already")
    return [rel for _, rel, *_ in BACK if rel in want] + [rel for rel in SET_PATHS if rel in want]


def parse_pad_scripts(arg: str | None, steps: list[str]) -> bool:
    """--pad-scripts: True for on (the default), False for off. Raises Fail for another value, or for the option
    without step pad."""
    if arg is None:
        return True
    if "pad" not in steps:
        raise Fail("--pad-scripts goes with step pad")
    if arg not in ("on", "off"):
        raise Fail(f"--pad-scripts {arg!r}: the values are on, off")
    return arg == "on"


def parse_pad(arg: str | None, steps: list[str]) -> str | None:
    """--pad's value for step pad (rb, b or rbh). Raises Fail for --pad without step pad or the reverse, another
    value, or pad and c in one build."""
    if ("pad" in steps) != (arg is not None):
        raise Fail("--pad goes with step pad, and pad needs --pad")
    if "pad" in steps and "c" in steps:
        raise Fail("steps pad and c are never built together (both make Dynamic_Controller_Mod.ini)")
    if arg is not None and arg not in PAD_KEYS:
        raise Fail(f"--pad {arg!r}: the values are {', '.join(PAD_KEYS)}")
    return arg


def parse_refresh(refresh: float | None, reload: float | None, candidate: int | None,
                  steps: list[str]) -> dict | None:
    """{refresh, reload, candidate} for the refresh of D26, or None without --refresh. Raises Fail for --refresh
    without step probe, --reload or --candidate without --refresh, a candidate other than 1 or 2, or seconds outside
    RF_RANGE (a --reload of 0 means none)."""
    if refresh is None:
        if reload is not None or candidate is not None:
            raise Fail("--reload and --candidate go with --refresh")
        return None
    if "probe" not in steps:
        raise Fail("--refresh goes with step probe")
    lo, hi = RF_RANGE["refresh"]
    if not lo <= refresh <= hi:
        raise Fail(f"--refresh {refresh} is outside {lo} to {hi} s")
    rl = reload or 0.0
    lo, hi = RF_RANGE["reload"]
    if rl and not lo <= rl <= hi:
        raise Fail(f"--reload {rl} is outside {lo} to {hi} s")
    cand = 1 if candidate is None else candidate
    if cand not in (1, 2):
        raise Fail(f"--candidate {cand}: the values are 1, 2 (fact 69)")
    return {"refresh": float(refresh), "reload": float(rl), "candidate": cand}


def parse_mode(mode: int | None, steps: list[str]) -> int | None:
    """The plugin's iMode for step cure (2 when not given), None without cure. Raises Fail for --mode without cure or
    a value outside CURE_MODES."""
    if "cure" not in steps:
        if mode is not None:
            raise Fail("--mode goes with step cure")
        return None
    m = 2 if mode is None else mode
    if m not in CURE_MODES:
        raise Fail(f"--mode {m}: the values are 0 (off), 1 (the log only), 2 (the cure), 3 (the probe and the cure)")
    return m


def parse_fix(fix: int | None, steps: list[str]) -> int | None:
    """The plugin's bFixEmptyTest for step cure (0 when not given), None without cure. Raises Fail for --fix without
    cure or a value other than 0 and 1."""
    if "cure" not in steps:
        if fix is not None:
            raise Fail("--fix goes with step cure")
        return None
    f = 0 if fix is None else fix
    if f not in (0, 1):
        raise Fail(f"--fix {f}: the values are 0 (off) and 1 (the fix at 0x8256D0 on, D29)")
    return f


def cure_ini(mode: int, fix: int = 0) -> bytes:
    """MUAnimList.ini for step cure, CRLF ends."""
    return ("; MU (2026-12-15, docs/modern-into-needs-on.md, D27 to D30): zMUAnimList.dll makes the game's lists of\r\n"
            "; animation files again at the main menu. iMode 0 off, 1 the log only, 2 the cure, 3 the probe and then the\r\n"
            "; cure; iMaxPasses the most passes of the cure; bWatch 1 runs mode 3's watch of the store from the plugin's\r\n"
            "; load; bFixEmptyTest 1 writes the right empty test of the list type at 0x8256D0 over the run of Stewie's\r\n"
            "; Tweaks 9.70, in every mode. Built by fixes/modern-settings/build.py; not edited by hand.\r\n"
            "[Main]\r\n"
            f"iMode={mode}\r\n"
            f"iMaxPasses={CURE_MAX_PASSES}\r\n"
            f"bWatch={CURE_WATCH}\r\n"
            f"bFixEmptyTest={fix}\r\n").encode("ascii")


def read_cure(folder: str) -> bytes:
    """The plugin's bytes from the staged folder. Raises Fail when the DLL is missing or is no PE file."""
    p = os.path.join(folder, P_CURE_DLL)
    if not os.path.isfile(p):
        raise Fail(f"no plugin {p}: run plugin\\build_animlist.cmd")
    raw = open(p, "rb").read()
    if raw[:2] != b"MZ":
        raise Fail(f"{p} is no DLL")
    return raw


def rf_text(v: float | int) -> str:
    return str(v) if isinstance(v, int) else f"{v:.2f}"


def refresh_values(raw: bytes) -> dict | None:
    """The three values the runner file carries, or None when a line is not there exactly once."""
    out = {}
    for name, var in RF_VARS.items():
        pat = re.compile(rb'^Player\.AuxVarSetFlt "' + re.escape(var.encode()) + rb'" (-?[\d.]+)\r?$', re.M)
        hits = pat.findall(raw)
        if len(hits) != 1:
            return None
        out[name] = int(hits[0]) if name == "candidate" else float(hits[0])
    return out


def read_refresh(folder: str, values: dict) -> dict[str, bytes]:
    """{path inside the mod: bytes} of REFRESH_FILES with CRLF ends, the runner file's three lines set to values.
    Raises Fail when a file is missing, the folder holds another file, or a value line is not there exactly once."""
    if not os.path.isdir(folder):
        raise Fail(f"no refresh folder {folder}")
    have = {os.path.relpath(os.path.join(r, n), folder).lower() for r, _, ns in os.walk(folder) for n in ns}
    extra = sorted(have - {f.lower() for f in REFRESH_FILES})
    if extra:
        raise Fail(f"the refresh folder holds files not in REFRESH_FILES: {extra}")
    out = {}
    for rel in REFRESH_FILES:
        p = os.path.join(folder, rel)
        if not os.path.isfile(p):
            raise Fail(f"no refresh file {p}")
        out[rel] = open(p, "rb").read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    raw = out[P_RF_RUNNER]
    for name, var in RF_VARS.items():
        pat = re.compile(rb'^(Player\.AuxVarSetFlt "' + re.escape(var.encode()) + rb'" )(-?[\d.]+)(\r?)$', re.M)
        if len(pat.findall(raw)) != 1:
            raise Fail(f"the refresh runner's line of {var} stands {len(pat.findall(raw))} times, expected once")
        raw = pat.sub(lambda m: m.group(1) + rf_text(values[name]).encode() + m.group(3), raw)
    out[P_RF_RUNNER] = raw
    return out


def read_back(root: str, paths: list[str]) -> dict[str, bytes]:
    """{path inside the mod: needs-on's winning bytes} for the paths of BACK; SET_PATHS are left to build()."""
    out = {}
    for grp, rel, src, size, h in BACK:
        if rel not in paths:
            continue
        p = os.path.join(root, src)
        if not os.path.isfile(p):
            raise Fail(f"no source file {p}")
        b = open(p, "rb").read()
        if len(b) != size or sha(b) != h.upper():
            raise Fail(f"{p} is not the file read on 2026-12-13: {len(b)} bytes, SHA-256 {sha(b)}")
        out[rel] = b
    return out


def read_sources(root: str, keys: list[str]) -> dict[str, bytes]:
    out = {}
    for k in keys:
        rel, size, h = SOURCES[k]
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            raise Fail(f"no source file {p}")
        b = open(p, "rb").read()
        if len(b) != size or sha(b) != h.upper():
            raise Fail(f"{p} is not the file read for SOURCES: {len(b)} bytes, SHA-256 {sha(b)}")
        out[k] = b
    return out


def read_probe(folder: str) -> dict[str, bytes]:
    """{path inside the mod: bytes} of the probe's files, with CRLF line ends. Raises Fail when a file of PROBE_FILES
    is missing or the folder holds another file."""
    if not os.path.isdir(folder):
        raise Fail(f"no probe folder {folder}")
    have = {os.path.relpath(os.path.join(r, n), folder).lower() for r, _, ns in os.walk(folder) for n in ns}
    extra = sorted(have - {f.lower() for f in PROBE_FILES})
    if extra:
        raise Fail(f"the probe folder holds files not in PROBE_FILES: {extra}")
    out = {}
    for rel in PROBE_FILES:
        p = os.path.join(folder, rel)
        if not os.path.isfile(p):
            raise Fail(f"no probe file {p}")
        out[rel] = open(p, "rb").read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return out


def read_pad(root: str) -> dict[str, bytes]:
    """{path inside the mod: bytes} of PAD_COPIES, each with the size and SHA-256 read on 2026-12-14."""
    out = {}
    for rel, src, size, h in PAD_COPIES:
        p = os.path.join(root, src)
        if not os.path.isfile(p):
            raise Fail(f"no source file {p}")
        b = open(p, "rb").read()
        if len(b) != size or sha(b) != h.upper():
            raise Fail(f"{p} is not the file read on 2026-12-14: {len(b)} bytes, SHA-256 {sha(b)}")
        out[rel] = b
    return out


def build(src: dict[str, bytes], steps: list[str], jdc: list[int] | None,
          probe: dict[str, bytes] | None = None, back: dict[str, bytes] | None = None,
          back_paths: list[str] | None = None, pad: str | None = None,
          pad_copies: dict[str, bytes] | None = None, pad_scripts: bool = True,
          refresh: dict[str, bytes] | None = None, cure: bytes | None = None,
          mode: int | None = None, fix: int | None = None) -> dict[str, bytes]:
    """{path inside the mod: bytes} for the named steps; pad_scripts False leaves PAD_SCRIPTS out of step pad;
    refresh (REFRESH_FILES as read_refresh makes them) goes in beside the probe; cure is the plugin's bytes, mode
    its iMode and fix its bFixEmptyTest (0 when None) for step cure."""
    out = {}
    if "cure" in steps:
        assert cure is not None and mode is not None
        out[P_CURE_DLL] = cure
        out[P_CURE_INI] = cure_ini(mode, fix or 0)
    if "t1" in steps:
        out[P_MUX] = src["mux"]
        out[P_STEWIE] = STEWIE_TEXT.encode("ascii")
        out[P_CCC] = edit(src["ccc"], [("Optional", "AntiOverlap", "1")])
    if "t2" in steps:
        assert jdc is not None
        lo, hi, wd = jdc
        out[P_JM] = edit(src["jm"], [("JDC", "JDCLengthMin", str(lo)), ("JDC", "JDCLengthMax", str(hi)),
                                     ("JDC", "JDCWidth", str(wd))])
    if "t3" in steps:
        out[P_SAT] = edit(src["sat"], [("SETTINGS", "bRadialBlur", "0"), ("SETTINGS", "bFadeInFromBlack", "0")])
    if "t5" in steps:
        out[P_EFOV] = edit(src["efov"], [("FOV", "Viewmodel", "80"), ("FOV", "Pipboy", "47"), ("FOV", "ISAdjust", "0"),
                                         ("ScopeSwitching", "Notifications", "1")])
    if "c" in steps:
        out[P_DCM] = idle_dcm(src["dcm"])
    if "pad" in steps:
        assert pad is not None and pad_copies is not None
        out[P_DCM] = pad_dcm(src["dcm"], pad)
        out.update({rel: b for rel, b in pad_copies.items() if pad_scripts or rel not in PAD_SCRIPTS})
    if "probe" in steps:
        assert probe is not None
        out.update(probe)
        if refresh:
            out.update(refresh)
    if "back" in steps:
        assert back is not None and back_paths is not None
        for rel in back_paths:
            if rel in SET_PATHS:
                del out[rel]
        out.update(back)
    return out


def needed(steps: list[str]) -> list[str]:
    k = ["mux", "ccc"] if "t1" in steps else []
    k += ["jm"] if "t2" in steps else []
    k += ["sat"] if "t3" in steps else []
    k += ["efov"] if "t5" in steps else []
    k += ["dcm"] if "c" in steps or "pad" in steps else []
    return k


def changed_lines(a: bytes, b: bytes) -> list[str]:
    la, lb = a.split(b"\n"), b.split(b"\n")
    if len(la) != len(lb):
        return [f"line count {len(la)} -> {len(lb)}"]
    return [f"line {i + 1}: {x.rstrip().decode('latin1')!r} -> {y.rstrip().decode('latin1')!r}"
            for i, (x, y) in enumerate(zip(la, lb)) if x != y]


def build_real(root: str, steps: list[str], jdc: list[int] | None, probe_dir: str = PROBE_DIR,
               back_paths: list[str] | None = None,
               pad: str | None = None, pad_scripts: bool = True, rf: dict | None = None,
               refresh_dir: str = REFRESH_DIR, mode: int | None = None,
               cure_dir: str = CURE_DIR, fix: int | None = None) -> tuple[dict[str, bytes], dict[str, bytes]]:
    src = read_sources(root, needed(steps))
    back = read_back(root, back_paths or []) if "back" in steps else None
    copies = read_pad(root) if "pad" in steps else None
    cure = read_cure(cure_dir) if "cure" in steps else None
    out = build(src, steps, jdc, read_probe(probe_dir) if "probe" in steps else None, back, back_paths, pad, copies,
                pad_scripts, read_refresh(refresh_dir, rf) if rf else None, cure, mode, fix)
    if P_CCC in out and sha(out[P_CCC]) != CCC_MODERN_SHA256:
        raise Fail(f"the built ccc_prefs.ini is not Modern's file: SHA-256 {sha(out[P_CCC])}")
    return src, out


def say(src: dict[str, bytes], out: dict[str, bytes]) -> None:
    base = {P_MUX: "mux", P_CCC: "ccc", P_JM: "jm", P_SAT: "sat", P_EFOV: "efov", P_DCM: "dcm"}
    back = {rel: s for _, rel, s, *_ in BACK}
    copies = {rel: s for rel, s, *_ in PAD_COPIES}
    for rel in sorted(out):
        b = out[rel]
        k = base.get(rel)
        if rel in back:
            how = f"put back: the bytes of {back[rel]}"
        elif rel in copies:
            how = f"the bytes of {copies[rel]}"
        elif rel == P_RF_RUNNER:
            v = refresh_values(b) or {}
            how = (f"the refresh's runner: at {v.get('refresh')} s after every load line, candidate "
                   f"{v.get('candidate')}, second load at {v.get('reload')} s (0: none)")
        elif rel in REFRESH_FILES:
            how = "the refresh's file"
        elif rel == P_CURE_DLL:
            how = (f"the cure's plugin: the bytes of {os.path.join('plugin', 'dist', 'MUAnimList', P_CURE_DLL)} "
                   f"(D30's name, after nvse_stewie_tweaks.dll)")
        elif rel == P_CURE_INI:
            how = (f"the cure's settings: iMode {get_key(b, 'Main', 'iMode')}, iMaxPasses "
                   f"{get_key(b, 'Main', 'iMaxPasses')}, bWatch {get_key(b, 'Main', 'bWatch')}, bFixEmptyTest "
                   f"{get_key(b, 'Main', 'bFixEmptyTest')}")
        elif k is None:
            how = "the probe's file" if rel in PROBE_FILES else "new"
        elif src[k] == b:
            how = f"the bytes of {SOURCES[k][0]}"
        else:
            how = f"{SOURCES[k][0]} with " + "; ".join(changed_lines(src[k], b))
        print(f"{rel}: {len(b)} bytes, SHA-256 {sha(b)[:16]}: {how}")


# ---- the mod folder

def installed(dst: str) -> dict[str, bytes]:
    out = {}
    for r, _, names in os.walk(dst):
        for n in names:
            rel = os.path.relpath(os.path.join(r, n), dst)
            if rel.lower() == "meta.ini":
                continue
            out[rel] = open(os.path.join(r, n), "rb").read()
    return out


def status(dst: str, out: dict[str, bytes]) -> int:
    if not os.path.isdir(dst):
        print(f"not installed: {dst}")
        return 1
    have = installed(dst)
    have_l = {k.lower(): k for k in have}
    diffs = []
    for rel, b in sorted(out.items()):
        k = have_l.get(rel.lower())
        if k is None:
            diffs.append(f"missing: {rel}")
        elif have[k] != b:
            diffs.append(f"differs: {rel} (installed {sha(have[k])[:16]}, build {sha(b)[:16]})")
    want = {r.lower() for r in out}
    diffs += [f"not of the build: {r}" for r in sorted(have) if r.lower() not in want]
    for x in diffs:
        print(x)
    k = have_l.get(P_RF_RUNNER.lower())
    v = refresh_values(have[k]) if k else None
    print("installed refresh: " + ("none" if not k else "unreadable" if v is None else
                                   f"at {v['refresh']} s after every load line, candidate {v['candidate']}, second "
                                   f"load at {v['reload']} s (0: none)"))
    kd, ki = have_l.get(P_CURE_DLL.lower()), have_l.get(P_CURE_INI.lower())
    ko = have_l.get(P_CURE_OLD.lower())
    if ko:
        print(f"old name in the mod: {ko} (the DLL's name before D30; it would load beside "
              f"{os.path.basename(P_CURE_DLL)}; an install deletes it)")
    print("installed cure: " + ("none" if not kd and not ki else
                                f"{os.path.basename(P_CURE_DLL)} {'SHA-256 ' + sha(have[kd])[:16] if kd else 'MISSING'}, "
                                f"mode {get_key(have[ki], 'Main', 'iMode') if ki else 'no ini'}, max passes "
                                f"{get_key(have[ki], 'Main', 'iMaxPasses') if ki else 'no ini'}, watch "
                                f"{get_key(have[ki], 'Main', 'bWatch') if ki else 'no ini'}, fix "
                                f"{get_key(have[ki], 'Main', 'bFixEmptyTest') if ki else 'no ini'}"))
    print("the installed mod is the build" if not diffs else f"the installed mod DIFFERS from the build: {len(diffs)}")
    return 0 if not diffs else 1


def install(dst: str, out: dict[str, bytes]) -> None:
    os.makedirs(dst, exist_ok=True)
    have = installed(dst)
    want = {r.lower() for r in out}
    for rel in sorted(have):
        if rel.lower() not in want:
            os.remove(os.path.join(dst, rel))
            print(f"deleted {rel}")
    for rel, b in sorted(out.items()):
        p = os.path.join(dst, rel)
        if os.path.isfile(p) and open(p, "rb").read() == b:
            print(f"unchanged {rel}")
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(b)
        print(f"wrote {rel}")
    for r in sorted((x[0] for x in os.walk(dst)), key=len, reverse=True):     # the deepest first
        if r != dst and not os.listdir(r):
            os.rmdir(r)
            print(f"removed the empty folder {os.path.relpath(r, dst)}")


def running() -> list[str]:
    try:
        txt = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    names = {ln.split('","')[0].strip('"').lower() for ln in txt.splitlines() if ln.strip()}
    return [p for p in PROCESSES if p.lower() in names]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--steps", required=True)
    ap.add_argument("--jdc", type=int, nargs=3, metavar=("MIN", "MAX", "WIDTH"))
    ap.add_argument("--back", help="step back: groups (prefabs, jdc, vui, set) and paths, comma-separated")
    ap.add_argument("--pad", help="step pad: rb, b or rbh (D23's legs)")
    ap.add_argument("--pad-scripts", help="step pad: on (default) or off, MU Pad Tap's four scripts left out (D24)")
    ap.add_argument("--refresh", type=float, help="with step probe: seconds after every load line (D26)")
    ap.add_argument("--reload", type=float, help="with --refresh: seconds after the first load line, once (D26)")
    ap.add_argument("--candidate", type=int, help="with --refresh: 1 (default) or 2, fact 69's order")
    ap.add_argument("--mode", type=int, help="with step cure: the plugin's iMode, 0 to 3 (default 2; D27, D28)")
    ap.add_argument("--fix", type=int, help="with step cure: the plugin's bFixEmptyTest, 0 (default) or 1 (D29)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--status", action="store_true")
    ap.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    ap.add_argument("--probe-dir", default=PROBE_DIR, help=argparse.SUPPRESS)
    ap.add_argument("--refresh-dir", default=REFRESH_DIR, help=argparse.SUPPRESS)
    ap.add_argument("--cure-dir", default=CURE_DIR, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    dst = os.path.join(a.root, "mods", MOD)
    try:
        steps = parse_steps(a.steps, a.jdc)
        back_paths = parse_back(a.back, steps)
        pad = parse_pad(a.pad, steps)
        pad_scripts = parse_pad_scripts(a.pad_scripts, steps)
        rf = parse_refresh(a.refresh, a.reload, a.candidate, steps)
        mode = parse_mode(a.mode, steps)
        fix = parse_fix(a.fix, steps)
        src, out = build_real(a.root, steps, a.jdc, a.probe_dir, back_paths, pad, pad_scripts, rf, a.refresh_dir,
                              mode, a.cure_dir, fix)
        for rel in back_paths:
            if rel in SET_PATHS:
                print(f"{rel}: put back: left out of the build (needs-on's file, where it has one, wins)")
        if a.status:
            return status(dst, out)
        say(src, out)
        if a.check:
            print("--check: nothing written")
            return 0
        r = running()
        if r:
            raise Fail(f"running now: {', '.join(r)}")
        install(dst, out)
        print(f"installed the build of {', '.join(steps)} into {dst}")
        return 0
    except Fail as e:
        print(f"STOP: {e}; nothing written")
        return 2


if __name__ == "__main__":
    sys.exit(main())

// Engine facts for FalloutNV.exe 1.4.0.525 (x86), as listed in docs/camera-design.md, "Engine facts used".
// Sources: MC = Modern Camera (xNVSE) 2.1 source (MIT), JIP = JIP LN NVSE source (GPL-3, facts only),
// xN = xNVSE source (facts only). None of them was checked in the game before the stage 0 probe.
//
// The exe's .text section is encrypted on disk (Steam stub), so these facts cannot be checked against the
// file. NVCombat checks what it can inside the running process at load (main.cpp, VerifySites) and logs it.
#pragma once

#include <windows.h>

typedef unsigned int UInt32;
typedef unsigned char UInt8;

namespace fnv {

const UInt32 kRuntime_1_4_0_525 = 0x040020D0;      // xN
const UInt32 kTextStart = 0x00401000;              // the exe's code section, from its section table
const UInt32 kTextEnd = 0x00FDE58B;

// ---- code
const UInt32 kSetCameraFOV = 0x00C52020;           // BSSceneGraph::SetCameraFOV(float, int, NiCamera*, int), thiscall (MC)
const UInt32 kSetLocalRotate = 0x0043FA80;         // NiAVObject::SetLocalRotate(const NiMatrix33*), thiscall (MC)
const UInt32 kSetLocalTranslate = 0x00440460;      // (MC)
const UInt32 kIsWeaponDrawn = 0x008A16D0;          // bool Actor::IsWeaponDrawn(), thiscall (MC)
const UInt32 kSiteWorldFov = 0x0094AF2E;           // UpdateCamera: call SetCameraFOV(player+0x670), every frame (MC)
const UInt32 kSiteViewmodelFov = 0x0094B4BE;       // UpdateCamera: call SetCameraFOV(player+0x678); left alone (MC)
const UInt32 kSiteTranslate = 0x0094BDC2;          // UpdateCamera: camera node position; left alone (MC)
const UInt32 kSiteRotate = 0x0094BDD5;             // UpdateCamera: camera node rotation, last write of the frame (MC)
// every other call of SetCameraFOV (MC, kOtherFovSites, without the viewmodel call)
const UInt32 kOtherFovSites[] = { 0x5C595C, 0x71091F, 0x713370, 0x86EB8B, 0x872B6B, 0x8747DF, 0x87486F, 0x874D28,
	0x8752BA, 0x8759F4, 0x875B92, 0x875E97, 0x875F0F, 0x95063D, 0xC51D67, 0xC5257F };
const int kOtherFovCount = sizeof(kOtherFovSites) / sizeof(kOtherFovSites[0]);

// ---- vtables (JIP class_vtbls.h) and virtual slots (JIP GameProcess.h, GameObjects.h)
const UInt32 kVtblPlayer = 0x0108AA3C;
const UInt32 kVtblHighProcess = 0x01087864;
const UInt32 kVirtSitSleepState = 0x214;           // TESObjectREFR::GetSitSleepState (MC calls it every frame)
const UInt32 kVirtGetWeaponInfo = 0x148;           // process; logged at load, not called
const UInt32 kVirtGetIsAiming = 0x404;             // process; logged at load, not called
const UInt32 kVirtIsWeaponOut = 0x454;             // process; logged at load, not called

// ---- globals
const UInt32 kPlayerPtr = 0x011DEA3C;              // PlayerCharacter* (MC, JIP)
const UInt32 kWorldGraphPtr = 0x011DEB7C;          // BSSceneGraph* of the world (MC)
const UInt32 kGraphCamera = 0xAC;                  //   its NiCamera* (MC)
const UInt32 kGraphFov = 0xBC;                     //   the camera's FOV (MC)
const UInt32 kChaseDistance = 0x011E0B5C;          // float, the third-person camera distance the wheel changes (MC)
const UInt32 kVanityFlag = 0x011E07B8;             // byte (MC)
const UInt32 kVatsMode = 0x011F2250 + 8;           // UInt32, 0 = no VATS (MC, xN)
const UInt32 kMenuVisible = 0x011F308F;            // byte array indexed by menu id (MC)
const UInt32 kMenuDialog = 0x3F1;
const UInt32 kInterfaceManagerPtr = 0x011D8A80;    // (MC)
const UInt32 kPipBoyMode = 0x4BC;                  //   0 closed, 2 opening, 3 open, 5 closing (MC, JIP)
const UInt32 kTimeGlobal = 0x011F6394;             // (JIP)
const UInt32 kSecondsPassed = 0x0C;                //   float, game seconds of this frame (JIP)
// byte: the console is open. The main loop stores it (the calls of 0x703D50 at 0x86E703 and 0x86E7EA are
// each followed by a write of AL here; 0x703D50 asks the console object 0x71B160 returns), and five places
// after them skip a block while it is set. Read from the process image on 2026-11-26; not seen in the game
// before the frame log column of version 8.
const UInt32 kConsoleOpen = 0x011DEA2E;

// ---- game settings: the value is at address + 4 (MC, JIP settings_enum.h)
const UInt32 kGS_OverShoulderPosX = 0x011CDC5C;
const UInt32 kGS_OverShoulderPosZ = 0x011CDC44;
const UInt32 kGS_VanityModeWheelMin = 0x011CDA94;
const UInt32 kGS_VanityModeWheelMax = 0x011CDE14;
const UInt32 kGS_VanityModeForceDefault = 0x011CD498;
const UInt32 kGS_ChaseCameraMax = 0x011CD568;
const UInt32 kGS_DefaultWorldFOV = 0x0120315C;
// Version 10: how far the engine may turn the player's shot toward the crosshair's point in third person,
// in degrees, on each axis. Read from the process image on 2026-11-27 (docs/camera-design.md, "Where a shot
// goes"): once per frame 0x964260 casts a ray from the camera position (player+0xDE0) along the scene
// camera's view axis, fAutoAimMaxDistance long, and stores where it ends at player+0xD30. When the player's
// projectile starts, 0x965620 (called at 0x9BD9E2 with the projectile, its place and its two angles) takes
// the angles from the projectile's place to that point, subtracts the projectile's own, limits each
// difference to this setting (third person: player+0x64B; fAutoAimMaxDegrees in first person) and adds it.
// The image names the setting at one code place only, 0x966576.
const UInt32 kGS_AutoAimMaxDegrees3rdPerson = 0x011CE780;

// ---- PlayerCharacter (JIP GameObjects.h; MC for the view flags)
// The scale (version 9), read from the process image on 2026-11-27: the game's GetScale (0x567400, thiscall
// on a reference) loads the float at +0x3C, takes the base form (0x7AF430 returns +0x20) and its type byte
// (0x401170 returns +4), and multiplies by the NPC record's float at +0x1F4 (0x944300) for type 0x2A, by
// the creature record's float at +0x13C (0x567470) for type 0x2B.
const UInt32 kRefBaseForm = 0x20;                  // TESForm*
const UInt32 kRefHeading = 0x2C;                   // float, radians, clockwise from north (+y)
const UInt32 kRefPos = 0x30;                       // float[3]
const UInt32 kRefScale = 0x3C;                     // float: the reference's own scale; SetScale writes it
const UInt32 kActorProcess = 0x68;                 // BaseProcess*
const UInt32 kActorLifeState = 0x108;              // UInt32, 0 = alive
// Version 39 (F7, "Open after 0.38.0", item 2, step 1): the killer Actor::Kill (0x89D900) stores, its first argument
// (Actor*, or the commander 0x8D8520 gives for it), at 0x89E79F (also 0x89DAAC on the queued path, 0x89F33E for the
// player). Read in the game's image, 2026-12-19. An actor of the base: its TESFullName is at +0xD0 in TESNPC and in
// TESCreature (the classes' RTTI base descriptors; ActorValueOwner at +0x100 there is kBaseAvComponent), the name a
// BSString at its +4 (char* first).
const UInt32 kActorKiller = 0xC0;
const UInt32 kBaseFullName = 0xD0 + 4;
const UInt32 kPcThird = 0x64A;                     // byte: third person
const UInt32 kPc64B = 0x64B;
const UInt32 kPcWantThird = 0x64C;                 // byte: the view the engine is moving to
const UInt32 kPcScope = 0x64F;                     // byte: scope view; the Pip-Boy raises it too (MC)
const UInt32 kPcWorldFov = 0x670;                  // float
const UInt32 kPcFirstFov = 0x674;                  // float
const UInt32 kPcControls = 0x680;                  // byte: disabled control flags
const UInt32 kPcAimPoint = 0xD30;                  // float[3]: where the crosshair's ray ended in this frame; the engine
                                                   //   turns a shot toward it (version 10; written at 0x964A92)
const UInt32 kPcCam3rd = 0xD58;                    // float[3]: JIP calls it the third-person camera position; in the
                                                   //   probe it held the over-shoulder offset (PosX, 0, PosZ)
const UInt32 kPcCam1st = 0xDD4;                    // float[3]: first-person camera position
const UInt32 kPcCamPos = 0xDE0;                    // float[3]: camera position
const UInt32 kPcSightNode = 0xE34;                 // NiNode*: iron sight node

// ---- HighProcess (JIP GameProcess.h)
const UInt32 kProcLevel = 0x28;                    // UInt32, 0 = high process
const UInt32 kProcWeaponInfo = 0x114;              // ContChangesEntry*: +8 is the form
const UInt32 kProcWantWeaponOut = 0x134;           // byte
const UInt32 kProcWeaponOut = 0x135;               // byte
const UInt32 kProcKnocked = 0x13C;                 // signed byte, 0 = standing
const UInt32 kProcSitSleep = 0x13D;                // byte
const UInt32 kProcAiming = 0x228;                  // byte
// Version 11: the current animation action, a signed 16-bit value, -1 for none (JIP's field and names: 0
// equip, 1 unequip, 2 to 6 the attack actions, 7 block, 8 recoil, 9 reload). Read from the process image on
// 2026-11-28: the getter at 0x8DA230 is "movsx eax, word ptr [ecx + 0x2EC]", and 0x8FE64B stores -1 there
// when the process is set up. The values were not seen in the game before version 11's frame log column.
const UInt32 kProcAnimAction = 0x2EC;
const int kAnimActionAttackFirst = 2;
const int kAnimActionAttackLast = 7;

// ---- forms (JIP GameForms.h)
const UInt32 kFormType = 0x04;                     // byte
const UInt32 kFormRefId = 0x0C;
const UInt8 kFormTypeWeapon = 0x28;
const UInt8 kFormTypeNpc = 0x2A;
const UInt32 kNpcHeight = 0x1F4;                   // float: the NPC record's height, a factor on the scale
const UInt32 kWeapType = 0xF4;                     // byte, eWeaponType
const UInt32 kWeapFlags1 = 0x100;                  // byte; 0x4 = has scope (built in only if flags2 lacks 0x2000)
const UInt32 kWeapSightFov = 0x110;                // float
const UInt32 kWeapFlags2 = 0x12C;                  // UInt32; 0x2000 = the scope comes from a weapon mod

// ---- camera node (MC)
const UInt32 kNodeRotate = 0x34;                   // float[9], row-major; column 0 right, 1 view direction, 2 up
const UInt32 kNodeTranslate = 0x58;                // float[3]

// ---- movement (docs/movement-design.md, "Engine facts used"). RH = read here: from the process image of
// 2026-11-25 with tools/fnv_mem.py. JIP names the fields.
//
// The speed formula for people. Both are cdecl with seven 32-bit arguments and a float result (RH):
//   walk 0x647D10 (owner, weapon, armor, sneaking, holstered, isCharacter, overencumbered)
//   run  0x647F00 (owner, weapon, armor, holstered, isCharacter, sneaking, overencumbered)
// owner is the actor's ActorValueOwner (actor + 0xA4); weapon and armor are forms or null. The run formula
// calls the walk formula and multiplies by fMoveRunMult. The two-hand penalty needs a weapon and holstered
// false; fMoveNoWeaponMult needs holstered and isCharacter.
const UInt32 kWalkFormula = 0x00647D10;
const UInt32 kRunFormula = 0x00647F00;
const UInt32 kSiteWalkFormula = 0x00885B88;        // in Actor::CalculateWalkSpeed (0x885A50; Character and player)
const UInt32 kSiteRunFormula = 0x00885D24;         // in Actor::CalculateRunSpeed (0x885BF0)
const UInt32 kGetWalkSpeed = 0x00884DC0;           // float Actor::GetWalkSpeed(), thiscall: the cached value (RH)
const UInt32 kGetRunSpeed = 0x00884EB0;
const UInt32 kPickAnimations = 0x00895110;         // Actor::PickAnimations, thiscall (RH)
const UInt32 kPickSites[] = { 0x888588, 0x8EF2AE, 0x8FEA2A, 0x8FEB3D, 0x8FEBED, 0x921A88, 0x92258D, 0x94006C,
	0x9400B0, 0x9426AE, 0x94753A, 0x971C20 };       // every call of it; 0x9426AE is in the player's control function
const int kPickCount = sizeof(kPickSites) / sizeof(kPickSites[0]);
// the speed reads inside PickAnimations (actor in ECX, float result); 1 = the call reads the run speed
const UInt32 kSpeedReadSites[] = { 0x896BFD, 0x896C0D, 0x896C6E, 0x896F7A, 0x896F8A };
const UInt8 kSpeedReadIsRun[] = { 0, 1, 0, 1, 0 };
const int kSpeedReadCount = sizeof(kSpeedReadSites) / sizeof(kSpeedReadSites[0]);
// looked at for the load log only, never patched
const UInt32 kSiteMovementSpeed = 0x00941B60;      // control function: Actor::GetMovementSpeed; xNVSE's hook (xN)
const UInt32 kSitePaceA = 0x00896FF6;              // PickAnimations: AnimData::SetMovementSpeedMult (0x8950F0)
const UInt32 kSitePaceB = 0x00897136;
const UInt32 kSetMovementSpeedMult = 0x008950F0;
const UInt32 kActorMove = 0x008A62B0;              // Actor::Move, vtable +0x250 of all three actor classes

const UInt32 kVtblCharacter = 0x01086A6C;          // (JIP; holds 0x885A50 at +0x458, RH)
const UInt32 kVtblPlayerMover = 0x0109297C;        // (JIP; RH)
const UInt32 kVtblActorMover = 0x0109223C;
const UInt32 kVirtSetMovementFlags = 0x0C;         // mover: void SetMovementFlags(UInt32 word), thiscall (RH)
const UInt32 kVirtCalcWalkSpeed = 0x458;           // actor
const UInt32 kVirtCalcRunSpeed = 0x45C;
const UInt32 kVirtMove = 0x250;
// actor: void SetRotation(float heading), thiscall. Actor's is 0x8A6A00 for the player and for people:
// it does nothing while the actor sits or sleeps, else it calls 0x931B60, which brings the angle into
// 0 to 2 pi and writes the heading. The engine's own look code calls this virtual (0x9447E6). (JIP; RH)
// When it does nothing (RH, 2026-11-28): 0x8A6A00 passes the angle on only while the life state is 0 or 4,
// and 0x931B60 returns at once when the actor's virtual +0x230 is true (0x884560: the process's virtual
// +0x40C is not zero; in version 14's play that was the frame the knocked state became 1). So a player who
// is knocked down or not alive keeps the heading, whatever is passed. Version 15 reads the heading back.
const UInt32 kVirtSetRotation = 0x2C4;
const UInt32 kActorSetRotation = 0x008A6A00;
// Turn by an angle (RH, 2026-11-28): 0x931D30, thiscall (actor, float angle), twelve direct callers; the look
// code's is 0x945F90 (the mouse and the stick, player standing). It calls the actor's virtual +0x2BC (one
// stack argument, 0; float result: for the player 0x953F20, the heading plus the seated rotation in 0 to
// 2 pi), adds the angle and passes the sum to the virtual +0x2C4 above. The call of +0x2BC is the eight
// bytes at 0x931D43: mov eax, [edx + 0x2BC]; call eax, with the actor in ECX and its vtable in EDX.
const UInt32 kTurnByAngle = 0x00931D30;
const UInt32 kSiteTurnByLook = 0x00931D43;
const UInt32 kVirtLookHeading = 0x2BC;
const UInt8 kTurnByLookBytes[8] = { 0x8B, 0x82, 0xBC, 0x02, 0x00, 0x00, 0xFF, 0xD0 };
// A talk's start and end for the player (RH, 2026-11-28; version 14): 0x961D90, the player's virtual +0x278,
// thiscall (player, bool start). The dialogue menu calls it with 1 when a talk starts (0x761D72, before it
// puts the player in first person and turns the view to the speaker) and with 0 when the talk ends
// (0x76227F). With 1 it copies the seated rotation into the float at 0x11E0D60, with 0 it copies that float
// back into the seated rotation; then it calls the actor's part, 0x933890 (thiscall, the same bool), at
// 0x961DCF. Nothing else in the exe reads or writes 0x11E0D60.
const UInt32 kPlayerTalk = 0x00961D90;
const UInt32 kSiteTalkActor = 0x00961DCF;
const UInt32 kActorTalk = 0x00933890;
const UInt32 kTalkSeatKept = 0x011E0D60;           // float: the seated rotation as it was when the talk started
// A seat taken by the player (RH, 2026-11-28; version 15). 0x5098C0 is thiscall (player), no arguments, 22
// bytes: it writes zero into the seated rotation and does nothing else. Six callers. The furniture's
// activation, 0x5095B0, calls it for a standing player who takes a seat (not a bed) at 0x509849, between
// 0x950340 (third person for the seat) and 0x953D80 (the package that sits the player down), and at 0x509869
// for a seated player who stands up. 0x925E55, 0x925ED6, 0x927B5D and 0x928868 stand in the process's
// furniture code, where a sit ends or fails.
const UInt32 kSeatZero = 0x005098C0;
const UInt32 kSiteSeatZero = 0x00509849;

// movement word (JIP; use RH)
const UInt32 kMoveDirections = 0x0F;               // 1 forward, 2 backward, 4 left, 8 right
const UInt32 kMoveRunning = 0x200;
const UInt32 kMoveSneaking = 0x400;
const UInt32 kMoveSwimming = 0x800;
const UInt32 kMoveFlying = 0x2000;
const UInt8 kControlsMovement = 0x01;              // player +0x680: the movement controls are disabled (xN)
// The pad (RH, 2026-11-30, from the image of 2026-11-25; version 20). The control function has two ways to
// build the word. The keys' way (from 0x941983) sets 0x40 in every word. The pad's way (0x9413CF to 0x94197E,
// taken while 0x4B71D0 returns true) sets no 0x40 and one direction bit: forward or backward when
// |y x fForwardBias| > |x| (the setting 0x11E0B94, 1.7), else left or right. It reads the left stick through
// 0xA23390 (values 7 and 8), zeroes an axis whose absolute value is under 7849 and cuts the rest to whole
// hundredths of the full push (0x941147 to 0x9411CF). After the mover's call the control function gives the
// mover a vector (0x94280B, PlayerMover +0x88): on the pad the stick's x and y times the speed. The mover's
// update (0x9E9E50, the mover's virtual +0x14, called at 0x942830) takes the animation's travel of the frame
// and, when the word has a direction, the vector is not zero and 0x40 is clear, turns that travel into the
// vector's direction as seen from the body (0x9E9F92 to 0x9EA05F; the test of 0x40 is at 0x9EA02D, and no
// other code in the exe tests that bit of the player's word). So a pad word moves the character along the
// stick, whatever direction bit it carries, and a word with 0x40 moves it along its direction bits.
const UInt32 kMoveKeyboard = 0x40;                 // the keys made the word; clear in a word the stick made
// 0xA23390 (thiscall on the input object, pad index, value index) returns for 7 and 8 the 16-bit values at
// 0x11F35B0 and 0x11F35B2 while the byte at 0x11F35C8 is not zero (0xA23401 to 0xA2342B), else 0: the left
// stick's x (right is positive) and y (forward is positive) of the pad state the engine read this frame.
const UInt32 kPadPresent = 0x011F35C8;             // UInt8: the engine holds a pad state
const UInt32 kPadLeftX = 0x011F35B0;               // SInt16
const UInt32 kPadLeftY = 0x011F35B2;               // SInt16
// The three instructions of 0xA23390 that name them: movzx eax, byte ptr [0x11F35C8]; movsx eax, word ptr
// [0x11F35B0]; movsx eax, word ptr [0x11F35B2]. The plugin reads the stick only when it finds them there
// and the function starts with push ebp.
const UInt32 kPadRead = 0x00A23390;
const UInt32 kPadReadPresent = 0x00A23401;
const UInt32 kPadReadX = 0x00A2340C;
const UInt32 kPadReadY = 0x00A23422;
const UInt8 kPadReadPresentBytes[7] = { 0x0F, 0xB6, 0x05, 0xC8, 0x35, 0x1F, 0x01 };
const UInt8 kPadReadXBytes[7] = { 0x0F, 0xBF, 0x05, 0xB0, 0x35, 0x1F, 0x01 };
const UInt8 kPadReadYBytes[7] = { 0x0F, 0xBF, 0x05, 0xB2, 0x35, 0x1F, 0x01 };
const UInt32 kPlayerMoverVector = 0x88;            // PlayerMover: three floats, set at 0x94280B (RH)

const UInt32 kActorAvOwner = 0xA4;                 // the ActorValueOwner inside an actor (RH)
// float thiscall(ActorValueOwner*, UInt32 actorValue), one stack argument (RH, 2026-11-26): calls the owner's
// virtual +0xC with the code (the current value, with chems, clothes and implants), then 0x66F190, which
// cuts the value by the actor value's kind: a SPECIAL value to 1 to 10, a skill to 0 to 100. Stewie's
// Tweaks 9.70 calls it with the formula's owner and code 10 for its own Agility rule (its DLL, offset 0x72C0).
const UInt32 kGetActorValueCut = 0x0066EF50;
const UInt32 kAV_Agility = 10;
const UInt32 kActorMover = 0x190;                  // ActorMover* (JIP; RH)
const UInt32 kMoverWord = 0x3C;                    //   ActorMover: the word GetMovementFlags returns (RH)
const UInt32 kPlayerMoverWord = 0x94;              //   PlayerMover: the same for the player (RH)
const UInt32 kPcAnimData1st = 0x690;               // AnimData* of the first-person body (JIP)
const UInt32 kPcSeatedRotation = 0x6E4;            // float, added to the heading the camera reads (JIP; RH)
const UInt32 kProcCachedValues = 0x2C;             // BaseProcess: CachedValues* (JIP; RH)
const UInt32 kCachedWalkSpeed = 0x38;              //   float
const UInt32 kCachedRunSpeed = 0x3C;               //   float
const UInt32 kCachedFlags = 0x44;                  //   UInt32; a clear bit makes the engine calculate again (RH)
const UInt32 kCachedSpeedBits = 0x3000;            //   0x1000 walk, 0x2000 run (JIP's SetSpeedMult clears both)
const UInt32 kProcCharCtrl = 0x138;                // MiddleHighProcess: bhkCharacterController* (JIP)
const UInt32 kCtrlState = 0x3F0;                   //   hkpCharacterContext +0x10: 0 on ground, 1 jumping, 2 in air (JIP)
const UInt32 kCtrlVelocity = 0x4F0;                //   hkVector4, Havok units (JIP)
const UInt32 kProcAnimData = 0x1C0;                // MiddleHighProcess: AnimData* (JIP)
const UInt32 kAnimSpeedMult = 0x10C;               //   float movementSpeedMult: the animation's pace (JIP; RH)

const UInt32 kOrbitPitch = 0x011E0B58;             // float: added to the camera's pitch (RH)
const UInt32 kOrbitYaw = 0x011E0B60;               // float: added to the camera's yaw; the vanity camera's angle (RH)
const UInt32 kLookPitch = 0x011E0764;              // float: the pitch UpdateCamera stored this frame (RH)
const UInt32 kLookHeading = 0x011E076C;            // float: the heading UpdateCamera stored this frame (RH)
// Version 17 (RH, 2026-11-29, from the image of 2026-11-25): UpdateCamera stores it first of all, at 0x94AE88,
// from the player's virtual +0x2BC (the heading plus the seated rotation), before the world FOV call at
// 0x94AF2E where the plugin's camera frame starts. Everything after that call reads the global, not the
// player: 0x94B12D (first person), 0x94B4DB (third person, added to the orbit yaw) and 0x94B89C. So a value the
// plugin writes there in its camera frame is the yaw of this frame's camera. Two more places store it the same
// way, outside UpdateCamera: 0x9468EE (in the function at 0x9466D0, not read) and 0x953AA8 (in 0x953060, the
// turn of the view to a talk's speaker). 0x945CCF in the control function names it too (not read).

// ---- the engine's group strategies (version 21). All of it RH, read on 2026-12-01 from the image of
// 2026-11-25 (docs/feature-plan.md, F3, "The engine's squad layer"); nothing of it was run in the game.
// Every combat group (the allies of one fight; CombatController +0x80) can run one of four strategies, made
// once and kept in a table at 0x011F18B4: 0 fall back, 1 advance, 2 flank, 3 ambush. A strategy gives members
// a role (1 flank, 2 fall back, 3 ambush, 4 advance), the role is the planner's world state property 0x13
// (0x9AAC45), and the goals Flank, FallBack, Ambush and Advance ask for that role (0x984EE0 and the
// constructors beside it). The controller clears a member's role when the plan made for it is done (0x97DEAA).
// 0x98D1A0 (thiscall, the group; called once, at 0x9861A1) picks a strategy every 5 s through 0x9900F0 and
// asks the running one every 1 s whether it goes on. 0x9900F0 returns 0 at once while the INI setting
// bDisableCombatGroupStrategies:Combat is not 0, and the exe builds that setting as 1 (0xFAB3F0): in the game
// as shipped no group strategy runs. The console's ForceGroupStrategy (fgs, 0x5D67F0) starts one without
// asking the setting.
const UInt32 kIniNoGroupStrategies = 0x011F18D8;   // the setting: vtable, value (+4, a byte), name (+8)
const UInt32 kIniValue = 4, kIniName = 8;
const char kIniNoGroupStrategiesName[] = "bDisableCombatGroupStrategies:Combat";
const UInt32 kGroupUpdateStrategy = 0x0098D1A0;    // void CombatGroup::UpdateStrategy(), thiscall
const UInt32 kSiteGroupUpdateStrategy = 0x009861A1;
// The start tests of Flank (0x9908B0) and Ambush (0x990C40) need "the highest detection level any member has
// of its target" above 0 and read it through 0x990570 (thiscall, the group's info block; returns an int). The
// function that fills it, 0x9905A0, compares with the wrong sign: at 0x990626 `cmp edx, [ecx+0x10]; jge` is
// "if (v < max) max = v" with max started at INT_MIN, so the value stays INT_MIN and neither strategy can
// start by itself. The plugin does not change that function; it stands at the two calls.
const UInt32 kGroupInfoMaxDetection = 0x00990570;
const UInt32 kGroupInfoMaxCompare = 0x00990626;
const UInt8 kGroupInfoMaxCompareBytes[] = { 0x3B, 0x51, 0x10, 0x7D, 0x09 };
const UInt32 kSiteFlankMaxDetection = 0x009908FB;
const UInt32 kSiteAmbushMaxDetection = 0x00990C7A;
const UInt32 kInfoGroup = 0x00;                    // the info block's first word: the group
const UInt32 kGroupTargets = 0x08;                 // array of the group's targets
const UInt32 kGroupMembers = 0x18;                 // array of 0x14-byte entries (0x6B3160): actor, role, ...
const UInt32 kArrayData = 4, kArrayCount = 8;
const UInt32 kMemberSize = 0x14, kMemberActor = 0, kMemberRole = 4;
const UInt32 kGroupStrategy = 0x28;                // the running strategy, or 0
const UInt32 kGroupStrategyForced = 0x2C;          // byte: started by ForceGroupStrategy; nothing is picked meanwhile
const UInt32 kStrategyType = 4;
const UInt32 kVirtCombatController = 0x428;        // Actor: CombatController*, 0 outside combat (0x9905E9)
const UInt32 kControllerProcedure1 = 0x84;         // CombatProcedure*; the class is the vtable
const UInt32 kControllerProcedure2 = 0x88;
const UInt32 kControllerState = 0x9C;              // CombatState* (0x22C bytes, made at 0x997600)
const UInt32 kStateRangeAll = 0x58;                // float: the longest reach of any weapon carried
const UInt32 kStateRangeGun = 0x5C;                //   float: of combat weapon classes 0 and 1 only (guns and thrown weapons,
                                                   //   0x522C80). A member with +0x5C below +0x58 goes into the strategies'
                                                   //   second list (0x990480): his longest reach is a melee weapon's, a
                                                   //   grenade's or a mine's
const UInt32 kStateDetection = 0x6C;               // int: detection level of the target, -100 .. 100; -1 before the first read
const UInt32 kStateLastSeen = 0x84;                // float[3]: where the target was last seen
const UInt32 kStateOut = 0x1C8;                    // byte: not counted as a member by the strategies (0x9B73B0)
// The pick (version 22; RH, read on 2026-12-01 from the same image). 0x9900F0 walks the table from 0 to 3. An
// entry that is the group's running strategy ends the walk: the running one stays. Any other entry is asked
// its start test (virtual +0, thiscall (group, info), returns a byte, ret 8); the first that passes has every
// member's role cleared (0x98A3C0) and is started (virtual +4). So a strategy earlier in the table replaces a
// running one that stands later: Advance (1) starts in front of Flank (2) whenever every member detects its
// target, and can end a running flank at any pick. The group then keeps the type and the time of the pick
// (+0x40, +0x44) at every pick that returned a strategy, also the running one; the start tests' "not in the
// last N seconds" (0x98A470) reads those two, so it counts from the last pick at which the strategy ran, and
// passes at once when the last strategy was another one. A running strategy is asked every 1 s whether it
// goes on (virtual +8): Advance while a member has role 4 (0x990EC0), Flank while a member has role 1, and it
// takes the role from a flanker with an enemy within the distance at 0x1050B98 (0x990AC0). The info block
// (made at 0x990320 for one pick) fills its three values at the first read (+8 the two sides stand among each
// other, +0xC the lowest and +0x10 the highest detection level), so a start test asked twice in one pick
// reads the same values and writes nothing else.
// The strategies are objects on the heap (8 bytes: vtable, type); their vtables, each with three entries:
const UInt32 kStrategyTable = 0x011F18B4;          // four pointers, by type: fall back, advance, flank, ambush
const UInt32 kVtblStrategyFlank = 0x0108D93C;      // 0x9908B0, 0x990930, 0x990AC0
const UInt32 kVtblStrategyAdvance = 0x0108D97C;    // 0x990D60, 0x990E70, 0x990EC0
const UInt32 kStrategyFlankCanStart = 0x009908B0;
const UInt32 kStrategyAdvanceCanStart = 0x00990D60;
const int kStrategyTypeAdvance = 1, kStrategyTypeFlank = 2;
// The pick's info block and the first pick (version 23; RH, read on 2026-12-01 from the same image after the
// crash of step 4, fight E: docs/feature-plan.md, F3, "After step 4").
// 0x98D1A0 does nothing for a group of one member but clear its strategy and set the pick's timer (+0x30:
// start, length) to "due". So a group's first pick comes in the update in which it gets its second member,
// and a group whose members join one by one makes that pick as a pair: Flank (three or more) cannot start
// then, Advance can, and a running Advance ends the walk at every later pick (step 4, fight D: the pair
// advanced 2 s into the fight, the third man joined 1 s later, no flank for the whole fight).
// The info block (0x38 bytes, made at 0x990320 for one pick and once more in 0x9862E0, the console's
// ForceGroupStrategy) walks every member of the group: actor -> virtual +0x428 -> controller +0x9C -> state
// +0x1C8, with no test of the controller or the state. A member whose state's byte +0x1C8 is 0 is counted
// (+4) and goes into the first list (+0x18: his longest reach is a gun's) or the second (+0x28). Flank's start
// test asks for a count of 3 and a first list of 1, Advance's for a first list of 2.
// PlayerCharacter's virtual +0x428 returns 0 (0xACBB70: xor eax, eax; ret): the player has no combat
// controller. So the pick of a group that holds the player and one more member reads [0 + 0x9C] and the game
// crashes (0x58615A, called from 0x9903EB). Teammates are members of the player's group. The console's
// ForceGroupStrategy on a member of such a group takes the same way.
const UInt32 kGroupInfoMake = 0x00990320;          // named for the reader; the plugin does not call it
const UInt32 kInfoCount = 0x04;                    // int: members whose state is not "out"
const UInt32 kVirtStrategyGoesOn = 0x08;           // bool (group), thiscall, ret 4; asked every 1 s while the strategy runs
const UInt32 kStrategyAdvanceGoesOn = 0x00990EC0;  // true while a member has role 4 (0x98A410)
// "The two sides stand among each other": bool, thiscall on the group, no argument (0x989E18: ret). It takes
// the place of every member and of every target (virtual +0x1F4) and compares the two clouds; it writes
// nothing outside its frame. Flank's start test reads it through the info block (0x9904C0, kept at +8). The
// plugin calls it only while it starts with the bytes below.
const UInt32 kGroupSidesMixed = 0x009899A0;
const UInt8 kGroupSidesMixedBytes[] = { 0x55, 0x8B, 0xEC, 0x81, 0xEC, 0x04, 0x01, 0x00, 0x00 };
// The strength ratio and the planner's goal (version 24; RH, read on 2026-12-02 from the image of 2026-11-25:
// docs/feature-plan.md, F3, "After step 5b", item 3, and "Version 24"). The plugin only reads these.
// The combat state's ratio (+0x08) is renewed every 7.5 s by 0x9A1060: the man's side (his own strength plus
// the cached strength of every other member of his group that is not out, 0x98CB30) over the group's +0xC8,
// the side it fights. It is not renewed while +0xD8 is 1. Each renewal first sets it to 100 (the constant at
// 0x1016410) and computes the quotient only when (read 2026-12-02 after F3 step 6, "After step 6"): the time since
// the state's +0xA0 is under 120 s (0x435E00: the timer at 0x011F1BF0 less the stamp; the double at 0x010718B8),
// the man's actor value 0, Aggression, is not 3 (+0xA4 virtual +0xC; the double at 0x01021928), and both sides
// and the quotient are positive. +0xA0 starts at -FLT_MAX (0x997783) and only 0x99A6B0 sets it to the time: the
// controller's 0x97F7F0, called when a hit damages the man (0x89D4C3 in 0x899CB0; 0x89D7B1 in 0x89D6F0, the
// actor's virtual +0x338). The console's DamageAV does not stamp it (step 6). So a man weighs only within 120 s
// after he was hit, and stands at 100 otherwise. A man's
// strength (+0xD0) is renewed every 1 s by 0x9A1010: his base (+0xD4, from 0x8BE600) times his effective
// health (0x8ACBE0). 0x98CB30 asked for no man returns the group's +0xC0.
// The ratio test (0x9A1380; the planner's property 0xF, which Flee asks for): T is the table at 0x011C52A8 by
// the state's confidence byte (+0xC9: 0 cowardly, 1 cautious, 2 average, 3 brave, 4 foolhardy; 0x47EEB0 gives
// 0 for 5 and above), less the state's +0xCC when T is above 0. The man counts as outmatched when T is above
// his ratio. The table is filled once, from the five settings fConfidence*, when the first AI data object is
// made (0x47ED10, called at 0x47EC8C; the flag 0x011C52C0 keeps it from being filled again). In the dump of
// `lab` the table holds 1000, 2, 1, 0.5, 0 while the five settings hold 1000, 0.375, 0.1875, 0.0375, 0: so a
// change of those settings by a plugin file most likely does not reach the test (Claude's reading of the dump;
// version 24 logs both after the game's start).
const UInt32 kStateRatio = 0x08;                   // float
const UInt32 kStateConfidence = 0xC9;              // byte
const UInt32 kStateConfidenceMod = 0xCC;           // float
const UInt32 kStateStrength = 0xD0;                // float
const UInt32 kStateStrengthBase = 0xD4;            // float
const UInt32 kStateRatioMode = 0xD8;               // byte: 1 the ratio is not renewed (2: read at 0x9A11E4, not named)
const UInt32 kGroupStrengthOwn = 0xC0;             // float
const UInt32 kGroupStrengthEnemy = 0xC8;           // float: where it is filled was not read
const UInt32 kConfidenceTable = 0x011C52A8;        // float[5]
const int kConfidenceLevels = 5;
// the five settings, by level (vtable, value at +4, name at +8): fConfidenceCowardly, Cautious, Average, Brave,
// Foolhardy
const UInt32 kGS_Confidence[5] = { 0x011C533C, 0x011C5320, 0x011C52FC, 0x011C530C, 0x011C52E4 };
// The planner's plan: controller +0xA0, 0 with none. The plan (0x18 bytes, made at 0x993DB0) keeps the goal at
// +0xC. The 16 goals are made once and kept in the table at 0x011F17A0 (0x994A80 returns entry i), so a goal's
// type is its index there: 0 StayInCombatArea, 1 UseCombatItem, 2 Flee, 3 AvoidThreats, 4 ActivateCombatItem,
// 5 ReachDestination, 6 Guard, 7 Cluster, 8 Advance, 9 Ambush, 10 FallBack, 11 Flank, 12 FindTarget,
// 13 FlushTarget, 14 KillTarget, 15 HideFromTarget. The planner (0x994BD0) tries them in this order and takes
// the first whose conditions hold and for which it finds a plan.
const UInt32 kControllerPlan = 0xA0;
const UInt32 kPlanGoal = 0x0C;
const UInt32 kGoalTable = 0x011F17A0;
const int kGoalTypes = 16;
// The group's targets (kGroupTargets): entries of 0x68 bytes (0x96A330), the actor first (0x968630).
const UInt32 kTargetSize = 0x68, kTargetActor = 0;
// The HUD's message (version 24): bool cdecl (text, emotion, icon path, sound, seconds, byte), a function of
// Interface.cpp at 0x7052F0 with 191 calls in the exe, each followed by `add esp, 0x18`; xNVSE's name for it is
// QueueUIMessage (Claude's memory). It queues the text for the HUD. The plugin calls it on the main thread only.
const UInt32 kQueueUIMessage = 0x007052F0;
// Actor value codes the flank notice reads with kGetActorValueCut (Agility, 10, is above)
const UInt32 kAV_Perception = 6, kAV_Intelligence = 9, kAV_Survival = 44;
// The ratio gate (version 25; RH, read on 2026-12-02 from the image of 2026-11-25: docs/feature-plan.md, F3,
// "Version 25, the design"). In 0x9A1060 the call at 0x9A10A2 gives the time since the state's hit stamp
// (+0xA0), 0x9A10A7 compares it with the double 120 at 0x010718B8, and 0x9A10B2 leaves the ratio at 100 unless
// it is under 120. The value has no other use. ECX at the call is the state + 0xA0. The bytes from 0x9A1099 to
// 0x9A10B7 as read: mov ecx, [ebp-0x34]; add ecx, 0xA0; call 0x435E00; fcomp qword [0x010718B8]; fnstsw ax;
// test ah, 5; jp 0x9A1237. The call's four target bytes are not compared (another plugin may stand there).
const UInt32 kSiteRatioGate = 0x009A10A2;
const UInt32 kTimeSinceStamp = 0x00435E00;         // float thiscall (float* stamp): the clock less *stamp
const UInt32 kRatioGateFrom = 0x009A1099;
const UInt8 kRatioGateBytes[31] = { 0x8B, 0x4D, 0xCC, 0x81, 0xC1, 0xA0, 0x00, 0x00, 0x00, 0xE8, 0, 0, 0, 0,
	0xDC, 0x1D, 0xB8, 0x18, 0x07, 0x01, 0xDF, 0xE0, 0xF6, 0xC4, 0x05, 0x0F, 0x8A, 0x7F, 0x01, 0x00, 0x00 };
const UInt32 kGateSecondsAt = 0x010718B8;          // double 120
const UInt32 kGameClock = 0x011F1BF0;              // float: the seconds the AI's timers count (0x435DD0)
const UInt32 kStateHitStamp = 0xA0;                // float: the clock at the last hit that damaged the man; -FLT_MAX before
const UInt32 kStateController = 0x1C4;             // CombatController*: the state's owner (the constructor's argument)
const UInt32 kControllerActor = 0xBC;              // Actor* (0x97AE90)
// The weigh's timer: the clock at its start, then its length (0x8D7F40 sets both, 0x8D7F80 is "over" when the
// clock less the start is above the length). A new state draws the first length from 0 to 7.5 s
// (fCombatThreatRatioUpdateTime, 0x997A24 to 0x997A4E); after each weigh it is 7.5 s (0x998DFE to 0x998E21).
const UInt32 kStateWeighTimer = 0x20C;
const int kGoalFlee = 2;
// The flight place (version 26; RH, read on 2026-12-02 from the image of 2026-11-25: docs/feature-plan.md, F3,
// "After step 7b", item 3, and "Version 26, built"). 0x99EBE0 is bool thiscall (CombatState*, path object, place*,
// type), ret 0xC, and answers 1 on every way out. It tries an ally (it writes the ally into the place through
// 0x997400: the point and the reference at +0x10, then a radius), a door (not for type 10: the far side's point and
// its cell through 0x989010, the reference 0), cover (0x99B8E0, only with a path object), the state's destination,
// and else nothing (0x99F455: the place's flag 1 through 0x99B540). The door is tried when the time since the
// state's +0xE0 is above fCombatFleeUseDoorRestrictTime (0x99EF5E); while the byte +0xD8 is 0 (kStateRatioMode, the
// squad log's `fst`) a roll with fCombatFleeInitialDoorRestrictChance (0x4DFF00) first sets +0xE0 to now, which keeps
// the door shut (0x99EF08 to 0x99EF58). Each call rolls again. Two calls:
//   0x99B1C9 in FindCombatLocation (0x99AC20; types 10 and 12): ecx the state, then type, place, path object.
//     After it a place with no space gets the man's (0x99B520) and a place whose point is not zero must pass the
//     path test (0x9A02A0) or the location fails.
//   0x97E90D in the controller's direct flee (0x97E4B0): ecx controller+0x9C, type 12, path object 0. After it the
//     place's flag 1 (0x97BE60) picks a procedure without a place, else one that goes to the place (0x9D69F0).
const UInt32 kFleePlace = 0x0099EBE0;
const UInt32 kSiteFleePlaceFind = 0x0099B1C9;
const UInt32 kSiteFleePlaceDirect = 0x0097E90D;
// the bytes round each call as read (the call's four target bytes are skipped when they are compared)
const UInt32 kFleeFindFrom = 0x0099B1B7;
const UInt8 kFleeFindBytes[31] = { 0x8B, 0x4D, 0x08, 0x51, 0x8B, 0x55, 0xEC, 0x52, 0x8B, 0x45, 0xE0, 0x50, 0x8B, 0x8D,
	0x60, 0xFF, 0xFF, 0xFF, 0xE8, 0, 0, 0, 0, 0x88, 0x45, 0xDB, 0xE9, 0x4C, 0x01, 0x00, 0x00 };
const UInt32 kFleeDirectFrom = 0x0097E8F9;
const UInt8 kFleeDirectBytes[36] = { 0x6A, 0x0C, 0x8D, 0x4D, 0xA8, 0x51, 0x6A, 0x00, 0x8B, 0x95, 0x10, 0xFF, 0xFF, 0xFF,
	0x8B, 0x8A, 0x9C, 0x00, 0x00, 0x00, 0xE8, 0, 0, 0, 0, 0x0F, 0xB6, 0xC0, 0x85, 0xC0, 0x0F, 0x84, 0xE6, 0x00, 0x00, 0x00 };
// the way out with no place and the function's end (ret 0xC): push 1; push 1; mov ecx, [ebp+0xC]; call 0x99B540;
// mov al, 1; ... ret 0xC
const UInt32 kFleeEmptyFrom = 0x0099F455;
const UInt8 kFleeEmptyBytes[32] = { 0x6A, 0x01, 0x6A, 0x01, 0x8B, 0x4D, 0x0C, 0xE8, 0xDF, 0xC0, 0xFF, 0xFF, 0xB0, 0x01,
	0x8B, 0x4D, 0xF4, 0x64, 0x89, 0x0D, 0x00, 0x00, 0x00, 0x00, 0x59, 0x5E, 0x8B, 0xE5, 0x5D, 0xC2, 0x0C, 0x00 };
// The place (0x20 bytes, made at 0x97EE20 and 0x97EDE0): the point x, y, z at +0 and its space at +0xC (the interior
// cell or the worldspace, as 0x575CA0 gives it for a reference), the reference it follows at +0x10 (an ally's, a
// destination's; 0 otherwise), +0x14 (-1 when made; not read), the radius at +0x18, flags at +0x1C (0 when made).
const UInt32 kPlaceSize = 0x20, kPlaceSpace = 0x0C, kPlaceRef = 0x10, kPlaceRadius = 0x18, kPlaceFlags = 0x1C;
const UInt32 kPlaceFlagEmpty = 1;                  // no place found (0x99F455; 0x97BE60 tests it)
// The state's destination (+0xC4, read at 0x99F34B): byte 1 for a set destination, the reference at +4 (or 0),
// else the point at +8.
const UInt32 kStateDestination = 0xC4, kDestRef = 4, kDestPoint = 8;
const UInt32 kControllerTarget = 0xC0;             // Actor*: the controller's target (0x4030B0)
// A reference's space, as 0x575CA0 gives it: the parent cell (+0x40); an interior cell (flag 1 at +0x24, 0x425FD0)
// is the space itself, an exterior cell gives its worldspace (+0xC0, 0x54DDD0), and the cell when that is 0.
const UInt32 kRefParentCell = 0x40;
const UInt32 kCellFlags = 0x24, kCellWorld = 0xC0;
const UInt8 kCellInterior = 1;
// An actor's start (version 26). Actor overrides TESObjectREFR's start reader (virtual +0x138; 0x561DF0 reads the
// extra 0x0F there) with 0x87F920: the point at +0x160, the turn at +0x16C, the space at +0x170 (the interior cell
// or the worldspace; 0 = no start). They are filled from the reference's editor place when the master file is
// read (0x55D760 calls the actor's virtual +0x46C, 0x8A82E0, then 0x87F800), and for a reference made in the game
// (placeatme, 0x4698A0) from the place where it was made. The plugin reads the fields while 0x87F920 starts with
// these bytes.
const UInt32 kActorStartPos = 0x160, kActorStartSpace = 0x170;
const UInt32 kActorStartGetter = 0x0087F920;
const UInt8 kActorStartGetterBytes[32] = { 0x55, 0x8B, 0xEC, 0x51, 0x89, 0x4D, 0xFC, 0x8B, 0x45, 0xFC, 0x83, 0xB8, 0x70,
	0x01, 0x00, 0x00, 0x00, 0x75, 0x04, 0x32, 0xC0, 0xEB, 0x4A, 0x8B, 0x4D, 0xFC, 0x81, 0xC1, 0x60, 0x01, 0x00, 0x00 };
// The creature's vtable (JIP class_vtbls.h; in the image entry +0x138 of it and of kVtblCharacter is 0x87F920).
// The rally checks an ally it kept by these and kVtblPlayer before it reads him again.
const UInt32 kVtblCreature = 0x010870AC;

// ---- the rivals' put-away and return (version 49; docs/feature-plan.md, F13, "After the long play, decided", items 4 and 5;
// RH, read on 2026-12-23 from the image of 2026-11-25: reference/wildcard/f13/v49/reads.md)
// 0x5AA500 (cdecl; the reference, a fade flag) puts a reference on the engine's disable list 0x11CAC98 (0x11CACE8 with the
// flag) behind the lists' lock 0x11CACF8. Cmd_Disable calls it at 0x5C47B6, after its check that the reference has no enable
// state parent; the function itself looks at no parent. The next main update empties the list with the real disable. The
// plugin calls it only while it starts with these bytes: push ebp; mov ebp, esp; push 0; mov ecx, 0x11CACF8.
const UInt32 kDisableListAdd = 0x005AA500;
const UInt8 kDisableListAddBytes[10] = { 0x55, 0x8B, 0xEC, 0x6A, 0x00, 0xB9, 0xF8, 0xAC, 0x1C, 0x01 };
// A worldspace's parent (JIP LN's TESWorldSpace; the exe saves it as WNAM at 0x5841C4), 0 without one.
const UInt8 kFormTypeWorldspace = 0x41;
const UInt32 kWorldParent = 0x70;

// ---- NPC sight (version 28; RH, read on 2026-12-03 from the image of 2026-11-25: docs/feature-plan.md, F8, "How the
// game computes sight" and "Version 28, built")
// 0x8A0D10 (thiscall; ECX the looker, [ebp+0xC] the target) gathers one pair's inputs and calls the sight formula
// 0x642ED0 once, at 0x8A152D: cdecl, 25 arguments (sight_math.h, sight::Args), the caller removes 0x64 bytes and keeps
// the int it returns as the pair's detection value. Its frame keeps the looker at [ebp-0x98] (stored at 0x8A0D19) and
// the target at [ebp+0xC]; [ebp+4] is its return address (0x8E43A1 in the detection update with the player as target,
// 0x8E4950 with an NPC as target; 16 call sites in all). The plugin reads the frame only while 0x8A0D10 starts with
// these bytes: push ebp; mov ebp, esp; sub esp, 0xC4; mov [ebp-0x98], ecx.
const UInt32 kSightPair = 0x008A0D10;
const UInt8 kSightPairBytes[15] = { 0x55, 0x8B, 0xEC, 0x81, 0xEC, 0xC4, 0x00, 0x00, 0x00, 0x89, 0x8D, 0x68, 0xFF, 0xFF, 0xFF };
const UInt32 kSightFrameLookerBelow = 0x98, kSightFrameTarget = 0x0C, kSightFrameReturn = 4;
const UInt32 kSightFormula = 0x00642ED0;
const UInt32 kSiteSightFormula = 0x008A152D;
// the bytes round the call as read: mov edx, [ebp-0x10]; push edx (the first argument, the looker's Perception); call
// 0x642ED0; add esp, 0x64. The call's four target bytes are not compared.
const UInt32 kSightCallFrom = 0x008A1529;
const UInt8 kSightCallBytes[12] = { 0x8B, 0x55, 0xF0, 0x52, 0xE8, 0, 0, 0, 0, 0x83, 0xC4, 0x64 };
// The radius of NPC targets in the detection update (0x8E40D0): mov ecx, 0x011CD7D8 (fSneakMaxDistance) at 0x8E4770;
// call 0x403E20 (a float setting's value address: lea eax, [ecx+4]; ret); fld dword [eax]; fstp dword [ebp-0x10].
// Outdoors the code doubles it (fadd st0, st0 at 0x8E47A4); an actor of the list 0x11E0E80 farther than that from the
// looker is not looked at (0x8E488C to 0x8E4899). The player as target has no such radius (0x8E42E7 to 0x8E439C). The
// setting is read in other places too (0x642CDF, 0x642CF2, the formula's Dmax at 0x6430F9 and 0x64310F, 0x779F2F,
// 0x779F53, 0x7F56CD to 0x7F6624, 0x8E41CA, 0x8F5547), so it is not changed: the four address bytes at 0x8E4771 name a
// setting object of the plugin's. The call's four target bytes are compared on their own (the target must be
// 0x403E20); 0x403E20's own bytes are logged, not compared.
const UInt32 kSightRadiusAt = 0x008E4770;
const UInt8 kSightRadiusBytes[15] = { 0xB9, 0xD8, 0xD7, 0x1C, 0x01, 0xE8, 0, 0, 0, 0, 0xD9, 0x00, 0xD9, 0x5D, 0xF0 };
const UInt32 kSiteSightRadiusGet = 0x008E4775;
const UInt32 kSettingValuePtr = 0x00403E20;
const UInt32 kGS_SneakMaxDistance = 0x011CD7D8;   // 2500 in FalloutNV.esm, 3066 in the copy (The AI Merge Lite)
const char kGS_SneakMaxDistanceName[] = "fSneakMaxDistance";
// int settings of the formula's sneak value, for the log (value at + 4)
const UInt32 kGS_SneakLevelBonus = 0x011CD13C;        // iSneakLevelBonus 5
const UInt32 kGS_SneakStartBonus = 0x011CD8C0;        // iSneakStartBonus 50
const UInt32 kGS_SneakStartBonusLevelPenalty = 0x011CD4C0;   // iSneakStartBonusLevelPenatly 10 (the game's spelling)

const UInt32 kGS_MoveBaseSpeed = 0x011D0448;       // 77 in `lab` (JIP; values RH)
const UInt32 kGS_MoveRunMult = 0x011D0898;         // 4
const UInt32 kGS_MoveSneakMult = 0x011CFFF4;       // 0.57
const UInt32 kGS_MoveNoWeaponMult = 0x011D0C30;    // 1.1
const UInt32 kGS_Move2HRPenalty = 0x011D08BC;      // 0.1
const UInt32 kGS_Move2HBigPenalty = 0x011D09AC;    // 0.1

// ---- F10 (version 30): the flight decision (docs/feature-plan.md, F10, "What the engine does with the answer" and
// "Version 30, built"; read in the image of 2026-11-25)
// The ratio test, thiscall on the combat state, no argument, a byte: 1 when his controller has a target and the
// threshold (the table by +0xC9, less +0xCC above 0) is above the ratio +0x08. It writes nothing. Its three calls,
// each `mov ecx, <state>; call 0x9A1380; movzx <reg>, al`:
const UInt32 kRatioTest = 0x009A1380;
const UInt8 kRatioTestStart[9] = { 0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x0C, 0x89, 0x4D, 0xF8 };
const int kRatioTestSites = 3;
// 0: the planner's world state (0x9AA4E0; property 0xF, Flee needs it at 1); 1: the combat of men not in high process
// (0x97E4B0; a 1 sets mode 5, the direct flee); 2: the end of the state's update (0x998A50; +0xD8 back to 0 unless
// Guard and outmatched).
const UInt32 kRatioTestSite[kRatioTestSites] = { 0x009AAC17, 0x0097E745, 0x00999082 };
const UInt32 kRatioTestFrom[kRatioTestSites] = { 0x009AAC14, 0x0097E73F, 0x0099907F };
const UInt8 kRatioTestBytes0[11] = { 0x8B, 0x4D, 0xD4, 0xE8, 0, 0, 0, 0, 0x0F, 0xB6, 0xD0 };
const UInt8 kRatioTestBytes1[14] = { 0x8B, 0x89, 0x9C, 0x00, 0x00, 0x00, 0xE8, 0, 0, 0, 0, 0x0F, 0xB6, 0xD0 };
const UInt8 kRatioTestBytes2[11] = { 0x8B, 0x4D, 0xC0, 0xE8, 0, 0, 0, 0, 0x0F, 0xB6, 0xC0 };
// What a man's strength is: 0x8ACBE0, thiscall (actor, float -1) -> float, the engine's value for any actor (the player
// and men without a combat state in the group sum 0x98C870); 0x8A6650, thiscall (actor, 0) -> bool, a target it
// rejects is left out of the sum. Men with a combat state: the state's +0xD0 (kStateStrength).
const UInt32 kStrengthOf = 0x008ACBE0;
const UInt32 kStrengthRejects = 0x008A6650;
// 0x8A81E0, thiscall (actor, target) -> the detection level (0 lost, 1 unseen, 2 noticed, 3 seen); records only in
// high process (other processes answer 0). 0x87F9F0, thiscall (actor) -> his level (16 bits; GetLevel).
const UInt32 kDetectionLevel = 0x008A81E0;
const UInt32 kGetLevel = 0x0087F9F0;
// The actor value owner (actor + kActorAvOwner): virtual +0 the base value as an int, +8 the current value as an int,
// +0xC as a float (0x880370, 0x8803A0; Creature 0x8D4840/0x8D4870). The base value starts from the base form's own:
// the form + 0x100 is a component whose virtual +8 gives it (0x8803A0), before the actor's own (0x66ED60) is added.
const UInt32 kVirtAvBaseInt = 0x0, kVirtAvInt = 0x8, kVirtAvFloat = 0xC;
const UInt32 kBaseAvComponent = 0x100;
const UInt32 kAV_Confidence = 1, kAV_Health = 16;
// The combat state: his confidence when the fight started (+0xC8; the engine raises +0xC9 by one step for a fleeing
// man, 0x9A1280) and the stamp that shuts doors for a flight (+0xE0, the game's clock; shut for
// fCombatFleeUseDoorRestrictTime).
const UInt32 kStateConfidenceStart = 0xC8;
const UInt32 kStateDoorStamp = 0xE0;
// The runtime key (docs/feature-plan.md, F10, "The roster, step 2, done", item 4): ExtraLeveledCreature (type 0x2E)
// holds the base placed (+0xC) and the entry the list picked (+0x10); BaseExtraList::GetByType 0x410220 (thiscall
// (list, type)) on the reference's list (+0x44). An NPC's class at +0x130, a creature's type at +0x12C (byte).
const UInt32 kGetExtraByType = 0x00410220;
const UInt32 kRefExtraList = 0x44;
const UInt32 kExtraLeveledCreature = 0x2E;
const UInt32 kExtraLcPlaced = 0x0C, kExtraLcPicked = 0x10;
// Version 35 (docs/feature-plan.md, F7, "A man with an enable parent, decided"): ExtraEnableStateParent (type 0x37)
// holds the parent reference at +0xC, as 0x41DA10 and Cmd_Disable's check (0x56A9F0) read it.
const UInt32 kExtraEnableParent = 0x37;
const UInt32 kExtraEpParent = 0x0C;
const UInt32 kNpcClass = 0x130, kCreaType = 0x12C;
const UInt8 kFormTypeCreature = 0x2B;
// A weapon's longest range (float) and the weapon in the hands of a middle-high or high process (kProcWeaponInfo, the
// form at +8).
const UInt32 kWeapMaxRange = 0x124;
// Plugin names to load indexes: the DataHandler (pointer at 0x11C3F2C), its count of loaded plugins (+0x218) and their
// ModInfo pointers (+0x21C, 0x4635F6); a ModInfo's file name (+0x20) and load index (+0x40C, byte; 0x471540).
const UInt32 kDataHandlerPtr = 0x011C3F2C;
const UInt32 kDhModCount = 0x218, kDhMods = 0x21C;
const UInt32 kModName = 0x20, kModIndex = 0x40C;
// The StartCombat command (F3, "After F3", item 6): opcode 0x1016; the game's CommandInfo at 0x1190C80, its execute
// (+0x18) 0x5C1750. xNVSE runs its own copy of the command table, taken through its interface 3.
const UInt32 kOpStartCombat = 0x1016;
const UInt32 kCmdExecute = 0x18;
const UInt32 kStartCombatExecute = 0x005C1750;
// The fire hold (version 33; docs/feature-plan.md, F10, "The fight wishes, designed", item 5; read on 2026-12-04 in the
// image of 2026-11-25, reference/wildcard/f10/wishes/costs_dis.txt). The planner asks each action for a cost (virtual
// +0xC, thiscall (action; controller, x) -> float, ret 8) and drops one whose cost is not below FLT_MAX. 0x979E40,
// thiscall (action; controller, x) -> float in ST0, ret 8, is the base cost by action type. Two of its calls:
// 0: in CombatActionAttackRanged's cost (0x97AE00), whose answer is that plus 0x97AC30's;
// 1: in CombatActionMoveAndAttackRanged's cost (0x97C310), whose answer is that alone.
// Each is `push [ebp+0xC]; push [ebp+8]; mov ecx, [ebp-4]; call 0x979E40` with the bytes below from the `mov ecx`.
const UInt32 kActionBaseCost = 0x00979E40;
const int kCostSites = 2;
const UInt32 kCostSite[kCostSites] = { 0x0097AE5F, 0x0097C392 };
const UInt32 kCostFrom[kCostSites] = { 0x0097AE5C, 0x0097C38F };
const UInt8 kCostBytes0[10] = { 0x8B, 0x4D, 0xFC, 0xE8, 0xDC, 0xEF, 0xFF, 0xFF, 0x6A, 0x01 };
const UInt8 kCostBytes1[14] = { 0x8B, 0x4D, 0xFC, 0xE8, 0xA9, 0xDA, 0xFF, 0xFF, 0x8B, 0xE5, 0x5D, 0xC2, 0x08, 0x00 };
// The melee hold and the far shot (version 42; docs/feature-plan.md, F13, "The first build, designed"; read on 2026-12-21
// and 2026-12-22 in the image of 2026-11-25; reference/wildcard/f13/study/melee_dis.txt, range_users_dis.txt, and
// f13/build/sites.txt, which compares the runs below with the image).
// The blow. Two more calls of the base cost 0x979E40, each `push [ebp+0xC]; push [ebp+8]; mov ecx, [ebp-4]; call`:
// 0: in CombatActionAttackMelee's cost (0x97B4A0); 1: in CombatActionAttackHandToHand's cost (0x97B5A0), which answers
// FLT_MAX without this call for a man its two tests refuse (0x566950, 0x8A1710; not read). Each answer is that base cost
// plus 0x97AC30's; FLT_MAX plus a value of that size stays FLT_MAX as a float, so the planner drops the action.
const int kMeleeCostSites = 2;
const UInt32 kMeleeCostSite[kMeleeCostSites] = { 0x0097B4B4, 0x0097B5F1 };
const UInt32 kMeleeCostFrom[kMeleeCostSites] = { 0x0097B4B1, 0x0097B5EE };
const UInt8 kMeleeCostBytes0[14] = { 0x8B, 0x4D, 0xFC, 0xE8, 0x87, 0xE9, 0xFF, 0xFF, 0x6A, 0x02, 0x8B, 0x55, 0x08, 0x52 };
const UInt8 kMeleeCostBytes1[14] = { 0x8B, 0x4D, 0xFC, 0xE8, 0x4A, 0xE8, 0xFF, 0xFF, 0x6A, 0x06, 0x8B, 0x45, 0x08, 0x50 };
// The grenade attacks (version 43; docs/feature-plan.md, F13, "After the first run, decided", item 3; read on 2026-12-22 in
// the same image: reference/wildcard/f13/build43/grenade_dis.txt, classes.txt, sites.txt). Four of the planner's actions
// have "Grenade" in their class name, with three cost functions; each has one call of the base cost 0x979E40, in the
// blow's form:
// 0: 0x97BB90, the cost of CombatActionAttackGrenade and of CombatActionAttackGrenadeFromCover: the base cost plus
//    0x97AC30's for a grenade;
// 1: 0x97B980, CombatActionAttackGrenadeFlushTarget's: FLT_MAX without this call when 0x97AC30 gives FLT_MAX, else the same
//    sum;
// 2: 0x97C6B0, CombatActionMoveAndAttackGrenade's: FLT_MAX without this call likewise, else the base cost alone.
const int kThrownCostSites = 3;
const UInt32 kThrownCostSite[kThrownCostSites] = { 0x0097BBA4, 0x0097B9BF, 0x0097C6E7 };
const UInt32 kThrownCostFrom[kThrownCostSites] = { 0x0097BBA1, 0x0097B9BC, 0x0097C6E4 };
const UInt8 kThrownCostBytes0[14] = { 0x8B, 0x4D, 0xFC, 0xE8, 0x97, 0xE2, 0xFF, 0xFF, 0x6A, 0x03, 0x8B, 0x55, 0x08, 0x52 };
const UInt8 kThrownCostBytes1[14] = { 0x8B, 0x4D, 0xF8, 0xE8, 0x7C, 0xE4, 0xFF, 0xFF, 0xD8, 0x45, 0xFC, 0xD9, 0x5D, 0xF4 };
const UInt8 kThrownCostBytes2[14] = { 0x8B, 0x4D, 0xFC, 0xE8, 0x54, 0xD7, 0xFF, 0xFF, 0x8B, 0xE5, 0x5D, 0xC2, 0x08, 0x00 };
// The range. 0x9A9180, cdecl (CombatController*, TESObjectWEAP*, float* minimum, float* maximum, float* absolute maximum),
// no answer, the caller removes 0x14 bytes. With no weapon it takes other values (0x9A930F). Two of its five calls:
// 0: in CombatProcedureAttackRanged (0x9D0A30): the three values are locals ([ebp-0x84], [ebp-0x80], [ebp-0x7C]); he fires
//    only within the absolute maximum;
// 1: in CombatProcedureEngageTarget (0x9D3B80): the values go into the procedure's fields +0x14, +0x18 and +0x1C; it
//    compares each one's square with the squared distance and asks for a move outside the minimum and the maximum.
const UInt32 kWeaponRange = 0x009A9180;
const int kRangeSites = 2;
const UInt32 kRangeSite[kRangeSites] = { 0x009D0CA2, 0x009D3C88 };
const UInt32 kRangeFrom[kRangeSites] = { 0x009D0C94, 0x009D3C7D };
const UInt8 kRangeBytes0[22] = { 0x8B, 0x45, 0xA8, 0x50, 0x8B, 0x8D, 0x00, 0xFF, 0xFF, 0xFF, 0x8B, 0x51, 0x04, 0x52, 0xE8,
	0xD9, 0x84, 0xFD, 0xFF, 0x83, 0xC4, 0x14 };
const UInt8 kRangeBytes1[19] = { 0x50, 0x8B, 0x8D, 0xD4, 0xFA, 0xFF, 0xFF, 0x8B, 0x51, 0x04, 0x52, 0xE8, 0xF3, 0x54, 0xFD,
	0xFF, 0x83, 0xC4, 0x14 };
// The ground (version 44; docs/feature-plan.md, F13, "What goes in before the play, decided", items 4 and 5; read on
// 2026-12-22 in the same image: reference/wildcard/f13/build44/reads.md, sites.txt). Three engine functions the hide place's
// handler calls (FleePlaceAt), each only while its first bytes are as below; no call site is patched for them.
// The view test. 0x9A7940, cdecl (looker, target actor or 0, const float* from, const float* to, an argument it does not
// read, layer or -1 for 37), the caller removes 0x18 bytes, a bool in al: 1 when nothing is hit or the target himself is.
// It adds 0.75 x the looker's height to `from`, and with a target actor 0.75 x his height to `to`. With a target actor the
// ray passes his body by; without one it stops at any body but the looker's. The looker's cell (+0x40) must not be 0.
const UInt32 kViewTest = 0x009A7940;
const UInt8 kViewTestBytes[16] = { 0x53, 0x8B, 0xDC, 0x83, 0xEC, 0x08, 0x83, 0xE4, 0xF0, 0x83, 0xC4, 0x04, 0x55, 0x8B, 0x6B,
	0x04 };
// The terrain's height. 0x4572E0, thiscall on the TES object (its pointer at 0x11DEA10): (const float* xy, float* height),
// ret 8, a bool in al. It takes the cell from the grid of loaded cells, else from the worldspace's map (which it does not
// load from), gives 0 for a cell that is not loaded, and asks the cell for its land. 0x546FB0 makes a land record and
// writes it into the cell when an outdoor cell has none: the one write and allocation on the way. So the plugin looks
// first (GroundHeight) that the point's cell is in the grid, outdoors, loaded, and has a land with its data; then the
// call only reads.
const UInt32 kTerrainHeight = 0x004572E0;
const UInt8 kTerrainHeightBytes[16] = { 0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x10, 0x89, 0x4D, 0xF0, 0x8B, 0x45, 0x08, 0x51, 0xD9,
	0x00, 0xD9 };
const UInt32 kTesObject = 0x011DEA10;               // TES*
const UInt32 kTesGrid = 0x08, kTesGridX = 0x24, kTesGridY = 0x28;   // the grid of loaded cells, its middle cell's x and y
const UInt32 kGridSize = 0x0C, kGridCells = 0x10;   // cells a side (uGridsToLoad), the cells [x * size + y]
const UInt32 kCellState = 0x26, kCellLand = 0x4C;   // UInt8, 2 to 6 loaded (0x4511E0); TESObjectLAND*
const UInt32 kCellNoLand = 0x400;                   // of the form flags (+8): 0x546FB0 gives no land
const UInt32 kLandData = 0x28;                      // of the land: its loaded data, 0 without
// The cover search. 0x99B8E0, thiscall on the combat state: (weapon or 0, state + 0xEC, path object, place, type), ret
// 0x14, a bool in al. The flight place search calls it at 0x99F338 with 0 for the weapon. On success the place gets the
// cover's point, and the path object the type (+4), the target's point (+8), the cover's location (+0x14), the edge (+0x68),
// its stamp (+0x6C) and six bytes at +0x70; on failure only the type and the target's point.
const UInt32 kCoverSearch = 0x0099B8E0;
const UInt8 kCoverSearchBytes[16] = { 0x55, 0x8B, 0xEC, 0x6A, 0xFF, 0x68, 0x53, 0xA1, 0xF1, 0x00, 0x64, 0xA1, 0x00, 0x00, 0x00,
	0x00 };
const UInt32 kStateCoverQuery = 0xEC;
const int kGoalAmbush = 9, kGoalHide = 15;          // the two goals whose Hide asks for a place of type 10
// The shooter's place (version 45; docs/feature-plan.md, F13, "What goes in before the play, decided", item 6; read on
// 2026-12-22 in the same image: reference/wildcard/f13/build45/reads.md, sites.txt). Two call sites.
// The place. In FindCombatLocation the call 0x99AF40 asks the cover search for types 2, 4 and 5 (cover, flank, fall back). Its
// answer goes to [ebp-0x25]: 0 fails the location; with 1 the place must pass the path test, and a path object whose cover
// edge (+0x68) is 0 is freed. For type 4 the place and that edge can come in with the man's earlier location of the type.
const UInt32 kSiteCoverFind = 0x0099AF40;
const UInt32 kCoverFindFrom = 0x0099AF0F;
const UInt8 kCoverFindBytes[62] = { 0x8B, 0x4D, 0x08, 0x51, 0x8B, 0x55, 0xEC, 0x52, 0x8B, 0x45, 0xE0, 0x50, 0x8B, 0x8D, 0x60,
	0xFF, 0xFF, 0xFF, 0x81, 0xC1, 0xEC, 0x00, 0x00, 0x00, 0x51, 0x8B, 0x95, 0x60, 0xFF, 0xFF, 0xFF, 0x8B, 0x8A, 0xC4, 0x01,
	0x00, 0x00, 0xE8, 0x87, 0x82, 0xD6, 0xFF, 0x50, 0x8B, 0x8D, 0x60, 0xFF, 0xFF, 0xFF, 0xE8, 0x9B, 0x09, 0x00, 0x00, 0x88,
	0x45, 0xDB, 0xE9, 0xD5, 0x03, 0x00, 0x00 };
const UInt32 kPathCoverEdge = 0x68;
const int kPlaceTypeFlank = 4, kGoalFlank = 11;
// The role. The planner's world state is cleared and built anew at each planning (0x9AA4E0). With a group strategy running
// (0x9AAC30, its answer at [ebp-0x48]) property 0x13 gets the man's role; without one it stays 0. Then both ways meet at the
// call 0x9AAC5B of 0x516BF0 (thiscall on the state, no argument). There [ebp-4] is the actor and [ebp-0x9C] the world state.
const UInt32 kSiteRole = 0x009AAC5B;
const UInt32 kStateItem90 = 0x00516BF0;            // returns the state's +0x90
const UInt32 kRoleFrom = 0x009AAC30;
const UInt8 kRoleBytes[54] = { 0xE8, 0x2B, 0x21, 0xAB, 0xFF, 0x89, 0x45, 0xB8, 0x83, 0x7D, 0xB8, 0x00, 0x74, 0x1A, 0x8B,
	0x45, 0xFC, 0x50, 0x8B, 0x4D, 0xAC, 0xE8, 0xC6, 0xF6, 0xFD, 0xFF, 0x50, 0x6A, 0x13, 0x8B, 0x8D, 0x64, 0xFF, 0xFF, 0xFF,
	0xE8, 0xA8, 0x00, 0x00, 0x00, 0x8B, 0x4D, 0xD4, 0xE8, 0x90, 0xBF, 0xB6, 0xFF, 0x89, 0x45, 0xE0, 0x8B, 0x4D, 0xAC };
const UInt32 kRoleFrameStrategyBelow = 0x48, kRoleFrameActorBelow = 0x4, kRoleFrameWorldBelow = 0x9C;
const UInt32 kWorldSet = 0x009AAD00;               // thiscall on the world state: (property, value), ret 8
const UInt8 kWorldSetBytes[25] = { 0x55, 0x8B, 0xEC, 0x51, 0x89, 0x4D, 0xFC, 0x8B, 0x45, 0x08, 0x8B, 0x4D, 0xFC, 0x8B, 0x55,
	0x0C, 0x89, 0x14, 0x81, 0x8B, 0xE5, 0x5D, 0xC2, 0x08, 0x00 };
const int kPropertyRole = 0x13, kRoleFlankValue = 1;
const UInt32 kControllerGroup = 0x80;              // CombatGroup* (0x4FB070)
// The hop's ask (version 48; docs/feature-plan.md, F13, "After the short start, decided", items 2 and 3; read on 2026-12-22 in
// the same image: reference/wildcard/f13/build48/reads.md, sites.txt). No call site: one word of data.
// CombatActionHide's vtable 0x108CDD4 names its execute function at +4, and nothing else names it: thiscall on the action,
// (CombatController*, int value), ret 8, no answer the step runner reads. The value is the plan step's time in seconds (60 for
// HideFromTarget, 15 for Ambush). It makes a CombatProcedureHideFromTarget (0x40 bytes, 0x9D6030) with the state's path object,
// the time, 0 and 0, and stores it at the controller's +0x88 (0x9801B0) before it returns.
// The procedure: +0x10 its state (0 new, 1 moving, 2 hiding), +0x14 the time, from which its timer (+0x18) is set when the hiding
// starts, +0x3D read once, when that timer is over (0x9D6516): 1 drops the state's path object, so that the next plan needs a
// move and asks for a place.
const UInt32 kSlotHideExecute = 0x0108CDD8;
const UInt32 kHideExecute = 0x0097D2D0;
const UInt8 kHideExecuteBytes[16] = { 0x55, 0x8B, 0xEC, 0x6A, 0xFF, 0x68, 0x4B, 0xD6, 0xEE, 0x00, 0x64, 0xA1, 0x00, 0x00, 0x00,
	0x00 };
const UInt32 kVtblProcHide = 0x01091A64;           // CombatProcedureHideFromTarget
const UInt32 kProcedureState = 0x10, kHideTime = 0x14, kHideGivesUp = 0x3D;   // UInt32, float, UInt8

// ---- Rumble (version 31; RH, read on 2026-12-04 from the image of 2026-11-25: docs/feature-plan.md, F6, "Rumble, read
// and designed")
// The engine's one rumble function, a method of the input object: thiscall, (float left, float right, int ms, int a4,
// int a5, bool a6, bool force), ret 0x1C. Its 13 calls in the exe and their kinds are in rumble_math.h. The plugin
// writes a jump over its first six bytes (push ebp; mov ebp, esp; sub esp, 0x74) only while the nine bytes below are
// as read; the plugin's copy of those six bytes goes on at kRumbleResume (mov [ebp-0x18], ecx).
const UInt32 kRumbleFn = 0x00A255B0;
const UInt32 kRumbleResume = 0x00A255B6;
const UInt8 kRumbleEntryBytes[9] = { 0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x74, 0x89, 0x4D, 0xE8 };
const UInt32 kRumblePatchSize = 6;
// Version 32 (RH, read on 2026-12-04: docs/feature-plan.md, F6, "The death rumble, read and designed"): the pointer to
// the input object, the ECX of the rumble function. 0x877720 ignores its own ECX and returns this pointer through
// 0x7FDF30. Null: no call.
const UInt32 kInputObjectPtr = 0x011F35CC;

// ---- Rivals (version 34; docs/feature-plan.md, F7, "The design" and "Version 34, step 1: the facts read"; xNVSE 6.3.10
// and JIP LN's source, the image of 2026-11-25)
// The game's form map (NiTPointerMap<UInt32, TESForm*>), its pointer at 0x11C54C0: bucket count at +4, the bucket array
// at +8; an entry is { next +0, form ID +4, form +8 }, its bucket the ID modulo the count. xNVSE's and JIP's lookups walk
// it themselves; the walk at 0x4839C0 (cdecl, one argument) started with kLookupFormByIdBytes in the `lab` image. The
// plugin walks the map and only logs which run stands there. Version 38 (docs/modern-into-needs-on.md, D29; fact 75 d):
// the `lab` run is Stewie's Tweaks' inline under [Inlines] bMisc 1; the engine's own function starts with
// kLookupFormByIdEngine (M2, bMisc 0). Neither is a condition any more.
const UInt32 kFormMapPtr = 0x011C54C0;
const UInt32 kFormMapBuckets = 0x4, kFormMapArray = 0x8;
const UInt32 kLookupFormById = 0x004839C0;
const UInt8 kLookupFormByIdBytes[16] = { 0x3E, 0x8B, 0x0D, 0xC0, 0x54, 0x1C, 0x01, 0x8B, 0x44, 0x24, 0x04, 0x33, 0xD2, 0xF7,
	0x71, 0x04 };
const UInt8 kLookupFormByIdEngine[16] = { 0x55, 0x8B, 0xEC, 0x51, 0xC7, 0x45, 0xFC, 0x00, 0x00, 0x00, 0x00, 0x83, 0x3D, 0xC0,
	0x54, 0x1C };
const UInt32 kFormFlags = 0x08;                     // UInt32; 0x800 a reference is disabled (JIP)
const UInt32 kFormFlagDisabled = 0x800;
const UInt32 kPlayerRefId = 0x14;
const UInt32 kGlobalValue = 0x24;                   // float, TESGlobal (xNVSE GameForms.h, size 0x28)
const UInt32 kGameDaysPassedId = 0x39;              // GLOB GameDaysPassed in FalloutNV.esm
const UInt32 kNpcBaseFlags = 0x34;                  // TESActorBaseData's flags (+0x30, its +4); bit 0 female
const UInt32 kActorTeammate = 0x18D;                // byte: a teammate of the player (JIP, xNVSE)
// Version 47 (reference/wildcard/f7/onsight/reads.md): what 0x8B06D0 (GetShouldAttack) and 0x8B87A0 (GetFactionRelation)
// read of two actors. A base's factions: a list whose first node stands in the form at +0x5C; a node is { data +0, next +4 },
// its data { faction +0, rank +4 (signed byte, -1 not a member) }. Changes made in the game: ExtraFactionChanges (type
// 0x5E), a pointer to such a list at +0xC. A faction's entries for other factions: a list at +0x28, its data { faction +0,
// change +4, relation +8 }. Its flags +0x34, 0x10: "the player is an enemy", set by a crime too.
const UInt32 kBaseFactions = 0x5C;
const UInt32 kExtraFactionChanges = 0x5E;
const UInt32 kExtraFcList = 0x0C;
const UInt32 kNodeData = 0x0, kNodeNext = 0x4;
const UInt32 kRankFaction = 0x0, kRankRank = 0x4;
const UInt32 kFactionEntries = 0x28, kEntryFaction = 0x0, kEntryRelation = 0x8;
const UInt32 kFactionFlags = 0x34, kFactionPcEnemy = 0x10;
const UInt32 kAV_Aggression = 0;
const UInt32 kImMode = 0x0C;                        // UInt32 of the interface manager: 1 the game runs, other a menu (0x702360)
const UInt8 kControlsLooking = 0x08;   // with kControlsMovement: the bits of kPcControls taken as "the controls are off"

template <typename T> inline T& At(UInt32 addr) { return *reinterpret_cast<T*>(addr); }
template <typename T> inline T& At(const void* base, UInt32 offset) {
	return *reinterpret_cast<T*>(const_cast<char*>(static_cast<const char*>(base)) + offset);
}
inline float& Setting(UInt32 addr) { return At<float>(addr + 4); }
inline char* Player() { return At<char*>(kPlayerPtr); }
inline void* WorldGraph() { return At<void*>(kWorldGraphPtr); }

} // namespace fnv

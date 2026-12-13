# Design details

**English** | [繁體中文](design.zh-TW.md) · [Back to README](../README.md)

## Layout

The origin is the front-left-bottom corner of the Muse65. X points right, Y points back (away from the user), Z points up.

- **Typing tilt: 6.5° for all three boards** (kickstand folded).
- **Muse65:** X 0–310, Y 0–112, native 6.5°.
  - Case is 19 mm at the front and 31.76 mm at the rear; the case bottom sits at Z 5.2 on the skeleton.
  - The case has two tiers: a dark top frame (310 × 112), and a light lower shell inset by **1.5 mm** (ASSUMED).
  - All Muse65 retainers touch only the bottom 3 mm of the case, which is the inset lower shell.
- **F20:** X 313–393 (3 mm gap). Its front-bottom edge aligns with the Muse65 front.
  - Its native tilt is about 5.8°; the skeleton adds 0.7° to reach 6.5°.
  - Its keycap surface sits 2.1 mm higher than the Muse65's, because its keycaps are taller and the case cannot go lower.
- **F-row (F1–F12):** X 36.98–292.07, centered on a standard full-size F-row.
  - It is flat natively; a 6.5° sloped support brings it to the same angle.
  - Its front edge is 1 mm behind the Muse65.
- **Ground clearance:** the TPU anti-slip pads protrude 2 mm. All Z values below are measured from the skeleton bottom.
- **Overall:** 400.2 × 149.2 mm; up to 51.9 mm above the desk (excluding cables).

**F-row height:** the F-row sits directly above the Muse65 rear USB plug, so its front-bottom edge must clear the plug keep-out (Z 18.7, based on an ASSUMED port height). As a result, its keycap plane is **3.1 mm** above the extended Muse65 keycap plane. A lower measured port would reduce this.

**Muse65 USB:** the straight plug sits under the F-row and plugs in front-to-back. Reach in from behind the F-row, or lift the F-row off first.

## Skeleton structure

- **Two-piece PETG frame**, butt-jointed at X = 200 with a 0.2 mm seam. The bottom is fully flat and prints without supports.
- **Joint clamps `JointClamp_{Front,Rear}_{Top,Bottom}`** (4 parts, PETG), one set on the front beam and one on the rear beam:
  - **Bottom plate:** 30 × 14 × 1.5 mm with four Ø2.4 split snap pins (head Ø3.0).
  - **Top plate:** four Ø2.6 holes with Ø3.3 counterbores. The pin heads click in flush with the top surface.
  - **Removal:** pinch the pin heads with needle-nose pliers.
- **Beams:**
  - Cross beams 18 mm wide × 3.5 mm thick (front Y 8–26, rear Y 90–108).
  - Longitudinal beams 16 mm wide at X 55, 155, 272 and 353.
- **Foot cups:** each keyboard's own feet sit in TPU cups placed in recesses in the frame. **These are the only load points.**
  - Rigid parts stay at least 1.7 mm below the Muse65 case and 1.0 mm below the F20 case.
- **F-row supports:** open lattice frames with a 6.5° sloped top, TPU bearing pads, and low side walls with TPU liners.
  - The front of the support also acts as the Muse65 rear stop, with a TPU liner (`MuseRearStop_*`).
- **Low retaining clips:** 8 in total, printed as part of the frame.
  - Muse65: 2 on the left side and 2 on the front.
  - F20: 2 on the right side and 2 on the front.
  - Each touches only the bottom 3 mm of the case, through a 1.2 mm TPU liner with a 0.4 mm gap.
- **Anti-slip pads:** 11 × Ø9 mm, protruding 2 mm, pressed into recesses in the frame bottom (no adhesive). They are on a grid at X 12 / 155 / 272 / 385 and Y 17 / 99 / 134.7.
- **Two-stage nested kickstand:** one on each side, at X 55 and X 353. Each is a **U-frame leg** with a **solid inner leg** nested inside, sharing one printed Ø3 PETG pin.
  - **Direction:** the hinge is at the rear (Y 136.2), and the tip points forward when folded. Deployed, each leg rotates 100°, leaving an **80° acute angle at the rear**.
  - **Folded:** both legs lie flat in a raised pocket, and the frame bottom stays flat. All three boards are at 6.5°.
  - **Stage 1 (inner leg only):** about **10.1°**.
  - **Stage 2 (U-frame):** about **11.9°**.
  - **Anti-slip strips:** beige TPU, bevel-compensated so the whole face sits flat on the desk when deployed.
  - **Stop:** a sector lug below the hinge bears flat against a step in the pocket at 100°.
  - **Detents:** bumps on the U-frame click into dimples in the pocket at both positions. The inner leg detents only in the folded position. Tune `bump_h` in `kickstand_detent` if they are too tight or too loose.

## Top covers

- **`TopCover_Left`** (40 × 31 mm) fills the space left of the F-row.
- **`TopCover_Right`** (104 × 31 mm, L-shaped) fills from the right of the F-row to behind the F20. It also hides the F-row's 90° plug and the start of the F20 and F-row cables.
- **Look:** both are sakura-pink PETG. Their plain top surfaces lie on the same 6.5° plane as the F-row case, so from above the whole setup reads as one rectangle.
- **Shell:** 2 mm top with outer skirts only. The skirts rest on support beams.
- **Cable notches** open from below, so the covers lift straight off without unplugging anything.
- **Retention (v1.10):** each cover has 2 magnet pads, described in the changelog. Lifting the whole setup keeps the covers on; pulling straight up removes them, no tools needed.
  - Pair the magnets before gluing, so that each cover magnet attracts its frame magnet.
- **Remove the right cover** before plugging or unplugging the F-row USB.

## USB routing

| Cable | Connector | Path |
|---|---|---|
| Muse65 (green) | Rear straight USB-C | Straight back at X 155, out under the F-row, then down to the desk in two R15 arcs |
| F-row (blue) | Right-side 90° USB-C (exits rearward) | Back at X 299, then down in two R15 arcs |
| F20 (orange) | Rear-left straight | Back at X 324, then down in two R15 arcs |

- **The skeleton does not hold any cables.** There are no channels, hubs or covers for them.
- **No cable bends sideways.** The F-row's turn to the rear is made by the 90° plug itself.
- No cable presses on a beam.
- Every connector has a red translucent keep-out zone covering the plug body, the strain relief and the insertion path.

## Automated checks (based on ASSUMED dimensions)

| Check | Result |
|---|---|
| Case / keycaps vs skeleton | No interference. The only contacts are the designed ones: feet on TPU cups, F-row on TPU pads |
| USB keep-outs vs skeleton / other boards | No interference |
| Cables vs skeleton / boards | No interference. Minimum bend radius R15 (assumed) |
| Independent removal (case footprint swept up 100 mm) | All three boards lift straight out. Unplug USB first |
| Key travel | Nothing above the keycaps |
| Tilt | Folded: 6.5° for all three. Stage 1: about 10.1°. Stage 2: about 11.9° |
| Desk contact | Only the TPU pads touch the desk when folded |
| Print bed | All parts ≤ 256 mm (frame split into two halves) |
| Manifold | 0 non-manifold edges on all printed parts |

**Known risks:**
- The Ø2.4 clamp pins may break after repeated assembly.
- The frame is only 1.5 mm thick at the joint and relies on the clamp plates for strength.

**Not evaluated yet:**
- Typing and gaming loads (no FEA).
- Magnet pull strength.
- The real fit of any tolerance before a test print.

## Parts list

| Part | Qty | Material |
|---|---|---|
| Frame_Left, Frame_Right | 1 each | PETG |
| Clip walls | 8 (part of the frame) | PETG |
| Clip liners | 8 | TPU 95A |
| MuseRearStop (Muse65 rear-stop liner) | 2 | TPU 95A |
| Anti-slip pads (cut from silicone sheet, or print AntiSlipPad in TPU) | 11 | Silicone |
| KickstandOuter / KickstandInner | 2 each | PETG |
| KickstandStrip (beige) | 4 | TPU 95A |
| TopCover_Left, TopCover_Right | 1 each | PETG (sakura pink) |
| Cover magnets (buy: neodymium Ø5 × 2 mm, N35+) | 8 | Neodymium |
| KickPin (Ø3 PETG) | 2 (print spares) | PETG |
| JointClamp top / bottom plates | 2 each | PETG |
| FootCup | 8 | TPU 95A |
| FnPad (F-row bearing pad) | 2 | TPU 95A |
| FnLiner (F-row wall liner) | 4 | TPU 95A |
| Test kit (`test_kit/`) | PETG 9 + TPU 5 | PETG / TPU |

## Assembly and removal

1. Print the `test_kit/` first and check the fit of the joint clamp, the kickstand, the foot-cup recesses and the pad recesses.
2. Butt the two frame halves together. Insert the bottom clamp plates from below and press the top plates down until the pin heads click.
3. Press the anti-slip pads into the frame bottom. Put the kickstands in their pockets and insert the pins.
4. Place the TPU foot cups in their recesses, and fit the liners inside the clips.
5. Place the Muse65 and the F20, then plug in their USB cables.
6. Place the F-row, then plug in its USB cable.
7. Glue the magnets into the cover pads and the frame pockets with a little CA glue, then put the covers on.
   - Pair each cover magnet with its frame magnet first, to check the orientation.
   - The frame magnet protrudes 0.9 mm; this is intended.

**Removal:** unplug a board's USB, then lift it straight out. The three boards do not interlock and each can be removed alone. The one exception is the Muse65 USB plug: it sits under the F-row, so reach in from behind or lift the F-row off first.

## Dimensions still to measure (highest priority first)

1. **Muse65:**
   - Tier inset depth (currently 1.5 mm) and top-frame height (currently 10 mm).
   - Foot thickness.
   - Underside bump and foot sizes (estimated from photos).
   - USB lateral position and height. The current margin is only 0.17 mm, so this must be measured.
2. **F20:** foot thickness and position, USB height, and the actual bevel and side-groove dimensions.
3. **F-row:** underside shape and USB height.
4. **The actual USB-C cables:** plug length and height, cable diameter, and minimum bend radius.
5. **Printer:** bed size (256 × 256 mm assumed).

## Anti-slip pads (buying instead of printing)

The frame has 11 recesses, Ø9.4 × 1 mm deep. Each pad should protrude 2 mm.

- **Buy:** 3 mm silicone or rubber sheet, about 40–60A, black. An A5 piece is enough.
- **Cut:** use a Ø10 mm hollow punch to cut **11 discs of Ø10 × 3 mm** (cut a few spares).
- **Install:** press each disc into a recess. The 0.6 mm interference holds it in place. If one is loose, add a small piece of double-sided tape at the bottom of the recess.
- 2.5 mm sheet also works (1.5 mm protrusion). Thinner is not recommended.

## Print files

### One file per plate (`print_plates/`)

Parts are already oriented and laid out for a 256 × 256 mm bed (ASSUMED). If the slicer asks whether to load the file as multiple parts, answer yes.

| File | Material | Contents |
|---|---|---|
| `Plate1_PETG_Frame_Left_repaired.stl` | PETG | Left frame |
| `Plate2_PETG_Frame_Right_repaired.stl` | PETG | Right frame |
| `Plate3_PETG_Covers_Clips_Clamps_Kickstands_repaired.stl` | PETG | 2 covers (top face down), clamp plates, kickstands, pins |
| `Plate4_TPU_FootCups_Liners_Pads.stl` | TPU 95A | Foot cups, clip liners, F-row pads and liners |
| `Plate5_TPU_AntiSlipPads_optional.stl` | TPU 95A | 11 anti-slip pads (skip if you buy silicone) |

### Compact set, 3 files (`print_ready/`)

| File | Material | Contents |
|---|---|---|
| `1_止滑墊_TPU.stl` | TPU 95A | All soft parts: anti-slip pads, foot cups, liners, F-row pads, kickstand strips |
| `2_骨架主體_PETG_repaired.stl` | PETG | Both frame halves. Together they are 205 × 305 mm, **larger than a 256 bed**: split the file into objects and move one half to a second plate |
| `3_其他部件_PETG_repaired.stl` | PETG | Covers, clamp plates, kickstand legs, pins |

### Test kit (`test_kit/`)

The test kit is cut directly from the final parts, so it has the same tolerances.

- **PETG:**
  - Frame joint pieces and clamp plates.
  - Right kickstand pocket with its U-frame and inner leg.
  - Muse65 foot-cup and pad recesses.
  - F20 foot-cup recess.
  - An integrated clip sample.
- **TPU:** Muse65 and F20 foot cups, an anti-slip pad, a clip liner, and two kickstand strips.

The print-shop instructions and test-fit checklist are in [`代工列印說明.md`](../%E4%BB%A3%E5%B7%A5%E5%88%97%E5%8D%B0%E8%AA%AA%E6%98%8E.md) (Traditional Chinese).

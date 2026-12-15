# Keyboard Skeleton — Print-Shop Guide

**English** | [繁體中文](%E4%BB%A3%E5%B7%A5%E5%88%97%E5%8D%B0%E8%AA%AA%E6%98%8E.md)

This is a shared underbody skeleton for three keyboards: a Muse65, an F1–F12 function-key bar, and an F20 numpad.

It is printed in two stages. **Print the test kit first; print the final parts only after the test fit is confirmed.**

---

## Stage 1: Test kit (print this first)

| File | Material | Parts |
|---|---|---|
| [`test_kit/1_試裝套件_PETG_repaired.stl`](test_kit/1_%E8%A9%A6%E8%A3%9D%E5%A5%97%E4%BB%B6_PETG_repaired.stl) | PLA | 11 |
| [`test_kit/2_試裝套件_TPU.stl`](test_kit/2_%E8%A9%A6%E8%A3%9D%E5%A5%97%E4%BB%B6_TPU.stl) | TPU 95A | 6 |

The test kit is made of small sections cut from the final parts, so its tolerances are exactly the same. The file name says PETG, but **print it in PLA like the final parts**, so the fit is representative. Please send the printed kit back for a test fit. **Print Stage 2 only after the fit is confirmed.**

## Stage 2: Final parts

| File | Material | Parts | Notes |
|---|---|---|---|
| [`print_ready/1_止滑墊_TPU.stl`](print_ready/1_%E6%AD%A2%E6%BB%91%E5%A2%8A_TPU.stl) | TPU 95A | 39 | Soft parts |
| [`print_ready/2_骨架主體_PLA_repaired.stl`](print_ready/2_%E9%AA%A8%E6%9E%B6%E4%B8%BB%E9%AB%94_PLA_repaired.stl) | PLA | 2 | Left and right frame halves (retaining clips are built in). About 205 × 305 mm in total: **print them on two plates** |
| [`print_ready/3_其他部件_PLA_repaired.stl`](print_ready/3_%E5%85%B6%E4%BB%96%E9%83%A8%E4%BB%B6_PLA_repaired.stl) | PLA | 12 | 2 top covers, 4 clamp plates, 4 kickstand legs, 2 kickstand pins |

### Budget option: sprued files (for per-part pricing)

The parts in each of these files are joined by thin sprue bars into **one solid**, so a shop that prices per part counts it as 1. The bars sit on the bed (2.5 × 2.0 mm in the middle, narrowing to a 1.5 × 1.5 mm neck at each part; on parts thinner than 1.5 mm the neck is as tall as the part). Snip them flush with flush cutters; only a small dot is left on the part's bottom edge.

| File | Material / color | Parts → billed |
|---|---|---|
| [`test_kit/1_試裝套件_PETG_sprued.stl`](test_kit/1_%E8%A9%A6%E8%A3%9D%E5%A5%97%E4%BB%B6_PETG_sprued.stl) | PLA | 11 → 1 |
| [`test_kit/2_試裝套件_TPU_sprued.stl`](test_kit/2_%E8%A9%A6%E8%A3%9D%E5%A5%97%E4%BB%B6_TPU_sprued.stl) | TPU 95A | 6 → 1 |
| [`print_ready/1_止滑墊_TPU_sprued.stl`](print_ready/1_%E6%AD%A2%E6%BB%91%E5%A2%8A_TPU_sprued.stl) | TPU 95A | 39 → 1 |
| [`print_ready/2_骨架主體_PLA_sprued.stl`](print_ready/2_%E9%AA%A8%E6%9E%B6%E4%B8%BB%E9%AB%94_PLA_sprued.stl) | Cream | 2 → 1 (about 205 × 305 mm, needs a large printer; otherwise print the two original parts) |
| [`print_ready/3_其他部件_PLA_sprued.stl`](print_ready/3_%E5%85%B6%E4%BB%96%E9%83%A8%E4%BB%B6_PLA_sprued.stl) | Sakura pink | 12 → 1 |

- The sprues are built on the existing layout. **Do not split or re-arrange the parts in the slicer.**
- Some shops still price sprued parts per piece. Ask before ordering.
- To regenerate: `blender -b --factory-startup --python add_sprues.py -- <stl> ...` (see [`add_sprues.py`](add_sprues.py)).

### Built-in support version (for shops that do not add supports)

Use these 3 files if a shop says the overhangs will collapse and will not add supports itself. These 3 files have **no sprue bars**; every part is separate.

- **The F1–F12 support towers are solid.** The open windows under the tower tops are filled, so they need no support. The windows were only for looks and weight, so filling them does not affect assembly.
- **Other overhangs** have 2 × 2 mm support pillars under them, with a 0.25 mm gap between the pillar top and the part. Break them off with pliers after printing.

| File | Parts | Loose support pillars | What is supported |
|---|---|---|---|
| [`test_kit/1_試裝套件_PETG_內建支撐.stl`](test_kit/1_%E8%A9%A6%E8%A3%9D%E5%A5%97%E4%BB%B6_PETG_%E5%85%A7%E5%BB%BA%E6%94%AF%E6%92%90.stl) | 11 | 25 | Kickstand pocket roof, kickstand hinges |
| [`print_ready/2_骨架主體_PLA_內建支撐.stl`](print_ready/2_%E9%AA%A8%E6%9E%B6%E4%B8%BB%E9%AB%94_PLA_%E5%85%A7%E5%BB%BA%E6%94%AF%E6%92%90.stl) | 2 | 75 | Kickstand pocket roofs (towers are now solid) |
| [`print_ready/3_其他部件_PLA_內建支撐.stl`](print_ready/3_%E5%85%B6%E4%BB%96%E9%83%A8%E4%BB%B6_PLA_%E5%85%A7%E5%BB%BA%E6%94%AF%E6%92%90.stl) | 12 | 0 | Magnet pads at both ends of the covers, kickstand leg hinges (pillars grow from the part's inner face, so they add no pieces) |

- **Turn off automatic supports in the slicer.** The supports are already in the model.
- Loose support pillars stand on the bed by themselves. If the shop prices by the number of bodies in the file, tell them these are supports, not parts.
- Pillars that grow from a part's inner face (such as inside the covers) leave a 2 × 2 mm mark there, on hidden faces only.
- Ledges narrower than 1.5 mm get no support; FDM prints them as they are. Two small overhangs on the frame (about 2 × 4 mm, 3.5 mm above the bed, next to a wall) also have no pillar.
- The TPU files do not need this version.

---

## Materials and colors

- **PLA:**
  - Cream white for the frame.
  - **Sakura pink for everything in `3_其他部件`** (top covers, clamp plates, kickstands, pins).
- **TPU 95A:**
  - White is fine.
  - **Beige for the 4 kickstand anti-slip strips.** White also works if beige is not available.

## Recommended print settings

| Setting | PLA | TPU 95A |
|---|---|---|
| Nozzle | 0.4 mm | 0.4 mm |
| Layer height | 0.2 mm | 0.2 mm |
| Walls | 3 | 3 |
| Top / bottom layers | 4 | 4 |
| Infill | 30% (clamp plates, kickstands, kickstand pins: **100%**) | 100% |
| Speed | Normal | Slow (about 20–30 mm/s) |

## Orientation and supports

- **The parts are already oriented for printing. Please do not rotate or scale them.**
- Please **turn off** the slicer's hole / XY size compensation, or tell us the compensation value you use.
- If the slicer asks whether to split the file into multiple objects, choose **Yes**.
- **Kickstands** (U-frame and inner leg) print upright, tip down. If the slicer shows overhangs, enable "support on build plate only".
- **Kickstand pins** (thin Ø3 rods with a round head at one end and a split barb at the other) have a flattened underside and print lying down.
  - Do not stand them upright.
  - Please **print 2–3 spares**.
- No other part needs support.

## Measurements to report (test kit)

Please measure these with calipers and report the actual values. Design values are in parentheses.

1. **Part C** (the piece with the long slot): slot length × width (34.8 × 10.8 mm).
2. **Part D** (the piece with the round recess): recess diameter (Ø14.8 mm).
3. **Part C:** small round recess diameter (Ø9.4 mm, for the anti-slip pad).
4. **Top clamp plate:** diameter of the 4 holes (Ø2.6 mm).
5. **Bottom clamp plate:** pin diameter (Ø2.4 mm).
6. **Kickstand pin and part B:**
   - Pin shaft diameter (Ø3.0 mm), measured away from the flattened side.
   - Hole diameter in the side walls of the part B pocket (Ø3.2 mm).
7. **Final parts** (after printing):
   - Magnet hole in the top-cover skirt pads (Ø5.2 mm, 2.1 mm deep).
   - Recess under each pad (Ø5.6 mm, 1.0 mm deep).
   - Shallow magnet pocket on the frame beams (Ø5.2 mm, 1.1 mm deep).

## Hardware (supplied by the owner, or purchased by the print shop)

- **Kickstand hinge:** the kickstand uses **printed pins**, already included in the files. No steel pins are needed.
- **Anti-slip pads** (if not printed in TPU): 3 mm silicone sheet, punched into 11 discs with a Ø10 mm hollow punch.
- **8 top-cover magnets:** neodymium Ø5 × 2 mm (N35 or stronger).
  - One goes in each of the 4 skirt pads on the covers, and one in each of the 4 shallow pockets on the frame beams.
  - Fix them with a little CA glue.
  - The frame magnet protrudes 0.9 mm above the beam. This is intended: it locates the cover.
  - **Before installing, stick the magnets together in pairs, then install each pair as a pair.** This makes sure each cover magnet attracts its frame magnet (opposite poles facing).
  - No mid-print pause is needed.

---

## (For the owner) Test-fit checklist

| Part | How to test | Expected result |
|---|---|---|
| A frame joint (left + right pieces) + top / bottom clamp plates | Align the two pieces, push the bottom plate up from below, press the top plate down | The pin heads click into the top-plate counterbores and cannot be pulled apart. They can be released by pinching the pin heads with needle-nose pliers |
| B kickstand pocket + U-frame + inner leg + pin | Push the pin through the pocket and both legs, head side first, until the barb comes out the other side | The barb clicks onto the outside and can be pushed back out by pinching it. The U-frame clicks in both the folded and deployed positions and stops at the end of its travel. The inner leg clicks into the U-frame when folded and can be flipped out on its own |
| B + 2 anti-slip strips | Slide the strips onto the leg tips | They stay on, and lie flat on the desk when deployed |
| C long slot + Muse65 foot cup | Place the foot cup in the slot | It fits without wobbling |
| C small round recess + anti-slip pad | Press the pad in | It goes in and does not fall out when flipped over |
| D round recess + F20 foot cup | Place the foot cup in the recess | It fits without wobbling |
| E built-in retaining clip + TPU liner | Stick the liner to the inside of the clip wall | The wall is straight and does not snap easily; the liner stays on |
| Final parts: top cover + magnets | Put the cover back so that the pad recesses line up with the protruding frame magnets | It slides into place and is held by the magnets. It stays on when the whole setup is lifted, and comes off when pulled straight up |

If anything is too tight or too loose, note which part and roughly by how much, and report it to the designer. The tolerances will then be adjusted and new files exported.

## Known open items

- The retaining-clip walls are now **printed as part of the frame** (no glue). The TPU liners inside the walls are separate parts. During assembly, attach them to the inside of the walls with a little glue or double-sided tape, on the frame side only, never on the keyboard.
- This is a concept design. Some keyboard dimensions were estimated from photos, so fine-tuning may be needed after the first assembly.

# Changelog

**English** | [繁體中文](CHANGELOG.zh-TW.md)

This is a summary. The full history, with every dimension, is in [CHANGELOG.zh-TW.md](CHANGELOG.zh-TW.md).

- **v1.10:** Top covers are now held by magnets; before, they only rested on the beams by gravity.
  - Each cover has two small pads (8 × 7.5 × 5 mm) at the bottom inside of its skirt, invisible from outside. Each pad holds a Ø5 × 2 mm neodymium magnet in a Ø5.2 × 2.1 pocket.
  - The matching frame magnet sits in a Ø5.2 × 1.1 pocket and protrudes 0.9 mm. That protrusion drops into a Ø5.6 × 1.0 recess in the pad, so the magnet also locates the cover. No posts or bosses are needed.
  - The magnet faces are about 0.2 mm apart.
- **v1.9.1:** Fixed the kickstand pin. The shaft and the barb lip were not connected; the shaft now runs through the lip.
  - All STLs were mesh-checked with `mesh_check.py`.
  - 12 files with zero-area faces or float-duplicate vertices were repaired losslessly and renamed `_repaired`. Vertex shift is < 0.0001 mm and dimensions are unchanged.
  - Reports: `mesh_check_before.json`, `mesh_repair_report.json`.
- **v1.9:** The kickstand hinge uses a printed Ø3 PETG pin (round head + split barb) instead of a steel pin. The left kickstand pin inserts through a channel from the left end of the F-row support.
- **v1.8:** The 8 retaining-clip walls are now printed as part of the frame. Their TPU liners stay separate.
- **v1.7:** The kickstand anti-slip strips are bevel-compensated so they lie flat when deployed. Added the `test_kit/` and the vendor print notes.
- **v1.4–v1.6:** Two-stage nested kickstand (U-frame + inner leg). It deploys to 100°, leaving an 80° acute angle at the rear.
- **v1.0–v1.3:**
  - F20 updated from the user's three-view drawing.
  - Center joint changed to a butt joint with snap clamps (no screws).
  - Flat-bottom frame that prints without supports.
- **v0.2–v0.9:**
  - Muse65 underside and profile measured or estimated.
  - All three boards set to 6.5° typing tilt.
  - Cable-management parts removed; cables run straight back.
  - Top covers added.

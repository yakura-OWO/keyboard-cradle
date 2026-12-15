# Keyboard Cradle

**English** | [繁體中文](README.zh-TW.md)

A hidden 3D-printed skeleton that holds a **Muse65**, a **12-key F1–F12 bar**, and an **F20 numpad** together as one desk setup. Nothing is glued, each keyboard lifts out on its own, and all USB ports stay clear.

![Assembled](renders/perspective.png)

| Exploded view | Two-stage kickstand |
|---|---|
| ![Exploded](renders/exploded.png) | ![Kickstand](renders/side_kickstand_stage2.png) |
| **Bare skeleton** | **Magnetic top covers** |
| ![Skeleton](renders/skeleton_bare_perspective.png) | ![Cover magnets](renders/cover_magnet_left.png) |

## Features

- **6.5° typing tilt** for all three boards, or about 10° / 12° with the two-stage kickstand.
- **Tool-free:** snap-clamped two-piece frame, magnetic top covers, printed hinge pins.
- **Non-destructive:** the keyboards rest on their own feet in TPU cups. Nothing touches the cases except low, TPU-lined clips.
- **Parametric:** every dimension is in [`build_model.py`](build_model.py). Change the numbers to fit your own keyboards.

> ⚠️ **Concept version.** Some dimensions are still estimates and have not been checked by a physical test fit. Print the [test kit](test_kit/) first.

## Print it

| Step | Files |
|---|---|
| 1. Test fit | [`test_kit/`](test_kit/) |
| 2. Print (3-file set) | [`print_ready/`](print_ready/), or one file per plate in [`print_plates/`](print_plates/) |
| 3. Buy | 8 × Ø5 × 2 mm neodymium magnets, a little CA glue, and optionally 3 mm silicone sheet for the anti-slip pads |

Use PETG for the rigid parts (sakura pink) and TPU 95A for the soft parts. Print-shop notes and the test-fit checklist: [PRINT_GUIDE.md](PRINT_GUIDE.md).

### What is in the 3-file set

**[`1_止滑墊_TPU.stl`](print_ready/1_%E6%AD%A2%E6%BB%91%E5%A2%8A_TPU.stl)**: 39 soft parts (foot cups, liners, anti-slip pads)

[![TPU pads](renders/print_ready_1_tpu_pads.png)](print_ready/1_%E6%AD%A2%E6%BB%91%E5%A2%8A_TPU.stl)

**[`2_骨架主體_PLA_repaired.stl`](print_ready/2_%E9%AA%A8%E6%9E%B6%E4%B8%BB%E9%AB%94_PLA_repaired.stl)**: the two frame halves, 205 × 305 mm together. Print them on separate plates if your bed is smaller.

[![Frame halves](renders/print_ready_2_frame.png)](print_ready/2_%E9%AA%A8%E6%9E%B6%E4%B8%BB%E9%AB%94_PLA_repaired.stl)

**[`3_其他部件_PLA_repaired.stl`](print_ready/3_%E5%85%B6%E4%BB%96%E9%83%A8%E4%BB%B6_PLA_repaired.stl)**: 12 parts (2 top covers, 4 clamp plates, 4 kickstand legs, 2 hinge pins)

[![Other parts](renders/print_ready_3_other_parts.png)](print_ready/3_%E5%85%B6%E4%BB%96%E9%83%A8%E4%BB%B6_PLA_repaired.stl)

## Customize

Open Blender 5.3, then run in the Python console:

```python
p = r"<repo path>/build_model.py"
exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
```

Then run [`render_views.py`](render_views.py), [`make_print_plates.py`](make_print_plates.py) and [`mesh_check.py`](mesh_check.py) the same way.

## Docs

- [Design details](docs/design.md): layout, structure, kickstand, covers, cable routing, checks, parts list, assembly
- [Changelog](CHANGELOG.md)
- [Parameters](parameters.json) · [Check report](check_report.json) · [Blender file](keyboard_skeleton_concept.blend) · [Part STLs](stl/) · [Renders](renders/)

## License

[CC BY-NC-SA 4.0](LICENSE): free to print, modify and share with credit; no commercial use.
Muse65 and F20 belong to their respective owners. This project is not affiliated with them.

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

Use PETG for the rigid parts (sakura pink) and TPU 95A for the soft parts. Print-shop notes and the test-fit checklist are in [`代工列印說明.md`](%E4%BB%A3%E5%B7%A5%E5%88%97%E5%8D%B0%E8%AA%AA%E6%98%8E.md) (Traditional Chinese).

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

# -*- coding: utf-8 -*-
"""渲染視圖 (先執行 build_model.py)。輸出至 renders/。"""
import bpy, math, os
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'

# 世界背景
w = sc.world or bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.06, 0.06, 0.065, 1)
bg.inputs[1].default_value = 1.0

# 燈光 (KBS_ 前綴, 可重建)
lc = bpy.data.collections.get("KBS_Render") or bpy.data.collections.new("KBS_Render")
if lc.name not in sc.collection.children:
    sc.collection.children.link(lc)
for o in list(lc.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def light(name, typ, loc, rot, energy, size=None):
    ld = bpy.data.lights.new(name, typ)
    ld.energy = energy
    if size and typ == 'AREA':
        ld.size = size
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = rot
    lc.objects.link(o)


light("KBS_Sun", 'SUN', (0, 0, 500), (math.radians(40), math.radians(10), math.radians(-30)), 3.5)
light("KBS_Fill", 'SUN', (0, 0, 500), (math.radians(-60), math.radians(0), math.radians(160)), 1.2)
light("KBS_SideKey", 'SUN', (0, 0, 500), (0, math.radians(60), 0), 2.0)
light("KBS_Under", 'SUN', (0, 0, -500), (math.radians(160), 0, math.radians(20)), 2.5)
dl = bpy.data.objects.get("Light")
if dl:
    dl.hide_render = True

C = Vector((196.5, 87.0, 15.0))


def cam(name, loc, ortho=None, target=C, lens=50):
    cd = bpy.data.cameras.new(name)
    cd.clip_start, cd.clip_end = 1, 10000
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    o = bpy.data.objects.new(name, cd)
    o.location = loc
    d = target - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    lc.objects.link(o)
    return o


VIEWS = {
    "front": cam("KBS_Cam_Front", (196.5, -900, 25), 440, Vector((196.5, 0, 25))),
    "top": cam("KBS_Cam_Top", (196.5, 87, 900), 450, Vector((196.5, 87.0001, 0))),
    "side": cam("KBS_Cam_Side", (1200, 95, 22), 250, Vector((0, 95, 22))),
    "side_left": cam("KBS_Cam_SideLeft", (-900, 70, 22), 200, Vector((400, 70, 22))),
    "bottom": cam("KBS_Cam_Bottom", (196.5, 87, -900), 450, Vector((196.5, 87.0001, 0))),
    "perspective": cam("KBS_Cam_Persp", (-120, -430, 330), None, C, 40),
    "perspective_rear": cam("KBS_Cam_PerspRear", (560, 520, 300), None, C, 40),
}


def render(view, fname):
    sc.camera = VIEWS[view]
    sc.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath


def set_hidden(names_pred, hide):
    for o in list(bpy.data.collections["KBS"].all_objects):
        if o is not None and names_pred(o):
            o.hide_render = hide
            o.hide_viewport = hide


out = []
# 1) 組裝狀態, 隱藏禁區
set_hidden(lambda o: o.get("role") == "keepout" or o.name.startswith("TestCoupon"), True)
for v in ["front", "top", "side", "side_left", "bottom", "perspective", "perspective_rear"]:
    out.append(render(v, f"{v}.png"))

# 1b) 腳架展開 (側視)
legs = [o for o in bpy.data.collections["KBS"].all_objects if o.get("kickstand")]
for stage, tag in ((1, "stage1"), (2, "stage2")):
    for o in legs:
        o.rotation_euler.x = o.get("deploy", math.pi / 2) if o.get("stage") == stage else 0.0
    out.append(render("side", f"side_kickstand_{tag}.png"))
    out.append(render("bottom", f"bottom_kickstand_{tag}.png"))
for o in legs:
    o.rotation_euler.x = 0.0

# 2) 骨架單獨 (隱藏鍵盤)
set_hidden(lambda o: o.get("role") == "keyboard", True)
out.append(render("perspective", "skeleton_only_perspective.png"))
out.append(render("perspective_rear", "skeleton_only_rear.png"))
out.append(render("top", "skeleton_only_top.png"))
# 純骨架: 再隱藏線材與上蓋
_bare = lambda o: o.get("role") == "cable" or o.name.startswith("TopCover")
set_hidden(_bare, True)
out.append(render("perspective", "skeleton_bare_perspective.png"))
out.append(render("perspective_rear", "skeleton_bare_rear.png"))
out.append(render("top", "skeleton_bare_top.png"))
set_hidden(_bare, False)

# 3) USB 走線圖: 隱藏鍵帽與功能鍵盤, 顯示禁區
set_hidden(lambda o: o.get("role") == "keyboard", False)
set_hidden(lambda o: o.get("role") == "keyboard" and ("Keycap" in o.name or o.get("kb") == "fn"), True)
set_hidden(lambda o: o.get("role") == "keepout", False)
out.append(render("top", "usb_routing_top.png"))
out.append(render("perspective_rear", "usb_routing_rear.png"))
set_hidden(lambda o: o.get("role") == "keyboard", False)
set_hidden(lambda o: o.get("role") == "keepout", True)

# 4) 爆炸圖
OFF = {}
for o in bpy.data.collections["KBS"].all_objects:
    r = o.get("role")
    dz = 0
    dx = 0
    if r == "keyboard":
        dz = 120 if o.get("kb") != "fn" else 150
    elif r == "printed" and o.get("material") == "TPU95A":
        dz = 45
    elif r == "printed" and (o.name.startswith("TopCover") or o.name.startswith("SakuraInlay")):
        dz = 90 if o.name.startswith("TopCover") else 105
    elif r == "printed" and o.name.startswith("Clip_"):
        dz = 25
    elif r == "printed" and (o.name.startswith("Cable") ):
        dz = 30
    elif r == "cable":
        dz = 30
    if o.name.startswith("Frame_Right"):
        dx = 25
    if o.name.startswith("Frame_Left"):
        dx = -10
    OFF[o.name] = Vector((dx, 0, dz))
    o.location += OFF[o.name]
sc.camera = VIEWS["perspective"]
VIEWS["perspective"].location = Vector((-200, -560, 430))
VIEWS["perspective"].rotation_euler = (Vector((196.5, 87, 60)) - VIEWS["perspective"].location).to_track_quat('-Z', 'Y').to_euler()
out.append(render("perspective", "exploded.png"))
for n, d in OFF.items():
    bpy.data.objects[n].location -= d
VIEWS["perspective"].location = Vector((-120, -430, 330))
VIEWS["perspective"].rotation_euler = (C - VIEWS["perspective"].location).to_track_quat('-Z', 'Y').to_euler()
# 5) 夾扣件特寫 (爆開: 上板往上, 下板往下)
VIEWS["joint"] = cam("KBS_Cam_Joint", (150, -40, 70), None, Vector((200, 17, 2)), 60)
set_hidden(lambda o: o.get("role") in ("keyboard", "cable", "keepout") or o.name.startswith("TopCover") or o.name.startswith("TestCoupon"), True)
_jo = {o.name: (12 if "_Top_" in o.name else -12) for o in bpy.data.objects if o.name.startswith("JointClamp")}
for n_, dz_ in _jo.items():
    bpy.data.objects[n_].location.z += dz_
out.append(render("joint", "joint_clamp_exploded.png"))
for n_, dz_ in _jo.items():
    bpy.data.objects[n_].location.z -= dz_
out.append(render("joint", "joint_clamp_assembled.png"))
set_hidden(lambda o: o.get("role") in ("keyboard", "cable") or o.name.startswith("TopCover"), False)
set_hidden(lambda o: o.name.startswith("TestCoupon"), False)
sc.camera = VIEWS["perspective"]
result = {"renders": out}

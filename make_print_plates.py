# 把已建好的列印件轉成列印方向、排版, 每一盤匯出成一個 STL (在 Blender 內執行, 需先跑 build_model.py)
import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

# PRINT_SET: "plates" (每盤一檔, 預設) 或 "ready3" (使用者要求的 3 個檔: 止滑墊 / 骨架主體 / 其他部件)
PRINT_SET = globals().get("PRINT_SET", "plates")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), {"ready3": "print_ready", "testkit": "test_kit"}.get(PRINT_SET, "print_plates"))
BED = 256.0          # ASSUMED 列印平台
MARGIN = 3.0         # 平台邊緣留白
SPACING = 5.0        # 零件間距
os.makedirs(OUT, exist_ok=True)

COLL_NAME = "KBS_PrintPlates"
if COLL_NAME in bpy.data.collections:
    c = bpy.data.collections[COLL_NAME]
    for o in list(c.objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(d)
else:
    c = bpy.data.collections.new(COLL_NAME)
    bpy.context.scene.collection.children.link(c)


def baked_copy(src):
    """複製零件並把世界變換寫進網格 (含修改器結果)"""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
    me.transform(src.matrix_world)
    ob = bpy.data.objects.new("PP_" + src.name, me)
    c.objects.link(ob)
    return ob


def best_down_rotation(me):
    """找面積最大的『最外側平面』, 回傳把它轉成朝下 (-Z) 的旋轉矩陣"""
    bm = bmesh.new(); bm.from_mesh(me)
    groups = {}
    for f in bm.faces:
        n = f.normal
        if n.length < 0.5:
            continue
        key = (round(n.x, 3), round(n.y, 3), round(n.z, 3))
        d = n.dot(f.calc_center_median())
        g = groups.setdefault(key, {})
        dk = round(d, 2)
        g[dk] = g.get(dk, 0.0) + f.calc_area()
    best, best_area = None, -1.0
    for key, planes in groups.items():
        n = Vector(key).normalized()
        dmax = max(n.dot(v.co) for v in bm.verts)
        area = sum(a for dk, a in planes.items() if abs(dk - dmax) < 0.05)
        if area > best_area:
            best, best_area = n, area
    bm.free()
    q = best.rotation_difference(Vector((0, 0, -1)))
    return q.to_matrix().to_4x4()


def place_flat(ob, rot=None):
    me = ob.data
    if rot is None:
        rot = best_down_rotation(me)
    me.transform(rot)
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    me.transform(Matrix.Translation(-lo))
    me.update()
    hi = Vector((max(v.co.x for v in me.vertices), max(v.co.y for v in me.vertices), max(v.co.z for v in me.vertices)))
    return hi  # 尺寸


def pack(objs_sizes):
    """簡單層架排版: 依高度 (Y) 排序, 一列一列放; 回傳是否全部放得下"""
    items = sorted(objs_sizes, key=lambda t: -t[1].y)
    x, y, row_h = MARGIN, MARGIN, 0.0
    for ob, s in items:
        if x + s.x > BED - MARGIN:
            x, y, row_h = MARGIN, y + row_h + SPACING, 0.0
        ob.data.transform(Matrix.Translation((x, y, 0)))
        x += s.x + SPACING
        row_h = max(row_h, s.y)
    return y + row_h <= BED - MARGIN


def all_printed():
    return [o for o in bpy.data.objects if o.get("role") == "printed" and not o.name.startswith("PP_")]


petg = [o for o in all_printed() if o.get("material") == "PETG"]
tpu = [o for o in all_printed() if o.get("material") == "TPU95A"]
PLATES_DEFAULT = {
    "Plate1_PETG_Frame_Left": [o for o in petg if o.name.startswith("Frame_Left")],
    "Plate2_PETG_Frame_Right": [o for o in petg if o.name.startswith("Frame_Right")],
    "Plate3_PETG_Covers_Clips_Clamps_Kickstands": [o for o in petg if not o.name.startswith("Frame_")],
    "Plate4_TPU_FootCups_Liners_Pads": [o for o in tpu if not o.name.startswith("AntiSlipPad")],
    "Plate5_TPU_AntiSlipPads_optional": [o for o in tpu if o.name.startswith("AntiSlipPad")],
}
PLATES_READY3 = {
    "1_止滑墊_TPU": tpu,
    "2_骨架主體_PETG": [o for o in petg if o.name.startswith("Frame_")],
    "3_其他部件_PETG": [o for o in petg if not o.name.startswith("Frame_")],
}


def cut(src, name, x0, x1, y0, y1, z0=-1.0, z1=12.0):
    """從真實零件切出一小塊 (公差與正式件完全相同)"""
    ob = bpy.data.objects.new(name, src.data.copy())
    c.objects.link(ob)
    ob.matrix_world = src.matrix_world.copy()
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.LocRotScale(Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), None,
                                                                    Vector((x1 - x0, y1 - y0, z1 - z0))))
    bme = bpy.data.meshes.new("tk_box"); bm.to_mesh(bme); bm.free()
    box = bpy.data.objects.new("tk_box", bme); c.objects.link(box)
    md = ob.modifiers.new("cut", 'BOOLEAN'); md.operation = 'INTERSECT'; md.solver = 'EXACT'; md.object = box
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)
    bpy.data.objects.remove(box); bpy.data.meshes.remove(bme)
    return ob


def wb(o):
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])


TEMP = []
if PRINT_SET == "testkit":
    O = bpy.data.objects
    FL, FR = O["Frame_Left_PETG"], O["Frame_Right_PETG"]
    for o in O:
        if o.get("kickstand"):
            o.rotation_euler.x = 0.0          # 腳架以收起狀態切
    bpy.context.view_layer.update()
    ko_lo, ko_hi = wb(O["KickstandOuter_R_PETG"])
    pad = min((o for o in tpu if o.name.startswith("AntiSlipPad")),
              key=lambda o: ((wb(o)[0] + wb(o)[1]) / 2 - Vector((272, 99, 0))).xy.length)
    TEMP = [
        cut(FL, "TKFrame_A_Joint_Left", 182, 200.3, 7, 27),                     # A 骨架接縫 (左)
        cut(FR, "TKFrame_A_Joint_Right", 199.9, 218, 7, 27),                    # A 骨架接縫 (右)
        cut(FR, "TKFrame_B_KickstandPod", ko_lo.x - 4, ko_hi.x + 4, ko_lo.y - 3, ko_hi.y + 3.5),   # B 腳架收納座
        cut(FR, "TKFrame_C_MusePocket_PadPocket", 259, 303, 89, 109),           # C Muse 長條腳墊杯凹槽 + 止滑墊凹槽
        cut(FR, "TKFrame_D_F20Pocket", 309, 333, 98, 122),                      # D F20 圓形腳墊杯凹槽
        cut(FL, "TKFrame_E_Clip", -3, 5, 9, 25),                                # E 一體式限位扣 (Muse 左前)
    ]
    PLATES = {
        "1_試裝套件_PETG": TEMP + [O["JointClamp_Front_Top_PETG"], O["JointClamp_Front_Bottom_PETG"],
                               O["KickstandOuter_R_PETG"], O["KickstandInner_R_PETG"], O["KickPin_R_PETG"]],
        "2_試裝套件_TPU": [O["FootCup_Muse_4_TPU"], O["FootCup_F20_3_TPU"], pad, O["Clip_Muse_L_Front_Liner_TPU"],
                          O["KickstandStripOuter_R_TPU"], O["KickstandStripInner_R_TPU"]],
    }
else:
    PLATES = PLATES_READY3 if PRINT_SET == "ready3" else PLATES_DEFAULT
KEEP_ORIENT = ("Frame_Left", "Frame_Right", "TKFrame", "JointClamp", "Clip_", "KickPin")   # 這些維持組裝方向 (底面本來就平)

report = {}
for plate, srcs in PLATES.items():
    made = []
    for s in srcs:
        ob = baked_copy(s)
        rot = Matrix.Identity(4) if s.name.startswith(KEEP_ORIENT) else None
        made.append((ob, place_flat(ob, rot)))
    fits = pack(made)
    bpy.ops.object.select_all(action='DESELECT')
    for ob, _ in made:
        ob.hide_set(False)
        ob.select_set(True)
    bpy.context.view_layer.objects.active = made[0][0]
    path = os.path.join(OUT, plate + ".stl")
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True)
    xs = [v.co.x for ob, _ in made for v in ob.data.vertices]
    ys = [v.co.y for ob, _ in made for v in ob.data.vertices]
    zs = [v.co.z for ob, _ in made for v in ob.data.vertices]
    report[plate] = {"parts": len(made), "fits_bed": fits and max(xs) <= BED and max(ys) <= BED,
                     "extent_xy": [round(max(xs), 1), round(max(ys), 1)], "zmin": round(min(zs), 3), "zmax": round(max(zs), 1)}
    for ob, _ in made:
        ob.hide_set(True)
bpy.ops.object.select_all(action='DESELECT')
for o in TEMP:
    d = o.data
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(d)
result = report

# 把一盤 STL 裡的所有零件用「好剪的細連接桿」連成單一實體, 讓按件計費的代印只算 1 件.
# 不改原檔, 另存 <原名>_sprued.stl.
# 在 Blender 內: g={"FILES": [stl,...]}; exec(open(this, encoding="utf-8").read(), g)  (結果放在獨立場景 KBS_Sprued)
# 命令列 (不需開 Blender 介面):
#   blender -b --factory-startup --python add_sprues.py -- <stl> [<stl> ...] [--supports]
#   --supports: 在懸空處加可掰掉的支撐柱, 另存 <原名>_內建支撐_sprued.stl
#   --no-sprues: 不加連接桿 (零件各自獨立), 另存 <原名>[_內建支撐].stl
# 連接桿: 貼平台 (z=0), 中段粗 (好拿不易斷), 兩端接零件處縮成細頸, 斜口鉗一剪就掉, 只在零件底邊留一個小點.
import bpy, bmesh, os, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# 代工的薄壁檢查會把 < 1 mm 的地方標紅 (v1 的 0.8 x 0.6 細頸被退件), 所以最細處用 1.5 mm
BODY_W, BODY_H = 2.5, 2.0     # 中段 寬/高 (mm)
NECK_W, NECK_H = 1.5, 1.5     # 接零件處的頸 寬/高 (mm); 高度不超過該零件本身厚度
NECK_L, TAPER_L = 1.0, 1.0    # 頸長、漸縮長 (mm)
EMBED = 0.5                   # 伸進零件內的長度, 讓連接桿與零件熔成一體
SAMPLE = 0.5                  # 底邊取樣間距 (mm)
CLEAR_Z = 2.4                 # 連接桿經過處, 其他零件在這高度以下有東西就算擋到


def split_parts(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.mesh.separate(type='LOOSE')
    return list(bpy.context.selected_objects)


def bottom_points(ob):
    """零件貼平台那一面 (z≈0) 的邊上取樣點"""
    me = ob.data
    pts = []
    for e in me.edges:
        a, b = me.vertices[e.vertices[0]].co, me.vertices[e.vertices[1]].co
        if a.z < 0.01 and b.z < 0.01:
            n = max(1, int((a - b).length / SAMPLE))
            pts += [a.lerp(b, i / n).to_2d() for i in range(n + 1)]
    return pts


def closest(pa, pb):
    best = (1e9, None, None)
    for a in pa:
        for b in pb:
            d = (a - b).length_squared
            if d < best[0]:
                best = (d, a, b)
    return math.sqrt(best[0]), best[1], best[2]


def blocked(a, b, trees, ia, ib):
    d = (b - a).length
    n = max(2, int(d / 0.3))
    for i in range(1, n):
        p = a.lerp(b, i / n)
        for k, t in enumerate(trees):
            # 接觸端附近碰到要接的那件本身沒關係 (凹角裡的連接桿會稍微貼到牆)
            if (k == ia and (p - a).length < 2.0) or (k == ib and (p - b).length < 2.0):
                continue
            for off in (Vector((0, 0)), (b - a).orthogonal().normalized() * BODY_W / 2, -(b - a).orthogonal().normalized() * BODY_W / 2):
                q = p + off
                hit = t.ray_cast(Vector((q.x, q.y, -1.0)), Vector((0, 0, 1)), CLEAR_Z + 1.0)
                if hit[0] is not None:
                    return True
    return False


def bar_mesh(a, b, ha=NECK_H, hb=NECK_H):
    """a, b: 2D 接觸點 (各在一個零件底邊上). 回傳封閉的連接桿網格"""
    u = (b - a).normalized()
    s, e = a - u * EMBED, b + u * EMBED
    L = (e - s).length
    gap = (b - a).length
    nl, tl = NECK_L, TAPER_L
    if gap < 2 * (nl + tl) + 0.4:               # 間距太短就把細頸、漸縮等比縮短
        k = max(0.1, (gap - 0.4) / (2 * (nl + tl)))
        nl, tl = nl * k, tl * k
    ha, hb = min(NECK_H, ha), min(NECK_H, hb)
    prof = [(0, NECK_W, ha), (EMBED + nl, NECK_W, ha), (EMBED + nl + tl, BODY_W, BODY_H),
            (L - EMBED - nl - tl, BODY_W, BODY_H), (L - EMBED - nl, NECK_W, hb), (L, NECK_W, hb)]
    side = Vector((-u.y, u.x))
    bm = bmesh.new()
    rings = []
    for t, w, h in prof:
        c = s + u * t
        ring = [bm.verts.new((c.x + side.x * sx * w / 2, c.y + side.y * sx * w / 2, z))
                for sx, z in ((-1, 0.0), (1, 0.0), (1, h), (-1, h))]
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("sprue"); bm.to_mesh(me); bm.free()
    return me


def mesh_stats(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    r = {"boundary_edges": sum(1 for e in bm.edges if len(e.link_faces) == 1),
         "nonmanifold_edges": sum(1 for e in bm.edges if len(e.link_faces) > 2)}
    bm.verts.ensure_lookup_table()
    seen, n = set(), 0
    for v in bm.verts:
        if v.index in seen:
            continue
        n += 1; st = [v]; seen.add(v.index)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index); st.append(y)
    r["islands"] = n
    r["volume_mm3"] = round(bm.calc_volume(), 1)
    bm.free()
    return r


SCENE = "KBS_Sprued"   # 只在這個獨立場景工作, 不碰模型場景


def use_scene():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    if bpy.context.window:
        bpy.context.window.scene = sc
    return sc


# 不同顏色的零件不能連在一起 (單色機一次只印一色): 依高度分組另存
# 檔名關鍵字: (高度門檻 mm, 高於門檻的組名, 其餘組名)
COLOR_SPLIT = {}   # 例: {"3_其他部件": (30.0, "上蓋_粉", "其他_白")}; 目前全部同色, 不拆


# ---- 內建支撐 (SUPPORTS=True 或命令列 --supports): 給「不幫忙加支撐」的代工用 ----
SUPPORTS = globals().get("SUPPORTS", "--supports" in sys.argv)
SPRUES = globals().get("SPRUES", "--no-sprues" not in sys.argv)
# 內建支撐版另外把 F1–F12 支撐塔頂板下的鏤空窗填成實心 (省掉整片支撐; 窗只是外觀/減重, 沒有東西穿過).
# 列印座標 (mm), 量自 print_ready 的骨架檔; 範圍 = 塔外框 x 塔窗高度 (BT+5 ~ 頂板下緣), 上下各多 0.05 伸進實心部分.
FILLS = {"2_骨架主體": [(66.875, 98.475, 118.7, 152.163, 8.45, 13.515),     # 右段 (功能列右端支撐塔)
                        (38.475, 70.075, 271.363, 304.827, 8.45, 13.515)]}  # 左段 (功能列左端支撐塔)
SUP_DROP = 1.5        # 懸空面離下方 > 這個高度才加支撐 (mm)
SUP_MIN_AREA = 2.0    # 懸空區面積 < 這個就不管 (mm^2), 例如卡勾倒鉤
SUP_W = (2.0, 1.5)    # 支撐柱邊長 (mm), 放不下 2.0 才改 1.5
SUP_STEP = 4.0        # 大面積懸空處的支撐柱間距 (mm)
SUP_GAP = 0.25        # 柱頂與零件之間的縫, 印完可掰掉 (mm)
SUP_NARROW = 1.5      # 寬度小於這個的窄邊 FDM 可直接印, 不加支撐 (mm)


def box_mesh(x, y, w, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x + v.co.x * w, y + v.co.y * w, z0 + (v.co.z + 0.5) * (z1 - z0)))
    me = bpy.data.meshes.new("support"); bm.to_mesh(me); bm.free()
    return me


def union_into(part, objs):
    """把 objs 用精確布林聯集併進 part (會處理彼此重疊)"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    tool = objs[0]
    md = part.modifiers.new("u", 'BOOLEAN'); md.operation = 'UNION'; md.solver = 'EXACT'; md.use_self = True; md.object = tool
    bpy.context.view_layer.objects.active = part
    bpy.ops.object.modifier_apply(modifier="u")
    me = tool.data; bpy.data.objects.remove(tool); bpy.data.meshes.remove(me)


def apply_fills(parts, path):
    boxes = next((v for k, v in FILLS.items() if k in os.path.basename(path)), [])
    for (x0, x1, y0, y1, z0, z1) in boxes:
        c = Vector(((x0 + x1) / 2, (y0 + y1) / 2))
        part = next(p for p in parts if p.bound_box and min((p.matrix_world @ Vector(b)).x for b in p.bound_box) < c.x < max((p.matrix_world @ Vector(b)).x for b in p.bound_box)
                    and min((p.matrix_world @ Vector(b)).y for b in p.bound_box) < c.y < max((p.matrix_world @ Vector(b)).y for b in p.bound_box))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
        me = bpy.data.meshes.new("fill"); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("fill", me); bpy.context.scene.collection.objects.link(ob)
        union_into(part, [ob])
    return len(boxes)


def add_supports(parts):
    """在每個零件的危險懸空區下方加支撐柱. 柱子站在零件上的併進該零件; 站在平台上的變成新的一件 (之後由連接桿接起來)"""
    down, up = Vector((0, 0, -1)), Vector((0, 0, 1))
    new_parts, n_fused, n_bed, missed, narrow = [], 0, 0, [], []
    for part in parts:
        bm = bmesh.new(); bm.from_mesh(part.data); bm.transform(part.matrix_world); bm.faces.ensure_lookup_table()
        tree = BVHTree.FromBMesh(bm)
        bad = set()
        for f in bm.faces:
            c = f.calc_center_median()
            if f.normal.z < -0.707 and c.z > 0.05:
                hit = tree.ray_cast(c - Vector((0, 0, 0.01)), down)
                if (hit[3] if hit[0] else c.z) > SUP_DROP:
                    bad.add(f.index)
        seen, regions = set(), []
        for i in bad:
            if i in seen:
                continue
            st, fs = [bm.faces[i]], []
            seen.add(i)
            while st:
                g = st.pop(); fs.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h.index in bad and h.index not in seen:
                            seen.add(h.index); st.append(h)
            if sum(g.calc_area() for g in fs) >= SUP_MIN_AREA:
                regions.append(fs)
        fused = []

        def try_pillar(x, y, idx, w):
            top_z = max(v.co.z for g in idx.values() for v in g.verts) + 0.5
            hit = tree.ray_cast(Vector((x, y, top_z)), down)
            if hit[0] is None or hit[2] not in idx:
                return None
            zc = hit[0].z
            below = tree.ray_cast(hit[0] - Vector((0, 0, 0.01)), down)
            zbase = below[0].z if below[0] is not None else 0.0
            ztop = zc
            for dx in (-w / 2, w / 2):
                for dy in (-w / 2, w / 2):
                    # 每個角各自往下找懸空面 (懸空面可能是斜的或圓弧)
                    h = tree.ray_cast(Vector((x + dx, y + dy, top_z)), down)
                    if h[0] is None or h[1].z > -0.5 or abs(h[0].z - zc) > 1.0:
                        return None            # 角落不在同一塊懸空面底下
                    d = tree.ray_cast(h[0] - Vector((0, 0, 0.01)), down)
                    zb = d[0].z if d[0] is not None else 0.0
                    if abs(zb - zbase) > 0.3:
                        return None            # 柱腳底下高低不平, 或柱子會穿進零件
                    ztop = min(ztop, h[0].z)
            if ztop - SUP_GAP - zbase < 0.8:
                return None
            if zbase == 0.0:                   # 站在平台上的柱子要離零件 >= 0.8 mm, 連接桿才接得上
                m = w / 2 + 0.8
                for dx in (-m, 0, m):
                    for dy in (-m, 0, m):
                        u = tree.ray_cast(Vector((x + dx, y + dy, -0.5)), up)   # 從平台下方打, 才抓得到貼地的牆
                        if u[0] is not None and u[0].z < ztop - 0.3:
                            return None
            return box_mesh(x, y, w, zbase - (0.3 if zbase > 0 else 0.0), ztop - SUP_GAP), zbase > 0

        for fs in regions:
            idx = {g.index: g for g in fs}
            vs = [v.co for g in fs for v in g.verts]
            x0, x1 = min(v.x for v in vs), max(v.x for v in vs)
            y0, y1 = min(v.y for v in vs), max(v.y for v in vs)
            if min(x1 - x0, y1 - y0) < SUP_NARROW:
                narrow.append([round(x1 - x0, 1), round(y1 - y0, 1), round(min(v.z for v in vs), 1)])
                continue
            nx, ny = max(1, round((x1 - x0) / SUP_STEP)), max(1, round((y1 - y0) / SUP_STEP))
            pts = [(x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny) for i in range(nx) for j in range(ny)]
            pts += [g.calc_center_median().to_2d()[:] for g in sorted(fs, key=lambda g: -g.calc_area())[:6]]
            placed = []
            for w in SUP_W:
                for x, y in pts:
                    if any(abs(x - px) < w + 1.0 and abs(y - py) < w + 1.0 for px, py in placed):   # 柱間至少 1 mm, 連接桿才接得上
                        continue
                    r = try_pillar(x, y, idx, w)
                    if r:
                        me, on_part = r
                        placed.append((x, y))
                        ob = bpy.data.objects.new("support", me)
                        bpy.context.scene.collection.objects.link(ob)
                        if on_part:
                            fused.append(ob); n_fused += 1
                        else:
                            new_parts.append(ob); n_bed += 1
                if placed:
                    break
            if not placed:                      # 放不下支撐柱的懸空區, 回報出來
                missed.append([round(sum(g.calc_area() for g in fs), 1), round(x0, 1), round(y0, 1), round(min(v.z for v in vs), 1)])
        bm.free()
        if fused:
            union_into(part, fused)
    return parts + new_parts, {"supports_on_part": n_fused, "supports_on_bed": n_bed, "unsupported_regions": missed, "narrow_ledges_skipped": narrow}


def process(path):
    use_scene()
    base = os.path.splitext(path)[0].replace("_repaired", "")
    bpy.ops.wm.stl_import(filepath=path)
    parts = split_parts(bpy.context.selected_objects[0])
    sup_info = {}
    if SUPPORTS:
        n_fill = apply_fills(parts, path)
        parts, sup_info = add_supports(parts)
        sup_info["filled_boxes"] = n_fill
        base += "_內建支撐"
    if not SPRUES:
        return [dict(merge_only(parts, base), **sup_info)]
    rule = next((v for k, v in COLOR_SPLIT.items() if k in os.path.basename(path)), None)
    if rule is None:
        return [dict(sprue_group(parts, base + "_sprued"), **sup_info)]
    h, tall, rest = rule
    hi = [p for p in parts if p.dimensions.z > h]
    lo = [p for p in parts if p.dimensions.z <= h]
    return [sprue_group(hi, base + "_" + tall + "_sprued"), sprue_group(lo, base + "_" + rest + "_sprued")]


def merge_only(parts, base):
    """不加連接桿: 零件各自獨立, 只合成一個檔"""
    name = os.path.basename(base)
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = parts[0]
    st = mesh_stats(body)
    out = base + ".stl"
    bpy.ops.object.select_all(action='DESELECT'); body.select_set(True)
    bpy.ops.wm.stl_export(filepath=out, export_selected_objects=True)
    body.name = name
    return {"file": os.path.basename(out), "objects": len(parts), **st}


def sprue_group(parts, base):
    name = os.path.basename(base)
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    n = len(parts)
    pts = [bottom_points(p) for p in parts]
    trees = [BVHTree.FromObject(p, bpy.context.evaluated_depsgraph_get()) for p in parts]
    cands = []
    for i in range(n):
        for j in range(i + 1, n):
            d, a, b = closest(pts[i], pts[j])
            if d < 40.0:
                cands.append((d, i, j, a, b))
    cands.sort(key=lambda c: c[0])
    root = list(range(n))

    def find(x):
        while root[x] != x:
            root[x] = root[root[x]]; x = root[x]
        return x
    bars = []
    for d, i, j, a, b in cands:             # 最小生成樹: 每件只接最短、不被擋到的桿
        if find(i) == find(j) or d < 0.5 or blocked(a, b, trees, i, j):
            continue
        root[find(i)] = find(j)
        bars.append((round(d, 2), i, j))
        ob = bpy.data.objects.new("sprue", bar_mesh(a, b, parts[i].dimensions.z, parts[j].dimensions.z))
        bpy.context.scene.collection.objects.link(ob)
        parts.append(ob)
    groups = len({find(i) for i in range(n)})
    before_vol = sum(mesh_stats(p)["volume_mm3"] for p in parts[:n])
    # 合併後用精確布林聯集熔成單一實體
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts[1:n]:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; parts[0].select_set(True)
    bpy.ops.object.join()
    body = parts[0]
    spr = parts[n:]
    if spr:
        bpy.ops.object.select_all(action='DESELECT')
        for s in spr:
            s.select_set(True)
        bpy.context.view_layer.objects.active = spr[0]
        bpy.ops.object.join()
        sp = spr[0]
        md = body.modifiers.new("u", 'BOOLEAN'); md.operation = 'UNION'; md.solver = 'EXACT'; md.use_self = True; md.object = sp
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier="u")
        bpy.data.objects.remove(sp)
    st = mesh_stats(body)
    out = base + ".stl"
    bpy.ops.object.select_all(action='DESELECT'); body.select_set(True)
    bpy.ops.wm.stl_export(filepath=out, export_selected_objects=True)
    body.name = name
    return {"file": os.path.basename(out), "parts": n, "bars": len(bars), "unconnected_groups": groups,
            "bar_lengths": sorted(b[0] for b in bars), "sprue_volume_mm3": round(st["volume_mm3"] - before_vol, 1), **st}


args = globals().get("FILES") or [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if not a.startswith("--")]
result, x = [], 0.0
for p in args:
    for r in process(p):
        result.append(r)
        ob = bpy.data.objects[r["file"][:-4]]
        ob.location.x = x                      # 只是在場景裡排開來看, 不影響匯出
        x += ob.dimensions.x + 30.0
print("JSON" + json.dumps(result, ensure_ascii=False))

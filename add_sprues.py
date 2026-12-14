# 把一盤 STL 裡的所有零件用「好剪的細連接桿」連成單一實體, 讓按件計費的代印只算 1 件.
# 不改原檔, 另存 <原名>_sprued.stl.
# 在 Blender 內: g={"FILES": [stl,...]}; exec(open(this, encoding="utf-8").read(), g)  (結果放在獨立場景 KBS_Sprued)
# 命令列 (不需開 Blender 介面):
#   blender -b --factory-startup --python add_sprues.py -- <stl> [<stl> ...]
# 連接桿: 貼平台 (z=0), 中段粗 (好拿不易斷), 兩端接零件處縮成細頸, 斜口鉗一剪就掉, 只在零件底邊留一個小點.
import bpy, bmesh, os, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BODY_W, BODY_H = 1.6, 1.0     # 中段 寬/高 (mm)
NECK_W, NECK_H = 0.8, 0.6     # 細頸 寬/高 (mm): 約 2 條擠出線 x 3 層
NECK_L, TAPER_L = 0.8, 0.8    # 細頸長、漸縮長 (mm)
EMBED = 0.4                   # 伸進零件內的長度, 讓連接桿與零件熔成一體
SAMPLE = 0.5                  # 底邊取樣間距 (mm)
CLEAR_Z = 1.6                 # 連接桿經過處, 其他零件在這高度以下有東西就算擋到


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
            if (k == ia and (p - a).length < 0.3) or (k == ib and (p - b).length < 0.3):
                continue
            for off in (Vector((0, 0)), (b - a).orthogonal().normalized() * BODY_W / 2, -(b - a).orthogonal().normalized() * BODY_W / 2):
                q = p + off
                hit = t.ray_cast(Vector((q.x, q.y, -1.0)), Vector((0, 0, 1)), CLEAR_Z + 1.0)
                if hit[0] is not None:
                    return True
    return False


def bar_mesh(a, b):
    """a, b: 2D 接觸點 (各在一個零件底邊上). 回傳封閉的連接桿網格"""
    u = (b - a).normalized()
    s, e = a - u * EMBED, b + u * EMBED
    L = (e - s).length
    gap = (b - a).length
    nl, tl = NECK_L, TAPER_L
    if gap < 2 * (nl + tl) + 0.4:               # 間距太短就把細頸、漸縮等比縮短
        k = max(0.1, (gap - 0.4) / (2 * (nl + tl)))
        nl, tl = nl * k, tl * k
    prof = [(0, NECK_W, NECK_H), (EMBED + nl, NECK_W, NECK_H), (EMBED + nl + tl, BODY_W, BODY_H),
            (L - EMBED - nl - tl, BODY_W, BODY_H), (L - EMBED - nl, NECK_W, NECK_H), (L, NECK_W, NECK_H)]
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


def process(path):
    use_scene()
    base = os.path.splitext(path)[0].replace("_repaired", "")
    bpy.ops.wm.stl_import(filepath=path)
    parts = split_parts(bpy.context.selected_objects[0])
    rule = next((v for k, v in COLOR_SPLIT.items() if k in os.path.basename(path)), None)
    if rule is None:
        return [sprue_group(parts, base + "_sprued")]
    h, tall, rest = rule
    hi = [p for p in parts if p.dimensions.z > h]
    lo = [p for p in parts if p.dimensions.z <= h]
    return [sprue_group(hi, base + "_" + tall + "_sprued"), sprue_group(lo, base + "_" + rest + "_sprued")]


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
        ob = bpy.data.objects.new("sprue", bar_mesh(a, b))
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
        md = body.modifiers.new("u", 'BOOLEAN'); md.operation = 'UNION'; md.solver = 'EXACT'; md.object = sp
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


args = globals().get("FILES") or (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
result, x = [], 0.0
for p in args:
    for r in process(p):
        result.append(r)
        ob = bpy.data.objects[r["file"][:-4]]
        ob.location.x = x                      # 只是在場景裡排開來看, 不影響匯出
        x += ob.dimensions.x + 30.0
print("JSON" + json.dumps(result, ensure_ascii=False))

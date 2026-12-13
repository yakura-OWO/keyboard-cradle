# Mesh integrity check / non-destructive repair for exported STLs.
# Run inside Blender:  g = {"MODE": "check"|"repair", ...}; exec(open(this).read(), g)
import bpy, bmesh, os, json, math
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"D:\project\test\keyboard_skeleton"
EPS_MERGE = 1e-4     # mm: float32 noise only (ulp at x~400 is ~3e-5); smallest design feature is 0.01
EPS_AREA = 1e-8      # mm^2: degenerate triangle


def import_stl(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    return new[0]


def analyse(bm):
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    r = {}
    r["verts"], r["faces"] = len(bm.verts), len(bm.faces)
    r["degenerate_faces"] = sum(1 for f in bm.faces if f.calc_area() < EPS_AREA)
    r["loose_verts"] = sum(1 for v in bm.verts if not v.link_faces)
    r["loose_edges"] = sum(1 for e in bm.edges if not e.link_faces)
    r["boundary_edges"] = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    r["nonmanifold_edges"] = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    r["nonmanifold_verts"] = sum(1 for v in bm.verts if v.link_faces and not v.is_manifold)
    # duplicate vertices (by rounded position)
    pos = defaultdict(int)
    for v in bm.verts:
        pos[tuple(round(c / EPS_MERGE) for c in v.co)] += 1
    r["duplicate_verts"] = sum(n - 1 for n in pos.values() if n > 1)
    # duplicate / overlapping faces (same vertex set)
    fk = defaultdict(int)
    for f in bm.faces:
        fk[frozenset(v.index for v in f.verts)] += 1
    r["duplicate_faces"] = sum(n - 1 for n in fk.values() if n > 1)
    # winding consistency: a manifold edge must be used in opposite directions
    bad = 0
    for e in bm.edges:
        if len(e.link_faces) == 2:
            a, b = e.link_loops
            if a.vert == b.vert:
                bad += 1
    r["flipped_edges"] = bad
    # islands
    seen, islands = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, isl = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        islands.append(isl)
    ivol = []
    for isl in islands:
        v = 0.0
        for f in isl:
            c = [x.co for x in f.verts]
            for i in range(1, len(c) - 1):
                v += c[0].dot(c[i].cross(c[i + 1])) / 6.0
        ivol.append(v)
    r["islands"] = len(islands)
    r["inverted_islands"] = sum(1 for v in ivol if v < 0)
    r["volume_mm3"] = round(sum(ivol), 4)
    r["watertight"] = (r["boundary_edges"] == 0 and r["nonmanifold_edges"] == 0
                       and r["flipped_edges"] == 0)
    xs = [v.co for v in bm.verts]
    if xs:
        mn = [min(p[i] for p in xs) for i in range(3)]
        mx = [max(p[i] for p in xs) for i in range(3)]
        r["bbox_min"] = [round(x, 4) for x in mn]
        r["size_mm"] = [round(mx[i] - mn[i], 4) for i in range(3)]
    return r


def repair(bm):
    """Only operations that cannot move real geometry."""
    log = {}
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=EPS_MERGE)
    log["merged_verts"] = n0 - len(bm.verts)
    deg = [f for f in bm.faces if f.calc_area() < EPS_AREA]
    if deg:
        bmesh.ops.dissolve_degenerate(bm, dist=EPS_MERGE, edges=bm.edges[:])
    log["degenerate_removed"] = len(deg)
    # duplicate faces
    fk, dup = {}, []
    for f in bm.faces:
        k = frozenset(v.index for v in f.verts)
        if k in fk:
            dup.append(f)
        else:
            fk[k] = f
    if dup:
        bmesh.ops.delete(bm, geom=dup, context="FACES_ONLY")
    log["duplicate_faces_removed"] = len(dup)
    le = [e for e in bm.edges if not e.link_faces]
    if le:
        bmesh.ops.delete(bm, geom=le, context="EDGES")
    lv = [v for v in bm.verts if not v.link_faces]
    if lv:
        bmesh.ops.delete(bm, geom=lv, context="VERTS")
    log["loose_removed"] = len(le) + len(lv)
    # STL is triangles only: triangulate here (beauty avoids slivers) and repeat
    # until no zero-area triangle is left, so the exported file stays clean.
    for it in range(8):
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
        deg = [f for f in bm.faces if f.calc_area() < EPS_AREA]
        if not deg:
            break
        bmesh.ops.dissolve_degenerate(bm, dist=EPS_MERGE, edges=bm.edges[:])
        # collinear slivers (no short edge): flip the long edge into the
        # neighbouring triangle; no vertex moves, the surface stays the same
        flip = []
        for f in bm.faces:
            if f.is_valid and len(f.verts) == 3 and f.calc_area() < EPS_AREA:
                e = max(f.edges, key=lambda e: e.calc_length())
                if len(e.link_faces) == 2 and e not in flip:
                    flip.append(e)
        if flip:
            bmesh.ops.rotate_edges(bm, edges=flip, use_ccw=False)
        log["degenerate_removed"] += len(deg)
    log["triangulate_passes"] = it + 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return log


def run(files, mode, out_dir=None, suffix="_repaired"):
    res = {}
    for rel in files:
        path = os.path.join(ROOT, rel)
        ob = import_stl(path)
        bm = bmesh.new(); bm.from_mesh(ob.data)
        entry = {"before": analyse(bm)}
        if mode == "repair":
            entry["ops"] = repair(bm)
            entry["after"] = analyse(bm)
            bm.to_mesh(ob.data)
            stem, ext = os.path.splitext(os.path.basename(rel))
            dst_dir = os.path.join(ROOT, out_dir or os.path.dirname(rel))
            os.makedirs(dst_dir, exist_ok=True)
            dst = os.path.join(dst_dir, stem + suffix + ext)
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True); bpy.context.view_layer.objects.active = ob
            bpy.ops.wm.stl_export(filepath=dst, export_selected_objects=True,
                                  apply_modifiers=False, ascii_format=False)
            ob2 = import_stl(dst)
            bm2 = bmesh.new(); bm2.from_mesh(ob2.data)
            entry["reimported"] = analyse(bm2)
            entry["output"] = os.path.relpath(dst, ROOT)
            bm2.free(); bpy.data.objects.remove(ob2)
        bm.free(); bpy.data.objects.remove(ob)
        res[rel] = entry
    for m in [m for m in bpy.data.meshes if m.users == 0]:
        bpy.data.meshes.remove(m)
    return res

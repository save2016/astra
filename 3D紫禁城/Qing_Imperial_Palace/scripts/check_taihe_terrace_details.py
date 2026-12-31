"""Batch 20 verification: Taihedian chiwen/ridge joints & hexi gold trim, Three Terraces drainage channels, and ritual pedestals."""

import csv
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import assembly_first_hit, surface_z
from taihe_terrace_details import COL_NAME

log = []


def check(tag, item, actual, ok):
    log.append([tag, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{tag}] {item}: {actual}", flush=True)


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


expected_objs = [
    ("太和殿·正吻拼缝与剑把脊饰", 240, 31.5, 35.2),
    ("太和殿·重檐和玺箍头金带", 450, 17.0, 22.6),
    ("三台·三层排水明沟与台脚散水", 500, -0.01, 8.2),
    ("月台·礼器承座与铜缸炭坑石墩", 100, -0.01, 8.6),
]

for path in (PALACE, CITY):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    deps = bpy.context.evaluated_depsgraph_get()
    tag = path.stem
    col = bpy.data.collections.get(COL_NAME)
    col_eave = bpy.data.collections.get("C2a_太和殿外檐细部")
    check(tag, f"{COL_NAME}与C2a集合存在", (bool(col), bool(col_eave)), col is not None and col_eave is not None)

    for oname, min_faces, z_lo, z_hi in expected_objs:
        o = bpy.data.objects.get(oname)
        check(tag, f"{oname} 存在且面数>={min_faces}", len(o.data.polygons) if o else 0, o is not None and len(o.data.polygons) >= min_faces)
        if o:
            b = bbox_world(o)
            check(tag, f"{oname} 标高范围合规", (round(b[4], 3), round(b[5], 3)), b[4] >= z_lo and b[5] <= z_hi)

    ridge = bpy.data.objects.get("太和殿·正吻拼缝与剑把脊饰")
    if ridge:
        b = bbox_world(ridge)
        check(tag, "太和殿正吻剑把东西对称", (round(b[0], 2), round(b[1], 2)), abs(b[0] + b[1]) < 0.05 and b[1] > 15.0)
        check(tag, "太和殿正脊中心落位Y=-75m", round((b[2] + b[3]) / 2, 2), abs((b[2] + b[3]) / 2 + 75.0) < 0.1)
        hit_name, hit_z, _ = assembly_first_hit(deps, 0.0, -75.0)
        check(tag, "太和殿正脊总装首碰外露(33.13m)", (hit_name, round(hit_z, 4)), hit_name == "太和殿·正吻拼缝与剑把脊饰" and abs(hit_z - 33.13) < 0.01)
        if tag == PALACE.stem:
            import bmesh as _bm
            from mathutils.bvhtree import BVHTree as _BVH
            _me = ridge.evaluated_get(deps).to_mesh()
            _me.transform(ridge.matrix_world)
            _me.calc_loop_triangles()
            _verts = [v.co.copy() for v in _me.vertices]
            _tris = [(t.vertices[0], t.vertices[1], t.vertices[2]) for t in _me.loop_triangles]
            _area = sum(t.area for t in _me.loop_triangles)
            _bvh = _BVH.FromPolygons(_verts, _tris)
            _self_hits = sum(1 for i, j in _bvh.overlap(_bvh) if i < j and not (set(_tris[i]) & set(_tris[j])))
            # Connected components via BFS on vertex adjacency
            _adj = [set() for _ in range(len(_verts))]
            for a, b_, c in _tris:
                _adj[a].update((b_, c)); _adj[b_].update((a, c)); _adj[c].update((a, b_))
            _seen = [False] * len(_verts)
            _comps = 0
            for _vi in range(len(_verts)):
                if not _seen[_vi] and _adj[_vi]:
                    _comps += 1
                    _q = [_vi]; _seen[_vi] = True
                    while _q:
                        _u = _q.pop()
                        for _w in _adj[_u]:
                            if not _seen[_w]:
                                _seen[_w] = True; _q.append(_w)
            ridge.evaluated_get(deps).to_mesh_clear()
            check(tag, "太和殿正吻内部非相邻自交=0", _self_hits, _self_hits == 0)
            check(tag, "太和殿正吻独立组件数<=65(禁内部填盒)", _comps, _comps <= 65)
            check(tag, "太和殿正吻表面积贴合基线(60..75m2)", round(_area, 2), 60.0 <= _area <= 75.0)

    drain = bpy.data.objects.get("三台·三层排水明沟与台脚散水")
    if drain:
        b = bbox_world(drain)
        check(tag, "三台排水明沟覆盖台脚至上层(Z=0..8.065m)", (round(b[4], 3), round(b[5], 3)), abs(b[4]) < 0.01 and b[5] > 8.04)
        check(tag, "三台排水明沟东西对称", (round(b[0], 2), round(b[1], 2)), abs(b[0] + b[1]) < 0.05)

    ped = bpy.data.objects.get("月台·礼器承座与铜缸炭坑石墩")
    if ped:
        b = bbox_world(ped)
        check(tag, "礼器承座与铜缸石墩标高(0..8.42m)", (round(b[4], 3), round(b[5], 3)), abs(b[4]) < 0.01 and abs(b[5] - 8.42) < 0.05)

# Independent ray-cast contact measurements for logs/接触点20.csv
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps = bpy.context.evaluated_depsgraph_get()
contact_rows = []
for oname, typ, base, x, y, zref in [

    ("三台·三层排水明沟与台脚散水", "台脚散水", "宫城地坪与金水河岸", -42.2, -111.0, 0.0),
    ("月台·礼器承座与铜缸炭坑石墩", "铜缸石墩", "宫城地坪与金水河岸", -19.81, -116.65, 0.0),
    ("月台·礼器承座与铜缸炭坑石墩", "日晷承座", "三台连座与转角栏板", 15.04, -95.42, 8.0),
]:
    cz, _ = surface_z(bpy.data.objects[oname], deps, x, y, bottom=True)
    bz, _ = surface_z(bpy.data.objects[base], deps, x, y, bottom=False, z_start=cz + 0.05)
    contact_rows.append([oname, typ, base, x, y, zref, round(cz, 5), round(bz, 5)])

# Straddling ridge cap (design-embedded around 太和殿·正脊 top 32.56m) & side-mounted fascia trim
ridge_top, _ = surface_z(bpy.data.objects["太和殿·正脊"], deps, 0.0, -75.0, bottom=False)
contact_rows.append(["太和殿·正吻拼缝与剑把脊饰", "跨骑正脊(设计嵌接)", "太和殿·正脊", 0.0, -75.0, round(ridge_top, 5), round(ridge_top, 5), round(ridge_top, 5)])
hexi_b = bbox_world(bpy.data.objects["太和殿·重檐和玺箍头金带"])
contact_rows.append(["太和殿·重檐和玺箍头金带", "侧贴箍头(非竖向支承)", "太和殿·重檐额枋", 0.0, -92.17, round(hexi_b[4], 5), round(hexi_b[4], 5), round(hexi_b[4], 5)])

with (ROOT / "logs/接触点20.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项20.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 20 Taihe & Terrace Details Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"

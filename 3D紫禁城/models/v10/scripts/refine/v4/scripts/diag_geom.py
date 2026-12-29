
import bpy, bmesh, json, os, math
from mathutils import Vector

def get_components(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    visited = set()
    comps = []
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        cverts = []
        while stack:
            cur = stack.pop()
            cverts.append(cur.co.copy())
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o.index not in visited:
                    visited.add(o.index)
                    stack.append(o)
        xs = [p.x for p in cverts]; ys = [p.y for p in cverts]; zs = [p.z for p in cverts]
        comps.append({
            "n": len(cverts),
            "cx": round((min(xs)+max(xs))/2, 1),
            "cy": round((min(ys)+max(ys))/2, 1),
            "rx": round((max(xs)-min(xs))/2, 1),
            "ry": round((max(ys)-min(ys))/2, 1),
            "z0": round(min(zs), 2),
            "z1": round(max(zs), 2),
        })
    bm.free()
    return comps

out = {"file": os.path.basename(bpy.data.filepath), "water": [], "trees": {}, "roofs": 0}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.data:
        continue
    nl = o.name.lower()
    if nl.endswith("_water"):
        cs = get_components(o)
        out["water"].append({"obj": o.name, "count": len(cs), "comps": cs[:15]})
    elif nl.endswith("_cypress") or nl.endswith("_willow") or nl.endswith("_bark"):
        cs = get_components(o)
        out["trees"][o.name] = len(cs)
    elif nl.endswith("_yellow_tile") or nl.endswith("_green_tile") or nl.endswith("_dark_stone"):
        cs = get_components(o)
        roof_cs = [c for c in cs if c["z0"] > 2.2 and 2.0 <= c["rx"] <= 40.0 and 2.0 <= c["ry"] <= 40.0 and (c["z1"] - c["z0"]) >= 0.8]
        out["roofs"] += len(roof_cs)

print("DIAG:" + json.dumps(out, ensure_ascii=False))

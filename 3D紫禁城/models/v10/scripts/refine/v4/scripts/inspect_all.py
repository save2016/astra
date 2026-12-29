
import bpy, sys, json, os
from collections import Counter

blend_path = bpy.data.filepath
scene = bpy.context.scene
res = {
    "file": os.path.basename(blend_path),
    "path": blend_path,
    "engine": scene.render.engine,
    "res": [scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage],
    "samples": getattr(scene.cycles, "samples", None) if scene.render.engine == "CYCLES" else getattr(scene.eevee, "taa_render_samples", None),
    "total_objects": len(bpy.data.objects),
    "total_meshes": len(bpy.data.meshes),
    "collections": {c.name: len(c.objects) for c in bpy.data.collections},
    "cameras": [],
    "trees": [],
    "water": [],
    "buildings_sample": [],
    "mesh_usage_top": [],
    "materials": [],
}

for o in bpy.data.objects:
    if o.type == "CAMERA":
        res["cameras"].append({
            "name": o.name,
            "clip_start": round(o.data.clip_start, 3),
            "clip_end": round(o.data.clip_end, 1),
            "loc": [round(v, 1) for v in o.location],
        })

mesh_counts = Counter()
for o in bpy.data.objects:
    if o.type == "MESH" and o.data:
        mesh_counts[o.data.name] += 1

for mname, cnt in mesh_counts.most_common(20):
    m = bpy.data.meshes[mname]
    res["mesh_usage_top"].append({"mesh": mname, "users": cnt, "verts": len(m.vertices), "polys": len(m.polygons)})

tree_kw = ("tree", "pine", "willow", "cypress", "forest", "wood", "bush", "shrub", "grove", "foliage", "canopy", "树", "松", "柳", "林")
water_kw = ("water", "lake", "pond", "river", "moat", "canal", "stream", "pool", "sea", "fuhai", "kunming", "beihai", "nanhai", "zhonghai", "水", "湖", "河", "池", "海")
bldg_kw = ("hall", "pavilion", "tower", "gate", "palace", "temple", "pagoda", "house", "villa", "chamber", "study", "bridge", "corridor", "wall", "courtyard", "building", "bldg", "roof", "殿", "亭", "楼", "阁", "门", "宫", "寺", "塔", "斋", "堂", "轩", "馆", "房")

tree_objs = []
water_objs = []
bldg_objs = []

for o in bpy.data.objects:
    if o.type != "MESH" or not o.data:
        continue
    nl = o.name.lower()
    ml = o.data.name.lower()
    cols = [c.name.lower() for c in o.users_collection]
    col_str = " ".join(cols)
    
    if any(k in nl or k in ml or k in col_str for k in tree_kw):
        tree_objs.append(o)
    if any(k in nl or k in ml or k in col_str for k in water_kw):
        water_objs.append(o)
    if any(k in nl or k in ml for k in bldg_kw) and "hutong" not in nl and "hutong" not in ml:
        bldg_objs.append(o)

# Summarize trees by mesh or prefix
tree_meshes = Counter()
tree_dims = []
for o in tree_objs:
    tree_meshes[o.data.name] += 1
    tree_dims.append([round(d, 2) for d in o.dimensions])

res["tree_count"] = len(tree_objs)
res["tree_meshes"] = [
    {"mesh": m, "count": c, "verts": len(bpy.data.meshes[m].vertices), "polys": len(bpy.data.meshes[m].polygons),
     "mats": [mat.name for mat in bpy.data.meshes[m].materials if mat]}
    for m, c in tree_meshes.most_common(15)
]
if tree_dims:
    zs = [d[2] for d in tree_dims]
    res["tree_height_range"] = [min(zs), max(zs), round(sum(zs)/len(zs), 2)]

for o in water_objs[:30]:
    m = o.data
    res["water"].append({
        "name": o.name,
        "mesh": m.name,
        "verts": len(m.vertices),
        "polys": len(m.polygons),
        "loc": [round(v, 1) for v in o.location],
        "dims": [round(d, 1) for d in o.dimensions],
        "mats": [mat.name for mat in m.materials if mat],
    })
res["water_count"] = len(water_objs)

# Summarize standalone buildings
bldg_simple = []
for o in bldg_objs:
    m = o.data
    bldg_simple.append({
        "name": o.name,
        "mesh": m.name,
        "verts": len(m.vertices),
        "polys": len(m.polygons),
        "dims": [round(d, 1) for d in o.dimensions],
        "loc": [round(v, 1) for v in o.location],
        "mats": [mat.name for mat in m.materials if mat],
    })
res["bldg_count"] = len(bldg_objs)
# Sort by lowest poly count to find plain boxes
bldg_simple.sort(key=lambda x: x["polys"])
res["bldg_lowest_poly"] = bldg_simple[:20]
res["bldg_highest_poly"] = bldg_simple[-5:] if bldg_simple else []

for mat in bpy.data.materials:
    res["materials"].append(mat.name)

print("JSON_RESULT:" + json.dumps(res, ensure_ascii=False))

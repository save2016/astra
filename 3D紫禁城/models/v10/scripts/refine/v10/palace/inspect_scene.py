import bpy, json
from mathutils import Vector

def bbox_world(obj):
    if obj.type != 'MESH' or not obj.bound_box:
        return None
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return {"min": [round(min(xs),2), round(min(ys),2), round(min(zs),2)],
            "max": [round(max(xs),2), round(max(ys),2), round(max(zs),2)]}

print("=== SCENE SETTINGS ===")
s = bpy.context.scene
print("engine:", s.render.engine, "res:", s.render.resolution_x, s.render.resolution_y, "pct:", s.render.resolution_percentage)

print("=== COLLECTIONS ===")
for c in bpy.data.collections:
    print(f"  {c.name}: {len(c.objects)} objs")

print("=== CAMERAS ===")
for o in sorted([o for o in bpy.data.objects if o.type == 'CAMERA'], key=lambda x: x.name):
    c = o.data
    print(f"  {o.name}: loc={[round(v,2) for v in o.location]} rot={[round(v,3) for v in o.rotation_euler]} lens={c.lens:.1f} clip=({c.clip_start}, {c.clip_end})")

print("=== MATERIALS (top 40) ===")
for m in sorted(bpy.data.materials, key=lambda x: x.name)[:50]:
    print(f"  {m.name}")

print("=== TOTAL POLYS ===")
total_polys = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.data)
print("total_polys:", total_polys, "total_objs:", len(bpy.data.objects))

print("=== MATCHING OBJECTS: Corner / Tower / Jiao / Taihe / Interior / Qianqing / Yangxin ===")
kws = ["corner", "tower", "jiao", "taihe", "interior", "qianqing", "yangxin", "throne", "caisson", "plaque", "terrace", "ramp", "balust", "wall"]
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    nl = o.name.lower()
    if any(k in nl for k in kws):
        polys = len(o.data.polygons) if o.type == 'MESH' and o.data else 0
        bb = bbox_world(o)
        mats = [m.name for m in o.data.materials if m] if o.type == 'MESH' and o.data else []
        print(f"  {o.name} [{o.type}] polys={polys} loc={[round(v,2) for v in o.location]} bb={bb} mats={mats[:4]}")

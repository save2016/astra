
import bpy, sys
from collections import Counter
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    names = [s.material.name if s.material else "" for s in o.material_slots]
    if not any("water" in n.lower() for n in names):
        continue
    me = o.data
    zs = Counter()
    ups = 0
    downs = 0
    areas = []
    for p in me.polygons:
        z = round(sum((o.matrix_world @ me.vertices[i].co).z for i in p.vertices)/len(p.vertices), 3)
        nz = (o.matrix_world.to_3x3() @ p.normal).z
        if nz > 0.5:
            ups += 1
            zs[z] += 1
            areas.append(round(p.area, 2))
        elif nz < -0.5:
            downs += 1
    print("MESH", o.name, "users", me.users, "polys", len(me.polygons), "up", ups, "down", downs, "up_z", dict(zs), "smooth", sum(1 for p in me.polygons if p.use_smooth))
    # duplicate coplanar upward faces?
    print("  area sample", sorted(areas)[:8], "...", sorted(areas)[-4:])
# lights
for o in bpy.data.objects:
    if o.type == "LIGHT":
        print("LIGHT", o.name, o.data.type, "energy", o.data.energy, "shadow", o.data.use_shadow, "loc", tuple(round(v,1) for v in o.location), "angle", getattr(o.data, "angle", None))

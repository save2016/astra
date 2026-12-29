
import bpy, sys
from mathutils import Vector
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
# list mesh objects and their z ranges and materials
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mats = [s.material.name if s.material else "" for s in o.material_slots]
    print(f"OBJ {o.name:40s} z {min(p.z for p in bb):7.2f}..{max(p.z for p in bb):7.2f} x {min(p.x for p in bb):8.1f}..{max(p.x for p in bb):8.1f} y {min(p.y for p in bb):8.1f}..{max(p.y for p in bb):8.1f} mats {mats} polys {len(o.data.polygons)}")

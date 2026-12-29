
import bpy, sys
from mathutils import Vector
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
o = [o for o in bpy.data.objects if o.type=='MESH' and any(s.material and 'water' in s.material.name.lower() for s in o.material_slots)]
for ob in o:
    print("====", ob.name)
    me = ob.data
    for i,p in enumerate(me.polygons):
        nz = (ob.matrix_world.to_3x3() @ p.normal).normalized().z
        if abs(nz) < 0.5:
            continue
        pts = [ob.matrix_world @ me.vertices[vi].co for vi in p.vertices]
        xs=[v.x for v in pts]; ys=[v.y for v in pts]; zs=[v.z for v in pts]
        print(f"  f{i:03d} nz {nz:5.2f} nverts {len(p.vertices):3d} area {p.area:10.1f} x {min(xs):8.1f}..{max(xs):8.1f} y {min(ys):8.1f}..{max(ys):8.1f} z {min(zs):6.3f}..{max(zs):6.3f} mat {p.material_index}")

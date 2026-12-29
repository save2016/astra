import bpy
from mathutils import Vector
from collections import Counter
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == "FONT":
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print("FONT", o.name, "x", round(min(c.x for c in cs),1), round(max(c.x for c in cs),1), "y", round(min(c.y for c in cs),1), round(max(c.y for c in cs),1), "z", round(min(c.z for c in cs),2), round(max(c.z for c in cs),2), "rot", tuple(round(a,2) for a in o.rotation_euler), "hide", o.hide_render)
c = Counter()
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    bb = [o.matrix_world @ Vector(cn) for cn in o.bound_box]
    cx = sum(p.x for p in bb)/8; cy = sum(p.y for p in bb)/8
    if -130 < cx < 0 and 0 < cy < 70:
        c[o.name.rsplit('_',1)[0] if o.name.startswith("V") else o.name] += 1
print(sorted(c.items()))
for o in bpy.data.objects:
    if o.type=='MESH' and not o.name.startswith("V") :
        bb = [o.matrix_world @ Vector(cn) for cn in o.bound_box]
        xs=[p.x for p in bb]; ys=[p.y for p in bb]
        if min(xs) < 0 and max(xs) > -130 and min(ys) < 70 and max(ys) > 0:
            mats = [m.name for m in o.data.materials if m]
            print("OBJ", o.name, "x", round(min(xs),1), round(max(xs),1), "y", round(min(ys),1), round(max(ys),1), "z", round(min(p.z for p in bb),2), round(max(p.z for p in bb),2), mats, len(o.data.polygons))
for m in bpy.data.materials:
    if 'water' in m.name.lower() or 'Water' in m.name:
        r = None
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    r = n.inputs['Roughness'].default_value
        print("MAT", m.name, "rough", r)


import bpy, sys, os, shutil
args=sys.argv[sys.argv.index("--")+1:]
src, dst = args[0], args[1]
if os.path.abspath(src)==os.path.abspath(dst):
    raise SystemExit("refuse overwrite")
bpy.ops.wm.open_mainfile(filepath=src)

def raise_water(dz=0.22):
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        names=[s.material.name if s.material else "" for s in o.material_slots]
        if not any("water" in n.lower() for n in names): continue
        me=o.data
        if me.users>1:
            me=me.copy(); o.data=me
        # group upward faces by height
        heights=set()
        for p in me.polygons:
            nz=(o.matrix_world.to_3x3() @ p.normal).z
            if nz>0.7 and p.area>5:
                zs=[(o.matrix_world @ me.vertices[i].co).z for i in p.vertices]
                heights.add(round(sum(zs)/len(zs), 3))
        if not heights:
            continue
        # raise vertices belonging to each upper surface, but not bottoms
        # bottoms are about 0.16 below tops typically
        tops=sorted(heights)
        print("WATER", o.name, "tops", tops)
        inv = o.matrix_world.inverted()
        moved=set()
        for top in tops:
            if top < 0.0:
                print("  skip low", top)
                continue
            for v in me.vertices:
                z=(o.matrix_world @ v.co).z
                if abs(z - top) < 0.045 and v.index not in moved:
                    v.co.z += dz
                    moved.add(v.index)
        me.update()
        print("  moved", len(moved))

raise_water(0.22)

for m in bpy.data.materials:
    if "water" not in m.name.lower() or not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            n.inputs["Roughness"].default_value = 0.62
            if "Coat Weight" in n.inputs:
                n.inputs["Coat Weight"].default_value = 0.0
            if "Specular IOR Level" in n.inputs:
                n.inputs["Specular IOR Level"].default_value = 0.08
            n.inputs["Metallic"].default_value = 0.0
        if n.type=="VALTORGB":
            for el in n.color_ramp.elements:
                c=el.color
                el.color=(c[0]*0.7, min(1,c[1]*0.85), min(1,c[2]*0.95), 1)
    print("MATTE", m.name)

os.makedirs(os.path.dirname(dst), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=dst)
print("SAVED", dst, os.path.getsize(dst))

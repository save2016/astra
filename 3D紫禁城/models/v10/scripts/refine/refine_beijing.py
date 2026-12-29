
import bpy, bmesh, random, math, os
SRC = "/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend"
OUT = "/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)

# duplicated suns wash the city out
removed = []
for name in ["CourtyardBounce.001", "MorningSun.001", "SkyFill.001"]:
    o = bpy.data.objects.get(name)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
        removed.append(name)
print("REMOVED_LIGHTS", removed)

def set_base(mat, color):
    if not mat or not mat.use_nodes:
        return
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked:
            n.inputs["Base Color"].default_value = (*color, 1.0)

def copy_mat(src_name, new_name, color):
    src = bpy.data.materials[src_name]
    m = src.copy()
    m.name = new_name
    set_base(m, color)
    return m

roof_mats = [
    copy_mat("HutongGreyRoof", "HutongRoof_Dark", (0.13, 0.135, 0.14)),
    copy_mat("HutongGreyRoof", "HutongRoof_Blue", (0.16, 0.18, 0.20)),
    copy_mat("HutongGreyRoof", "HutongRoof_Brown", (0.20, 0.16, 0.13)),
    copy_mat("HutongGreyRoof", "HutongRoof_Mid", (0.18, 0.18, 0.17)),
    copy_mat("HutongGreyRoof", "HutongRoof_Char", (0.11, 0.11, 0.115)),
]
wall_mat = copy_mat("HutongGreyWall", "HutongWall_Warm", (0.46, 0.42, 0.36))
set_base(bpy.data.materials.get("OuterGround"), (0.30, 0.28, 0.24))
set_base(bpy.data.materials.get("StreetEarth"), (0.40, 0.36, 0.29))

proto = bpy.data.meshes["HutongCourtyard"]

def components(bm):
    seen=set(); comps=[]
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f.index in seen: continue
        stack=[f]; seen.add(f.index); comp=[]
        while stack:
            cur=stack.pop(); comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in seen:
                        seen.add(lf.index); stack.append(lf)
        comps.append(comp)
    return comps

def comp_bounds(comp):
    vs=set(v for f in comp for v in f.verts)
    xs=[v.co.x for v in vs]; ys=[v.co.y for v in vs]
    return min(xs), max(xs), min(ys), max(ys), vs

def make_variant(name, kind, roof):
    me = proto.copy()
    me.name = name
    bm = bmesh.new(); bm.from_mesh(me)
    comps = components(bm)
    # identify parts
    parts = []
    for comp in comps:
        x0,x1,y0,y1,vs = comp_bounds(comp)
        cx=(x0+x1)/2; cy=(y0+y1)/2
        parts.append((comp, vs, cx, cy, x0, x1, y0, y1))
    def delete_comp(p):
        bmesh.ops.delete(bm, geom=list(p[1]), context='VERTS')
    if kind == "no_east":
        for p in parts:
            if p[2] > 6 and -7 < p[3] < 4:
                delete_comp(p)
    elif kind == "no_west":
        for p in parts:
            if p[2] < -6 and -7 < p[3] < 4:
                delete_comp(p)
    elif kind == "wide_north":
        for p in parts:
            if p[3] > 5:
                for v in p[1]:
                    v.co.x *= 1.12
                    v.co.y = 5.0 + (v.co.y - 5.0) * 1.15
    elif kind == "narrow":
        for p in parts:
            for v in p[1]:
                v.co.x *= 0.86
    elif kind == "deep":
        for p in parts:
            for v in p[1]:
                v.co.y *= 0.90
            if p[3] > 5:
                for v in p[1]:
                    v.co.z += 0.6
    bm.to_mesh(me); bm.free()
    me.materials.clear()
    me.materials.append(wall_mat if kind in ("wide_north", "narrow") else bpy.data.materials["HutongGreyWall"])
    me.materials.append(roof)
    return me

variants = [
    make_variant("Hutong_A", "base", roof_mats[0]),
    make_variant("Hutong_B", "no_east", roof_mats[1]),
    make_variant("Hutong_C", "no_west", roof_mats[2]),
    make_variant("Hutong_D", "wide_north", roof_mats[3]),
    make_variant("Hutong_E", "narrow", roof_mats[4]),
    make_variant("Hutong_F", "deep", roof_mats[0]),
]
weights = [0.34, 0.14, 0.14, 0.16, 0.12, 0.10]
rng = random.Random(20261227)
users = [o for o in bpy.data.objects if o.type=="MESH" and o.data == proto]
print("HUTONGS", len(users))
counts = [0]*len(variants)
for o in users:
    r = rng.random(); acc=0; idx=0
    for i,w in enumerate(weights):
        acc += w
        if r <= acc:
            idx=i; break
    o.data = variants[idx]
    counts[idx]+=1
    # slight rotation and scale; occasional half turn
    if rng.random() < 0.18:
        yaw = math.pi + rng.uniform(-0.04, 0.04)
    else:
        yaw = rng.uniform(-0.055, 0.055)
    o.rotation_euler[2] = yaw
    s = rng.uniform(0.90, 1.06)
    o.scale = (s * rng.uniform(0.96, 1.04), s * rng.uniform(0.94, 1.05), rng.uniform(0.92, 1.10))
print("VARIANT_COUNTS", counts)

# raise water tops that sit just above a bed
def raise_water(dz=0.22):
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        names=[s.material.name if s.material else "" for s in o.material_slots]
        if not any("water" in n.lower() for n in names): continue
        me=o.data
        if me.users>1:
            me=me.copy(); o.data=me
        tops=[]
        for p in me.polygons:
            nz=(o.matrix_world.to_3x3() @ p.normal).z
            if nz>0.7 and p.area>20:
                zs=[(o.matrix_world @ me.vertices[i].co).z for i in p.vertices]
                tops.append(sum(zs)/len(zs))
        if not tops: continue
        top=max(tops)
        if top < 0.15:
            print("SKIP_LOW_WATER", o.name, round(top,3))
            continue
        n=0
        for v in me.vertices:
            z=(o.matrix_world @ v.co).z
            if z > top - 0.05:
                v.co.z += dz; n+=1
        me.update()
        print("RAISE", o.name, round(top,3), n)

raise_water(0.22)

# deepen water a little
for m in bpy.data.materials:
    if "water" in m.name.lower() and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "VALTORGB":
                for el in n.color_ramp.elements:
                    c = el.color
                    el.color = (c[0]*0.55, c[1]*0.72, min(1, c[2]*0.85), 1)
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.18
                if "Coat Weight" in n.inputs:
                    n.inputs["Coat Weight"].default_value = 0.35

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, os.path.getsize(OUT))

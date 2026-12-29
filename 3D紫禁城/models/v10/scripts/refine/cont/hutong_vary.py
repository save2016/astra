import bpy, random, math, os, collections
path='/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend'
bpy.ops.wm.open_mainfile(filepath=path)

def set_base(mat, color):
    for n in mat.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked:
            n.inputs['Base Color'].default_value=(*color, 1.0)

def copy_mat(src_name, new_name, color):
    m=bpy.data.materials.get(new_name)
    if m is None:
        m=bpy.data.materials[src_name].copy()
        m.name=new_name
    set_base(m, color)
    return m

roofs=[
    copy_mat('HutongGreyRoof','HutongRoof_Dark',(0.105,0.108,0.112)),
    copy_mat('HutongGreyRoof','HutongRoof_Blue',(0.13,0.16,0.21)),
    copy_mat('HutongGreyRoof','HutongRoof_Brown',(0.25,0.18,0.12)),
    copy_mat('HutongGreyRoof','HutongRoof_Mid',(0.21,0.205,0.19)),
    copy_mat('HutongGreyRoof','HutongRoof_Char',(0.075,0.075,0.08)),
    copy_mat('HutongGreyRoof','HutongRoof_Light',(0.30,0.29,0.27)),
    copy_mat('HutongGreyRoof','HutongRoof_Warm',(0.22,0.17,0.14)),
]
walls=[
    bpy.data.materials['HutongGreyWall'],
    bpy.data.materials['HutongWall_Warm'],
    copy_mat('HutongGreyWall','HutongWall_Cool',(0.38,0.39,0.40)),
]
rng=random.Random(20261228)
hs=[o for o in bpy.data.objects if o.name.startswith('Hutong') and o.type=='MESH']
rc=collections.Counter()
for o in hs:
    # object-level material overrides, mesh stays shared
    slots=o.material_slots
    if len(slots)<2:
        print('slots', o.name, len(slots)); continue
    slots[0].link='OBJECT'
    slots[1].link='OBJECT'
    r=rng.random()
    roof = roofs[0] if r<0.22 else roofs[1] if r<0.36 else roofs[2] if r<0.50 else roofs[3] if r<0.64 else roofs[4] if r<0.76 else roofs[5] if r<0.88 else roofs[6]
    slots[1].material=roof
    rw=rng.random()
    slots[0].material = walls[0] if rw<0.55 else walls[1] if rw<0.82 else walls[2]
    rc[roof.name]+=1
    # slightly stronger yaw, keep within lot
    if rng.random()<0.16:
        yaw=math.pi + rng.uniform(-0.07, 0.07)
    else:
        yaw=rng.uniform(-0.10, 0.10)
    o.rotation_euler[2]=yaw
    s=rng.uniform(0.86, 1.08)
    o.scale=(s*rng.uniform(0.94, 1.06), s*rng.uniform(0.92, 1.06), rng.uniform(0.88, 1.14))
print('ROOFS', dict(rc))
print('distinct meshes', len(set(o.data.name for o in hs)), 'hutongs', len(hs))
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
print('SAVED', os.path.getsize(path))

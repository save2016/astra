import bpy, os
path='/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend'
bpy.ops.wm.open_mainfile(filepath=path)
for o in bpy.data.objects:
    if o.type=='CAMERA':
        print('clip', o.name, o.data.clip_start, '->', 10.0)
        o.data.clip_start=10.0
# relink identical hutong copies
relinked=0
for base in ['Hutong_A','Hutong_F']:
    ref=bpy.data.meshes[base]
    def sig(me):
        return (len(me.vertices), len(me.polygons), tuple(round(c,3) for v in me.vertices for c in v.co), tuple(m.name if m else '' for m in me.materials), tuple(p.material_index for p in me.polygons))
    rs=sig(ref)
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name.startswith('Hutong') and o.data!=ref and o.data.name.split('.')[0]==base:
            if sig(o.data)==rs:
                o.data=ref; relinked+=1
            else:
                print('DIFF', o.name, o.data.name)
print('RELINKED', relinked)
# remove orphan meshes
removed=0
for me in list(bpy.data.meshes):
    if me.users==0 and me.name.startswith('Hutong_'):
        bpy.data.meshes.remove(me); removed+=1
print('REMOVED_ORPHANS', removed)
hs=[o for o in bpy.data.objects if o.name.startswith('Hutong')]
print('hutongs', len(hs), 'distinct meshes', len(set(o.data.name for o in hs)))
print('objects', len(bpy.data.objects), 'meshes', len(bpy.data.meshes))
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
print('SAVED', os.path.getsize(path))

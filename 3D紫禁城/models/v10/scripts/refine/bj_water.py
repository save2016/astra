
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend")
print("compress?", bpy.context.preferences.filepaths.use_file_compression)
waters=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    names=[s.material.name if s.material else "" for s in o.material_slots]
    if any("water" in n.lower() for n in names) or "water" in o.name.lower():
        tops=set()
        for p in o.data.polygons:
            nz=(o.matrix_world.to_3x3() @ p.normal).z
            if nz>0.7 and p.area>20:
                tops.add(round(sum((o.matrix_world @ o.data.vertices[i].co).z for i in p.vertices)/len(p.vertices),3))
        print("W", o.name, names, "tops", sorted(tops), "hide", o.hide_render)
        waters.append(o)
print("--- beds ---")
for ob in bpy.data.objects:
    if ob.type!="MESH": continue
    mats=[s.material.name if s.material else "" for s in ob.material_slots]
    hits=[]
    for p in ob.data.polygons:
        if p.area<500: continue
        nz=(ob.matrix_world.to_3x3() @ p.normal).z
        if abs(nz)<0.75: continue
        z=sum((ob.matrix_world @ ob.data.vertices[i].co).z for i in p.vertices)/len(p.vertices)
        if -0.3<=z<=0.8:
            hits.append((round(z,3), round(p.area)))
    if hits:
        print("G", ob.name, mats, sorted(hits, key=lambda t:-t[1])[:6])

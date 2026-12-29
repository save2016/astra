
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
me=bpy.data.meshes["HutongCourtyard"]
# cluster by connected components
import bmesh
bm=bmesh.new(); bm.from_mesh(me)
seen=set(); comps=[]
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
print("components", len(comps))
for comp in comps:
    vs=set(v for f in comp for v in f.verts)
    xs=[v.co.x for v in vs]; ys=[v.co.y for v in vs]; zs=[v.co.z for v in vs]
    mats=set(f.material_index for f in comp)
    print(f"comp faces {len(comp)} mat {mats} x {min(xs):.1f}..{max(xs):.1f} y {min(ys):.1f}..{max(ys):.1f} z {min(zs):.2f}..{max(zs):.2f}")

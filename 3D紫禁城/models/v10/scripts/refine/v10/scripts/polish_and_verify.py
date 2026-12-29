import re
import bpy, bmesh, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def render_cam(cam_obj, out_path):
    sc = bpy.context.scene
    sc.camera = cam_obj
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 1248
    sc.render.resolution_y = 702
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)

# 1. Beihai: remove center pavilion (-240) southward dead-end strip
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/work/beihai_xiyuan_v10.blend"))
bm_o = bpy.data.objects["Beihai_marble"]
bm = bmesh.new(); bm.from_mesh(bm_o.data); bm.verts.ensure_lookup_table()
mw = bm_o.matrix_world; vis = set(); to_del = set()
for v in bm.verts:
    if v.index in vis: continue
    st=[v]; vis.add(v.index); vs=[]
    while st:
        cur=st.pop(); vs.append(cur)
        for e in cur.link_edges:
            ov=e.other_vert(cur)
            if ov.index not in vis: vis.add(ov.index); st.append(ov)
    pts=[mw@x.co for x in vs]
    cx=sum(p.x for p in pts)/len(pts); cy=sum(p.y for p in pts)/len(pts); cz=sum(p.z for p in pts)/len(pts)
    if -246<=cx<=-234 and 515<=cy<=555 and 0.0<=cz<=2.0:
        for x in vs: to_del.add(x)
if to_del:
    bmesh.ops.delete(bm, geom=list(to_del), context='VERTS')
    bm.to_mesh(bm_o.data); bm_o.data.update()
bm.free()
print("Beihai center strip removed verts:", len(to_del))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("refine/v10/work/beihai_xiyuan_v10.blend"))
render_cam(bpy.data.objects["Cam_BH_03_NorthShore"], "refine/v10/renders/after/beihai_xiyuan_Cam_BH_03_NorthShore.png")

# 2. Changchunyuan: move Label_澹宁居 onto green south shore lawn (42, -342, 0.5)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/work/changchunyuan_v10.blend"))
lbl = bpy.data.objects.get("Label_澹宁居")
if lbl:
    lbl.location = Vector((42.0, -348.0, 0.5))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("refine/v10/work/changchunyuan_v10.blend"))
render_cam(bpy.data.objects["Cam_CC_02_Danningju"], "refine/v10/renders/after/changchunyuan_Cam_CC_02_Danningju.png")

# 3. Qingyiyuan: thin ~60 more flowers on the promontory (y <= 32) so green lawn breathes naturally
bpy.ops.wm.open_mainfile(filepath=os.path.abspath("refine/v10/work/qingyiyuan_v10.blend"))
col = bpy.data.collections.get("V7_Vegetation")
removed_prom = 0
if col:
    prom = [o for o in col.objects if re.match(r"^V[89]", o.name) and -180 <= o.location.x <= 180 and o.location.y <= 32.0]
    prom.sort(key=lambda o: (round(o.location.x, 1), round(o.location.y, 1), o.name))
    # Remove every 2nd object on the promontory (up to 65) so it stays clustered with lawn breathing room
    for i, o in enumerate(prom):
        if i % 2 == 0 and removed_prom < 65:
            bpy.data.objects.remove(o, do_unlink=True)
            removed_prom += 1
print("Qingyiyuan extra promontory flowers removed:", removed_prom)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("refine/v10/work/qingyiyuan_v10.blend"))
render_cam(bpy.data.objects["Cam_QY_02_FrontHill"], "refine/v10/renders/after/qingyiyuan_Cam_QY_02_FrontHill.png")

# 4. Verify 0 remaining water vegetation across ALL 9 work/*_v10.blend files
SCENES = [
    "beihai_xiyuan", "changchunyuan", "chengde_bishushanzhuang",
    "jingmingyuan_yuquanshan", "jingshan_huangcheng_beijing",
    "jingyiyuan_xiangshan", "nanyuan", "qingyiyuan", "yuanmingyuan"
]
for sname in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f"refine/v10/work/{sname}_v10.blend"))
    bpy.context.view_layer.update()
    water_objs = [o for o in bpy.data.objects if o.type=='MESH' and ("water" in o.name.lower() or any("water" in m.name.lower() for m in o.data.materials if m))]
    land_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any("Vegetation" in c.name for c in o.users_collection) and any(k in o.name.lower() for k in ["lawn","hill","grass","ground"])]
    bm_w = bmesh.new()
    for o in water_objs:
        if not o.data.polygons: continue
        me=o.data.copy(); me.transform(o.matrix_world); bm_w.from_mesh(me); bpy.data.meshes.remove(me)
    bw = BVHTree.FromBMesh(bm_w); bm_w.free()
    bm_l = bmesh.new()
    for o in land_objs:
        if not o.data.polygons: continue
        me=o.data.copy(); me.transform(o.matrix_world); bm_l.from_mesh(me); bpy.data.meshes.remove(me)
    bl = BVHTree.FromBMesh(bm_l); bm_l.free()
    rem = 0
    for o in bpy.data.objects:
        if o.type=='MESH' and any("Vegetation" in c.name for c in o.users_collection):
            x, y, _ = o.matrix_world.translation
            lw,_,_,_ = bw.ray_cast(Vector((x,y,500)), Vector((0,0,-1)), 1000)
            if lw is not None:
                ll,_,_,_ = bl.ray_cast(Vector((x,y,500)), Vector((0,0,-1)), 1000)
                if ll is None or ll.z <= lw.z + 0.02:
                    rem += 1
    cams_lt10 = [o.name for o in bpy.data.objects if o.type=='CAMERA' and o.data.clip_start < 10.0]
    print(f"VERIFY {sname}: rem_water_veg={rem}, cams_lt10={cams_lt10}")

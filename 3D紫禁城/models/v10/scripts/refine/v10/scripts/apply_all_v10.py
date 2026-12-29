import re
from pathlib import Path
import bpy, bmesh, os, json, math, hashlib
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

MODELS = Path(__file__).resolve().parents[4]

SCENES = [
    ("beihai_xiyuan", "refine/v10/before/beihai_xiyuan_refined.blend", "refine/v10/work/beihai_xiyuan_v10.blend"),
    ("changchunyuan", "refine/v10/before/changchunyuan_refined.blend", "refine/v10/work/changchunyuan_v10.blend"),
    ("chengde_bishushanzhuang", "refine/v10/before/chengde_bishushanzhuang_refined.blend", "refine/v10/work/chengde_bishushanzhuang_v10.blend"),
    ("jingmingyuan_yuquanshan", "refine/v10/before/jingmingyuan_yuquanshan_refined.blend", "refine/v10/work/jingmingyuan_yuquanshan_v10.blend"),
    ("jingshan_huangcheng_beijing", "refine/v10/before/jingshan_huangcheng_beijing_refined.blend", "refine/v10/work/jingshan_huangcheng_beijing_v10.blend"),
    ("jingyiyuan_xiangshan", "refine/v10/before/jingyiyuan_xiangshan_refined.blend", "refine/v10/work/jingyiyuan_xiangshan_v10.blend"),
    ("nanyuan", "refine/v10/before/nanyuan_refined.blend", "refine/v10/work/nanyuan_v10.blend"),
    ("qingyiyuan", "refine/v10/before/qingyiyuan_refined.blend", "refine/v10/work/qingyiyuan_v10.blend"),
    ("yuanmingyuan", "refine/v10/before/yuanmingyuan_refined.blend", "refine/v10/work/yuanmingyuan_v10.blend"),
]

def exact_mesh_sig(obj):
    me = obj.data
    if not me or obj.type != 'MESH':
        return None
    mw = obj.matrix_world
    h = hashlib.md5()
    h.update(f"{len(me.vertices)}:{len(me.polygons)}:".encode())
    for v in me.vertices:
        w = mw @ v.co
        h.update(f"{w.x:.3f},{w.y:.3f},{w.z:.3f};".encode())
    for p in me.polygons:
        h.update(f"{tuple(p.vertices)};".encode())
    mats = tuple(m.name if m else "" for m in me.materials)
    return (len(me.vertices), len(me.polygons), h.hexdigest(), mats)

def remove_exact_v4_dups():
    v4_objs = [o for o in bpy.data.objects if any("V4_ArchDetail" in c.name for c in o.users_collection)]
    # Sort so base names (no .001) come first
    v4_objs.sort(key=lambda o: (".001" in o.name, o.name))
    seen = {}
    removed = []
    kept_diffs = []
    for o in v4_objs:
        sig = exact_mesh_sig(o)
        if sig in seen:
            removed.append(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
        else:
            seen[sig] = o.name
    # Check remaining base pairs that differed
    rem_objs = [o for o in bpy.data.objects if any("V4_ArchDetail" in c.name for c in o.users_collection)]
    by_base = {}
    for o in rem_objs:
        by_base.setdefault(o.name.split(".")[0], []).append(o.name)
    for base, names in by_base.items():
        if len(names) > 1:
            kept_diffs.append({"base": base, "kept": names})
    return removed, kept_diffs

def build_water_land_bvhs():
    water_objs = [o for o in bpy.data.objects if o.type=='MESH' and ("water" in o.name.lower() or any("water" in m.name.lower() for m in o.data.materials if m))]
    land_objs = [o for o in bpy.data.objects if o.type=='MESH' and not any("Vegetation" in c.name for c in o.users_collection) and any(k in o.name.lower() for k in ["lawn","hill","grass","ground"])]
    ds_objs = [o for o in bpy.data.objects if o.type=='MESH' and "dark_stone" in o.name.lower() and not any(k in c.name for c in o.users_collection for k in ["Vegetation","V4_ArchDetail","08_Beijing"])]
    if not water_objs:
        return None, None
    bm_w = bmesh.new()
    for o in water_objs:
        if not o.data.polygons: continue
        me = o.data.copy(); me.transform(o.matrix_world); bm_w.from_mesh(me); bpy.data.meshes.remove(me)
    bvh_w = BVHTree.FromBMesh(bm_w); bm_w.free()

    bm_l = bmesh.new()
    for o in land_objs:
        if not o.data.polygons: continue
        me = o.data.copy(); me.transform(o.matrix_world); bm_l.from_mesh(me); bpy.data.meshes.remove(me)
    for o in ds_objs:
        tbm = bmesh.new(); tbm.from_mesh(o.data); tbm.verts.ensure_lookup_table()
        mw = o.matrix_world; vis = set(); keep = set()
        for v in tbm.verts:
            if v.index in vis: continue
            st=[v]; vis.add(v.index); vs=[]
            while st:
                cur=st.pop(); vs.append(cur)
                for e in cur.link_edges:
                    ov=e.other_vert(cur)
                    if ov.index not in vis: vis.add(ov.index); st.append(ov)
            pts=[mw@x.co for x in vs]
            dx=max(p.x for p in pts)-min(p.x for p in pts)
            dy=max(p.y for p in pts)-min(p.y for p in pts)
            z1=max(p.z for p in pts); z0=min(p.z for p in pts)
            if dx>=15.0 and dy>=15.0 and z1>=0.45 and z0<=1.2:
                for x in vs: keep.add(x.index)
        if keep:
            for v in list(tbm.verts):
                if v.index not in keep: tbm.verts.remove(v)
            tbm.transform(mw); me=bpy.data.meshes.new("_t"); tbm.to_mesh(me); bm_l.from_mesh(me); bpy.data.meshes.remove(me)
        tbm.free()
    bvh_l = BVHTree.FromBMesh(bm_l); bm_l.free()
    return bvh_w, bvh_l

def ray_z(bvh, x, y):
    loc, _, _, _ = bvh.ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)), 1000.0)
    return loc.z if loc is not None else None

def is_water_pt(bvh_w, bvh_l, x, y):
    wz = ray_z(bvh_w, x, y)
    if wz is None: return False
    lz = ray_z(bvh_l, x, y)
    return (lz is None or lz <= wz + 0.02)

def is_safe_shore(bvh_w, bvh_l, x, y):
    if is_water_pt(bvh_w, bvh_l, x, y): return False
    # require 2.5m margin from water in 4 cardinal dirs
    for dx, dy in [(2.5,0),(-2.5,0),(0,2.5),(0,-2.5)]:
        if is_water_pt(bvh_w, bvh_l, x+dx, y+dy): return False
    lz = ray_z(bvh_l, x, y)
    return lz is not None and lz > -1.0

def fix_water_vegetation(bvh_w, bvh_l):
    if bvh_w is None:
        return 0, 0
    veg_objs = [o for o in bpy.data.objects if o.type=='MESH' and any("Vegetation" in c.name for c in o.users_collection)]
    moved = 0; deleted = 0
    for o in list(veg_objs):
        x, y, z = o.matrix_world.translation
        if not is_water_pt(bvh_w, bvh_l, x, y):
            continue
        found = None
        for r in range(3, 52, 3):
            for ai in range(16):
                ang = ai * (2*math.pi/16)
                px, py = x + r*math.cos(ang), y + r*math.sin(ang)
                if is_safe_shore(bvh_w, bvh_l, px, py):
                    lz = ray_z(bvh_l, px, py)
                    found = (px, py, lz)
                    break
            if found: break
        if found:
            o.location = Vector(found)
            moved += 1
        else:
            bpy.data.objects.remove(o, do_unlink=True)
            deleted += 1
    return moved, deleted

def add_box_to_bmesh(bm, cx, cy, cz, sx, sy, sz, rot_z=0.0):
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)

def add_bridge_segment(obj_marble, obj_ds, p0, p1, width=5.0, deck_z0=0.45, deck_z1=0.95, add_rails=True):
    """Add a clean schematic marble bridge/causeway segment from 2D p0 to p1 with optional low side rails and dark stone piers."""
    v0 = Vector((p0[0], p0[1]))
    v1 = Vector((p1[0], p1[1]))
    dv = v1 - v0
    length = dv.length
    if length < 0.5: return
    ang = math.atan2(dv.y, dv.x)
    mid = (v0 + v1) * 0.5
    bm = bmesh.new(); bm.from_mesh(obj_marble.data)
    # Main deck
    add_box_to_bmesh(bm, mid.x, mid.y, (deck_z0+deck_z1)/2, length, width, deck_z1-deck_z0, ang)
    if add_rails:
        nx, ny = -math.sin(ang), math.cos(ang)
        rw = 0.35; rh = 0.75
        for side in (-1, 1):
            rx = mid.x + nx * side * (width/2 - rw/2)
            ry = mid.y + ny * side * (width/2 - rw/2)
            add_box_to_bmesh(bm, rx, ry, deck_z1 + rh/2, length, rw, rh, ang)
            # Posts every 6m
            nposts = max(2, int(length / 6.0) + 1)
            for i in range(nposts):
                t = i / max(1, nposts-1)
                px = v0.x + dv.x*t + nx * side * (width/2 - rw/2)
                py = v0.y + dv.y*t + ny * side * (width/2 - rw/2)
                add_box_to_bmesh(bm, px, py, deck_z1 + rh + 0.15, 0.55, 0.55, 0.35, ang)
    bm.to_mesh(obj_marble.data); bm.free(); obj_marble.data.update()
    if obj_ds is not None:
        bm2 = bmesh.new(); bm2.from_mesh(obj_ds.data)
        npiers = max(1, int(length / 12.0))
        for i in range(npiers):
            t = (i + 0.5) / npiers
            px = v0.x + dv.x*t; py = v0.y + dv.y*t
            add_box_to_bmesh(bm2, px, py, deck_z0/2, 1.4, width*0.85, deck_z0+0.3, ang)
        bm2.to_mesh(obj_ds.data); bm2.free(); obj_ds.data.update()

def add_pier_head(obj_marble, obj_ds, cx, cy, ang=0.0, length=12.0, width=16.0, z0=0.35, z1=0.95):
    """Add an unmistakable lakeside pier/landing (码头) with platform, steps, and mooring posts."""
    bm = bmesh.new(); bm.from_mesh(obj_marble.data)
    add_box_to_bmesh(bm, cx, cy, (z0+z1)/2, length, width, z1-z0, ang)
    # Two front step ledges & 4 corner mooring bollards
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    add_box_to_bmesh(bm, cx + ux*(length/2 + 0.7), cy + uy*(length/2 + 0.7), z0 + 0.25, 1.4, width*0.8, 0.5, ang)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px = cx + ux*sx*(length/2 - 0.8) + nx*sy*(width/2 - 0.8)
            py = cy + uy*sx*(length/2 - 0.8) + ny*sy*(width/2 - 0.8)
            add_box_to_bmesh(bm, px, py, z1 + 0.55, 0.75, 0.75, 1.1, ang)
    bm.to_mesh(obj_marble.data); bm.free(); obj_marble.data.update()
    if obj_ds is not None:
        bm2 = bmesh.new(); bm2.from_mesh(obj_ds.data)
        add_box_to_bmesh(bm2, cx, cy, z0/2, length*0.92, width*0.92, z0+0.3, ang)
        bm2.to_mesh(obj_ds.data); bm2.free(); obj_ds.data.update()

def remove_box_verts_from_mesh(obj, x0, x1, y0, y1, z0=-10, z1=10):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    mw = obj.matrix_world
    vis = set(); to_del = set()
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
        if x0<=cx<=x1 and y0<=cy<=y1 and z0<=cz<=z1:
            for x in vs: to_del.add(x)
    if to_del:
        bmesh.ops.delete(bm, geom=list(to_del), context='VERTS')
        bm.to_mesh(obj.data); obj.data.update()
    bm.free()
    return len(to_del)

def transform_box_components(obj, x0, x1, y0, y1, src_origin, dst_origin, rot_z_rad):
    """Move & rotate every connected component whose centroid lies in [x0..x1, y0..y1]."""
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    mw = obj.matrix_world; inv_mw = mw.inverted()
    vis = set(); moved_comps = 0
    M = Matrix.Translation(dst_origin) @ Matrix.Rotation(rot_z_rad, 4, 'Z') @ Matrix.Translation(-src_origin)
    for v in bm.verts:
        if v.index in vis: continue
        st=[v]; vis.add(v.index); vs=[]
        while st:
            cur=st.pop(); vs.append(cur)
            for e in cur.link_edges:
                ov=e.other_vert(cur)
                if ov.index not in vis: vis.add(ov.index); st.append(ov)
        pts=[mw@x.co for x in vs]
        cx=sum(p.x for p in pts)/len(pts); cy=sum(p.y for p in pts)/len(pts)
        if x0<=cx<=x1 and y0<=cy<=y1:
            for x in vs:
                wp = mw @ x.co
                x.co = inv_mw @ (M @ wp)
            moved_comps += 1
    if moved_comps:
        bm.to_mesh(obj.data); obj.data.update()
    bm.free()
    return moved_comps

def fix_cameras():
    changed = []
    for o in bpy.data.objects:
        if o.type == 'CAMERA' and o.data.clip_start < 10.0:
            old = round(o.data.clip_start, 3)
            o.data.clip_start = 10.0
            changed.append(f"{o.name}({old}->10.0)")
    return changed

summary = {}

for sname, src, dst in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
    sinfo = {"bridges_fixed": [], "trees_moved": 0, "trees_deleted": 0, "dups_removed": 0, "diffs_kept": [], "labels_moved": [], "cams_changed": [], "special": []}

    # 1. Task 3: Exact V4_ArchDetail duplicates (do BEFORE gate moves so we don't move duplicates)
    rem, kept = remove_exact_v4_dups()
    sinfo["dups_removed"] = len(rem)
    sinfo["diffs_kept"] = kept

    # 2. Task 7: Cameras clip_start = 10
    sinfo["cams_changed"] = fix_cameras()

    # 3. Task 1 & Scene-specific tasks (Bridges, Beijing Palace, Nanyuan Gates, Qingyiyuan Thinning)
    if sname == "beihai_xiyuan":
        bm_o = bpy.data.objects["Beihai_marble"]
        ds_o = bpy.data.objects["Beihai_dark_stone"]
        # Remove the 4 southward dead-end white walkways of 五龙亭 (Y in 495..542)
        del_v = 0
        for px in (-330, -285, -195, -150):
            del_v += remove_box_verts_from_mesh(bm_o, px-4, px+4, 495, 542, 0.0, 2.0)
        # Connect all 5 pavilions NORTH to the shore corridor at Y=575
        pavs = [(-330, 532), (-285, 546), (-240, 560), (-195, 546), (-150, 532)]
        for px, py in pavs:
            add_bridge_segment(bm_o, ds_o, (px, py+4.0), (px, 577.0), width=4.2, deck_z0=0.45, deck_z1=0.85, add_rails=True)
        # Connect adjacent pavilions to each other (classic Five Dragon Pavilions layout)
        for i in range(len(pavs)-1):
            add_bridge_segment(bm_o, ds_o, pavs[i], pavs[i+1], width=3.8, deck_z0=0.45, deck_z1=0.85, add_rails=True)
        sinfo["bridges_fixed"].append(f"五龙亭北岸: 移除4条向南入水死端栈道({del_v}verts), 新建5条向北接廊桥+4条亭间连桥")
        # Label_琼华岛 off YongAn bridge head
        lbl = bpy.data.objects.get("Label_琼华岛")
        if lbl:
            old = [round(v,1) for v in lbl.location]
            lbl.location = Vector((-22.0, -110.0, 0.5))
            sinfo["labels_moved"].append(f"Label_琼华岛: {old}->[-22.0, -110.0, 0.5]")

    elif sname == "changchunyuan":
        bm_o = bpy.data.objects["Changchunyuan_marble"]
        ds_o = bpy.data.objects["Changchunyuan_dark_stone"]
        add_bridge_segment(bm_o, ds_o, (-180.0, 42.0), (-180.0, 6.0), width=4.0, deck_z0=0.45, deck_z1=1.1, add_rails=True)
        sinfo["bridges_fixed"].append("西北湖桥(-180, 40->6): 向南延接36m至南岸")
        lbl = bpy.data.objects.get("Label_澹宁居")
        if lbl:
            old = [round(v,1) for v in lbl.location]
            lbl.location = Vector((36.0, -295.0, 1.2))
            sinfo["labels_moved"].append(f"Label_澹宁居: {old}->[36.0, -295.0, 1.2]")

    elif sname == "chengde_bishushanzhuang":
        bm_o = bpy.data.objects["Chengde_marble"]
        ds_o = bpy.data.objects["Chengde_dark_stone"]
        # B1_SW: extend from (430, -740) along (0.055, 0.998) by +20m onto flower-tree island
        add_bridge_segment(bm_o, ds_o, (429.8, -742.0), (431.0, -720.0), width=5.5, deck_z0=0.45, deck_z1=1.15, add_rails=True)
        # B2_Mid: extend from (600, -400) along (0.555, 0.832) by +34m onto mid-lake island
        add_bridge_segment(bm_o, ds_o, (598.0, -403.0), (618.0, -373.0), width=5.5, deck_z0=0.45, deck_z1=1.15, add_rails=True)
        # B3_Back: add clear lakeside pier head at (220, 40) facing NW (-0.707, 0.707)
        add_pier_head(bm_o, ds_o, 217.0, 43.0, ang=math.radians(135.0), length=10.0, width=14.0, z0=0.40, z1=1.05)
        sinfo["bridges_fixed"].append("左下花树岛桥(430,-740->-720): 延接22m上岛")
        sinfo["bridges_fixed"].append("中景湖岛桥(600,-400->618,-373): 延接36m上岛")
        sinfo["bridges_fixed"].append("后湖栈道(220,40): 增设码头泊岸收头")

    elif sname == "jingshan_huangcheng_beijing":
        bm_o = bpy.data.objects["Huangcheng_marble"]
        ds_o = bpy.data.objects["Huangcheng_dark_stone"]
        add_bridge_segment(bm_o, ds_o, (-1010.0, 1008.0), (-1010.0, 1026.0), width=8.0, deck_z0=0.45, deck_z1=1.25, add_rails=True)
        add_pier_head(bm_o, ds_o, -760.0, -198.0, ang=math.radians(90.0), length=10.0, width=12.0, z0=0.40, z1=1.05)
        sinfo["bridges_fixed"].append("西苑北桥(-1010, 1008->1026): 向北延接18m至北岸")
        sinfo["bridges_fixed"].append("南海栈桥(-760, -198): 增设码头收头")

        # Task 4: Import garden collections and inner-court meshes from the bundled palace.
        fc_path = str(MODELS / "scene/forbidden_city_with_gardens_refined.blend")
        # 1) Append 09_InnerGardens and V6_Vegetation collections
        with bpy.data.libraries.load(fc_path, link=False) as (data_from, data_to):
            data_to.collections = [c for c in ["09_InnerGardens", "V6_Vegetation"] if c in data_from.collections]
        added_cols = []
        for col in data_to.collections:
            if col is not None:
                bpy.context.scene.collection.children.link(col)
                added_cols.append(f"{col.name}({len(col.objects)}objs)")
        # 2) Replace the 8 differing objects in 03_InnerCourt_Palaces
        ic_col = bpy.data.collections.get("03_InnerCourt_Palaces")
        diff_names = []
        if ic_col:
            old_ic = {o.name: o for o in ic_col.objects if o.type == 'MESH'}
            with bpy.data.libraries.load(fc_path, link=False) as (data_from, data_to):
                data_to.objects = [n for n in old_ic.keys() if n in data_from.objects]
            for new_o in data_to.objects:
                if new_o is None: continue
                orig_name = new_o.name.split(".")[0] if new_o.name not in old_ic else new_o.name
                old_o = old_ic.get(orig_name)
                if old_o and len(old_o.data.polygons) != len(new_o.data.polygons):
                    # Swap mesh data cleanly so name/collection stay exact
                    old_me = old_o.data
                    old_o.data = new_o.data
                    bpy.data.meshes.remove(old_me)
                    diff_names.append(orig_name)
                bpy.data.objects.remove(new_o, do_unlink=True)
        sinfo["special"].append(f"宫城同步: 追加 {', '.join(added_cols)}; 更新 03_InnerCourt_Palaces 差异网格 {len(diff_names)} 项 ({diff_names})")

    elif sname == "jingyiyuan_xiangshan":
        lbl = bpy.data.objects.get("Label_碧云寺")
        if lbl:
            old = [round(v,1) for v in lbl.location]
            lbl.location = Vector((330.0, 372.0, 0.4))
            sinfo["labels_moved"].append(f"Label_碧云寺: {old}->[330.0, 372.0, 0.4]")

    elif sname == "nanyuan":
        bm_o = bpy.data.objects["Nanyuan_marble"]
        ds_o = bpy.data.objects["Nanyuan_dark_stone"]
        # 1) Extend lake pavilion bridge (-200, 160 -> 188) onto island
        add_bridge_segment(bm_o, ds_o, (-200.0, 158.0), (-200.0, 190.0), width=5.0, deck_z0=0.45, deck_z1=1.15, add_rails=True)
        sinfo["bridges_fixed"].append("湖区左下亭岛桥(-200, 158->190): 向北延接32m至亭岛")
        # 2) Trim Nanyuan_path at south shore (Y=145) and add lakeside pier (码头)
        np_o = bpy.data.objects.get("Nanyuan_path")
        if np_o:
            bm = bmesh.new(); bm.from_mesh(np_o.data); mw = np_o.matrix_world; inv_mw = mw.inverted()
            for v in bm.verts:
                wp = mw @ v.co
                if wp.y > 145.0:
                    wp.y = 145.0
                    v.co = inv_mw @ wp
            bm.to_mesh(np_o.data); bm.free(); np_o.data.update()
        add_pier_head(bm_o, ds_o, 0.0, 150.0, ang=math.radians(90.0), length=14.0, width=18.0, z0=0.35, z1=0.95)
        sinfo["bridges_fixed"].append("湖区南岸主路末端(0, 145->157): 截齐入水段并增设码头泊岸构造")

        # 3) Task 5: Move 东红门 (900,-1900)->(2400,200,+90deg) and 西红门 (-900,-1900)->(-2400,0,-90deg), close south wall gaps
        gw = bpy.data.objects.get("Nanyuan_grey_wall")
        if gw:
            bm = bmesh.new(); bm.from_mesh(gw.data)
            # Close south wall gaps at X=[-912..-888] and X=[888..912], Y=[-1903..-1897], Z=[0..4.8]
            add_box_to_bmesh(bm, -900.0, -1900.0, 2.4, 26.0, 6.0, 4.8, 0.0)
            add_box_to_bmesh(bm,  900.0, -1900.0, 2.4, 26.0, 6.0, 4.8, 0.0)
            bm.to_mesh(gw.data); bm.free(); gw.data.update()
        moved_e = 0; moved_w = 0
        for o in bpy.data.objects:
            if o.type != 'MESH': continue
            if any("Vegetation" in c.name for c in o.users_collection): continue
            moved_e += transform_box_components(o, 865, 935, -1935, -1865, Vector((900.0, -1900.0, 0.0)), Vector((2400.0, 200.0, 0.0)), math.radians(90.0))
            moved_w += transform_box_components(o, -935, -865, -1935, -1865, Vector((-900.0, -1900.0, 0.0)), Vector((-2400.0, 0.0, 0.0)), math.radians(-90.0))
        pe = bpy.data.objects.get("Plaque_东红门_900_-1900")
        if pe:
            pe.location = Vector((2404.9, 200.0, 5.2))
            pe.rotation_euler = (math.radians(90.0), 0.0, math.radians(90.0))
        pw = bpy.data.objects.get("Plaque_西红门_-900_-1900")
        if pw:
            pw.location = Vector((-2404.9, 0.0, 5.2))
            pw.rotation_euler = (math.radians(90.0), 0.0, math.radians(-90.0))
        sinfo["special"].append(f"南苑门位修正: 封堵南墙两处旧缺口; 东红门移至东墙(2400,200,+90°,{moved_e}组件); 西红门移至西墙(-2400,0,-90°,{moved_w}组件); 保留南红门与北红门")

        # 4) Label_南苑 off road
        lbl = bpy.data.objects.get("Label_南苑")
        if lbl:
            old = [round(v,1) for v in lbl.location]
            lbl.location = Vector((78.0, -1750.0, 0.4))
            sinfo["labels_moved"].append(f"Label_南苑: {old}->[78.0, -1750.0, 0.4]")

    elif sname == "qingyiyuan":
        # Task 8: Thin flower clusters on front hill by ~1/3, keeping central approach readable & no bare large lawn
        col = bpy.data.collections.get("V7_Vegetation")
        if col:
            front_plants = [o for o in col.objects if re.match(r"^V[89]", o.name)]
            target_del = int(round(len(front_plants) / 3.0))
            to_remove = []
            remaining = []
            # Step 1: Clear central climbing approach between corridor and Paiyundian (|x| < 12, 20 <= y <= 185)
            for o in front_plants:
                x, y, z = o.location
                if abs(x) < 12.0 and 20.0 <= y <= 185.0:
                    to_remove.append(o)
                else:
                    remaining.append(o)
            # Step 2: Spatial grid thinning on remaining (prioritize densest cells on promontory & mid slope)
            cell_size = 10.0
            cells = {}
            for o in remaining:
                key = (int(math.floor(o.location.x / cell_size)), int(math.floor(o.location.y / cell_size)))
                cells.setdefault(key, []).append(o)
            # Sort each cell deterministically by name; iteratively pop from cells with >= 2 items (densest first)
            for k in cells:
                cells[k].sort(key=lambda o: o.name)
            while len(to_remove) < target_del:
                # find densest cells
                cands = [k for k, lst in cells.items() if len(lst) >= 2]
                if not cands:
                    break
                cands.sort(key=lambda k: (-len(cells[k]), k))
                for k in cands:
                    if len(to_remove) >= target_del:
                        break
                    # remove 1 item from this dense cell
                    to_remove.append(cells[k].pop())
            for o in to_remove:
                bpy.data.objects.remove(o, do_unlink=True)
            sinfo["special"].append(f"清漪园前山花丛降密: 原 {len(front_plants)} 株, 移除 {len(to_remove)} 株 ({100.0*len(to_remove)/max(1, len(front_plants)):.1f}%), 保留中轴登山通道并避免成片裸坪")

    elif sname == "yuanmingyuan":
        bm_o = bpy.data.objects["Yuanmingyuan_marble"]
        ds_o = bpy.data.objects["Yuanmingyuan_dark_stone"]
        # 1) Jiuzhou south bridge: extend south from -560 to -574
        add_bridge_segment(bm_o, ds_o, (-420.0, -558.0), (-420.0, -575.0), width=5.0, deck_z0=0.45, deck_z1=1.15, add_rails=True)
        # 2) Pengdao Yaotai bridge: connect (120, 30) east & west to flanking islands (X=86..154)
        add_bridge_segment(bm_o, ds_o, (86.0, 30.0), (154.0, 30.0), width=3.8, deck_z0=0.45, deck_z1=1.05, add_rails=True)
        # 3) Eastern Fuhai bridge (720, -150..10): extend south to -204 and north to +50
        add_bridge_segment(bm_o, ds_o, (720.0, -148.0), (720.0, -204.0), width=6.0, deck_z0=0.45, deck_z1=1.20, add_rails=True)
        add_bridge_segment(bm_o, ds_o, (720.0, 8.0), (720.0, 50.0), width=6.0, deck_z0=0.45, deck_z1=1.20, add_rails=True)
        sinfo["bridges_fixed"].append("九州清晏南桥(-420, -558->-575): 向南延接17m至南岸")
        sinfo["bridges_fixed"].append("蓬岛瑶台连桥(86..154, y=30): 横向联通东西两辅岛")
        sinfo["bridges_fixed"].append("福海东侧长桥(720, -150..10 -> -204..50): 两端延接至南北岸")

        lbl1 = bpy.data.objects.get("Label_圆明园")
        if lbl1:
            old = [round(v,1) for v in lbl1.location]
            lbl1.location = Vector((-358.0, -470.0, 0.5))
            sinfo["labels_moved"].append(f"Label_圆明园: {old}->[-358.0, -470.0, 0.5]")
        lbl2 = bpy.data.objects.get("Label_海晏堂")
        if lbl2:
            old = [round(v,1) for v in lbl2.location]
            lbl2.location = Vector((800.0, 710.0, 0.3))
            sinfo["labels_moved"].append(f"Label_海晏堂: {old}->[800.0, 710.0, 0.3]")

    # 4. Task 2: Fix water vegetation AFTER any terrain/bridge/palace updates
    bvh_w, bvh_l = build_water_land_bvhs()
    tm, td = fix_water_vegetation(bvh_w, bvh_l)
    sinfo["trees_moved"] = tm
    sinfo["trees_deleted"] = td

    # Post-fix programmatic check for remaining water vegetation
    rem_w_veg = 0
    if bvh_w is not None:
        for o in bpy.data.objects:
            if o.type=='MESH' and any("Vegetation" in c.name for c in o.users_collection):
                x, y, _ = o.matrix_world.translation
                if is_water_pt(bvh_w, bvh_l, x, y):
                    rem_w_veg += 1
    sinfo["remaining_water_veg"] = rem_w_veg

    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst))
    summary[sname] = sinfo
    print(f"DONE {sname}: dups={sinfo['dups_removed']} veg_moved={tm} veg_del={td} rem_veg={rem_w_veg} bridges={len(sinfo['bridges_fixed'])} labels={len(sinfo['labels_moved'])} cams={len(sinfo['cams_changed'])}")

with open("refine/v10/work/fix_summary.json", "w") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

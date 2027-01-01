"""Blender 4.3.2. Build editable, additive landscape editions from the published scenes.
Run with -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build_landscapes.py
Append -- 03 to build just one scene. Output is confined to 整体模型/.
"""
from collections import Counter, defaultdict
from math import cos, sin, tau, floor, hypot
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / "Qing_Imperial_Palace"
OUT = ROOT / "整体模型"
# Site, source, tree count budget, hillside evergreen share, height in metres.
SITES = [
    ("01_宫城", Q/"blender/宫城_结构校核.blend", 54, .65, (3.4, 7.5)),
    ("02_北京城与景山", Q/"scenes/北京城_对位.blend", 2600, .53, (6, 13)),
    ("03_圆明三园", Q/"blender/圆明三园_结构校核.blend", 6800, .30, (5, 13)),
    ("04_北海与西苑", "beihai_xiyuan", 1150, .31, (5, 12)),
    ("05_清漪园", "qingyiyuan", 2050, .45, (5, 12)),
    ("06_畅春园", "changchunyuan", 900, .28, (4, 10)),
    ("07_静明园与玉泉山", "jingmingyuan_yuquanshan", 1650, .64, (5, 13)),
    ("08_静宜园与香山", "jingyiyuan_xiangshan", 2500, .73, (5, 13)),
    ("09_南苑", "nanyuan", 1600, .15, (5, 10)),
    ("10_承德避暑山庄", "chengde_bishushanzhuang", 3300, .58, (6, 15)),
]

COLORS = {
    "路缘": (.41,.39,.335), "青砖": (.235,.227,.205), "灰砖": (.251,.244,.222),
    "干": (.134,.067,.032), "枝": (.21,.119,.053),
    "松阴": (.021,.072,.047), "松青": (.043,.14,.077), "松梢": (.08,.215,.112),
    "叶阴": (.041,.12,.043), "叶青": (.096,.235,.072), "叶梢": (.183,.319,.083),
    "柳青": (.148,.275,.068), "柳梢": (.26,.394,.095),
    "苇": (.24,.32,.099), "苇尖": (.43,.42,.16),
    "石青": (.254,.253,.213), "石灰": (.375,.341,.284),
    "槅扇": (.168,.032,.016), "窗纸": (.57,.481,.315), "裙板": (.33,.064,.025),
    "框": (.285,.056,.022), "青枋": (.029,.113,.131), "线脚": (.57,.323,.086),
}


def collection(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def material(name):
    key = "总体·" + name
    m = bpy.data.materials.get(key)
    if m is None:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        shader = m.node_tree.nodes.get("Principled BSDF")
        m.diffuse_color = (*COLORS[name], 1)
        shader.inputs["Base Color"].default_value = m.diffuse_color
        shader.inputs["Roughness"].default_value = .78
    return m


class Parts:
    def __init__(self):
        self.verts, self.faces, self.colors = [], [], []

    def loft(self, rings, color):
        start, n = len(self.verts), len(rings[0])
        for ring in rings:
            self.verts.extend(ring)
        self.faces.append(tuple(reversed(range(start, start+n))))
        for j in range(len(rings)-1):
            row = start + j*n
            for i in range(n):
                a, b = row+i, row+(i+1)%n
                self.faces.append((a,b,b+n,a+n))
        self.faces.append(tuple(range(len(self.verts)-n, len(self.verts))))
        self.colors.extend([color]*(2+n*(len(rings)-1)))

    def branch(self, a, b, r, tip, color, sides=6):
        a, b = Vector(a), Vector(b)
        axis = (b-a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        circle = [u*cos(i*tau/sides) + v*sin(i*tau/sides) for i in range(sides)]
        self.loft([[p + t*rad for t in circle] for p,rad in ((a,r),(b,tip))],color)

    def crown(self, rng, x,y,z, rx,ry,rz, color):
        rings = []
        for elev, width in [(-.93,.34),(-.35,.91),(.26,1),(.87,.46)]:
            ring = []
            for i in range(7):
                a = tau*i/7 + elev*.27
                w = width*rng.uniform(.76,1.19)
                ring.append((x+rx*w*cos(a), y+ry*w*sin(a), z+rz*(elev+rng.uniform(-.11,.11))))
            rings.append(ring)
        self.loft(rings,color)

    def finish(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        ids = {c:i for i,c in enumerate(dict.fromkeys(self.colors))}
        for c in ids:
            me.materials.append(material(c))
        me.polygons.foreach_set("material_index", [ids[c] for c in self.colors])
        me.update()
        return me


def plant(kind, seed):
    """Use shared tree meshes with branched trunks and irregular layered crowns."""
    r = Random(seed)
    p = Parts()
    if kind == "岸石":
        for i in range(4):
            a = i*2.4
            p.crown(r, .65*cos(a),.47*sin(a),.05, r.uniform(.4,.92),.6,r.uniform(.38,.83),
                    r.choice(["石青","石灰"]))
    elif kind == "芦苇":
        for i in range(22):
            x,y = r.uniform(-.58,.58), r.uniform(-.58,.58)
            h = r.uniform(.43,1.14)
            p.branch((x,y,-.18),(1.42*x,1.42*y,h),.029,.007,
                     r.choice(["苇","苇","苇尖"]),3)
    else:
        pine = kind == "松柏"
        lean = r.uniform(-.06,.06)
        p.branch((0,0,-.046),(lean,0,.81 if pine else .65),.027,.008,"干",9)
        for i in range(15 if pine else 10):
            a = i*2.4+r.uniform(-.35,.35)
            t = i/(15 if pine else 10)
            z = (.32+.53*t) if pine else (.48+.32*t)
            span = (.19*(1-.8*t) if pine else .23*(1-.52*t))*r.uniform(.8,1.12)
            x,y = lean*z+span*cos(a),span*sin(a)
            p.branch((lean*(z-.18)/.81,0,min(.6,z-.18)),(x,y,z),.012,.004,"枝")
            w = r.uniform(.105,.155)*(1-.43*t) if pine else r.uniform(.138,.20)
            color = r.choice(["松阴","松青","松梢"] if pine else
                             ["叶阴","柳青","柳梢"] if kind=="垂柳" else ["叶阴","叶青","叶梢"])
            p.crown(r,x,y,z,w,w*.86,w*(.65 if pine else .94),color)
            if kind == "垂柳":
                for k in range(4):
                    xx,yy = x+r.uniform(-.085,.085),y+r.uniform(-.085,.085)
                    p.branch((xx,yy,z),(xx*1.16,yy*1.16,z-r.uniform(.23,.43)),
                             .024,.006,r.choice(["柳青","柳梢"]),4)
        p.crown(r,lean,0,.87,.095 if pine else .157,.11,.144,"松青" if pine else "叶青")
    return p.finish(f"{kind}·{seed}")


def facade(o, dest, block):
    """Fit screen doors and windows to real column bays. Keep blind walls unchanged."""
    if any(k in o.name for k in ("墙","桥","影壁","碑","西洋","牌楼")):
        return 0
    mesh = o.data
    cols, walls = [], []
    for f in mesh.polygons:
        mat = o.material_slots[f.material_index].name
        if mat.startswith("YMY_RedWood") and f.normal.z < -.99 and len(f.vertices)>=6:
            cols.append(o.matrix_world @ f.center)
        if mat.startswith("YMY_RedWall") and len(f.vertices)==4 and f.area>14 and abs(f.normal.z)<.001:
            walls.append(f)
    if not cols or not walls:
        return 0
    parts = Parts()
    count = 0
    for face in walls:
        pts = [o.matrix_world @ mesh.vertices[i].co for i in face.vertices]
        n = (o.matrix_world.to_3x3() @ face.normal).normalized()
        u = Vector((-n.y,n.x,0))
        plane = n.dot(pts[0])
        lo,hi = min(u.dot(v) for v in pts),max(u.dot(v) for v in pts)
        z = min(v.z for v in pts)
        h = max(v.z for v in pts)-z
        line = sorted(u.dot(c) for c in cols if abs(c.z-z)<.01 and .08<n.dot(c)-plane<.9
                      and lo-.9<u.dot(c)<hi+.9)
        if len(line)<4 or abs(line[0]-lo)>.9 or abs(line[-1]-hi)>.9:
            # No exposed column row at enclosed upper storeys and projecting
            # vestibules. Subdivide only the long sides of these separate boxes.
            upper = z > min(c.z for c in cols) + 2.5
            porch = z < min(c.z for c in cols) - .03 and 4.2 < hi-lo < 8
            if not ((upper and hi-lo > 6) or porch) or h < 2.15:
                continue
            bays = 3 if hi-lo < 12 else 5 if hi-lo < 20 else 7
            line = [lo+(hi-lo)*i/bays for i in range(bays+1)]

        def box(x0,x1,z0,z1,offset,depth,mat):
            ring = [(x0,offset+depth),(x1,offset+depth),(x1,offset),(x0,offset)]
            parts.loft([[u*x+n*(plane+y)+Vector((0,0,z+v)) for x,y in ring] for v in (z0,z1)],mat)

        for i,(a,b) in enumerate(zip(line,line[1:])):
            if not 1.48 < b-a < 8:
                continue
            l,r = a+.37,b-.37
            # Reject a bay if a portico, plinth, wing or neighbouring hall occupies
            # its first 90 mm. A 2 mm offset excludes the backing wall itself.
            prism = [u*along+n*(plane+depth)+Vector((0,0,z+level))
                     for level in (.025,h*.815+.26)
                     for along,depth in ((l-.04,.002),(r+.04,.002),(r+.04,.092),(l-.04,.092))]
            hull = BVHTree.FromPolygons(prism, [(0,1,2,3),(4,5,6,7),(0,1,5,4),
                                                  (1,2,6,5),(2,3,7,6),(3,0,4,7)])
            if block.overlap(hull):
                continue
            foot = .035 if i*2==len(line)-2 else h*.235
            sill,top = h*.36,h*.815
            box(l,r,foot,sill,0,.045,"裙板")
            box(l,r,sill,top,0,.045,"窗纸")
            box(l,r,top,top+.09,0,.07,"框")
            box(l,r,top+.09,top+.22,0,.065,"青枋")
            box(l,r,top+.22,top+.25,0,.065,"线脚")
            for j in range(5):
                x = l+(r-l)*j/4
                box(x-.037,x+.037,foot,top,.045,.046,"框")
            for j in range(4):
                x = l+(r-l)*(j+.5)/4
                box(x-.018,x+.018,sill,top,.045,.024,"槅扇")
                left,right = l+(r-l)*j/4+.037,l+(r-l)*(j+1)/4-.037
                for level in (foot+.04,sill-.055,sill+(top-sill)*.38,sill+(top-sill)*.76):
                    box(left,right,level,level+.044,.069,.018,"槅扇")
            count += 1
    if count:
        name = "槅扇·"+o.name[4:]
        obj = bpy.data.objects.new(name,parts.finish(name))
        obj["依据对象"] = o.name
        obj["开间"] = count
        dest.objects.link(obj)
    return count


def bounds(o):
    pts = [o.matrix_world@Vector(p) for p in o.bound_box]
    return tuple(f(v[i] for v in pts) for i in range(3) for f in (min,max))


def bvh(objects):
    if not objects:
        return None
    verts, faces = [], []
    for o in objects:
        offset = len(verts)
        mw = o.matrix_world
        verts.extend(mw@v.co for v in o.data.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces)


def elevation(tree,x,y):
    if tree:
        pos = tree.ray_cast((x,y,350),(0,0,-1),550)[0]
        if pos is not None:
            return pos.z
    return -999.


def survey(objects, idx):
    land, water, solids = [], [], []
    occupied = defaultdict(list)
    for o in objects:
        if o.type!='MESH' or o.hide_render or o.hide_viewport:
            continue
        name = o.name
        if idx==2 and o.library and name!='OuterDefenses_outer_ground':
            continue
        if idx==1:
            x0,x1,y0,y1,_,_ = bounds(o)
            if x1 < -65 or x0 > 65 or y0 > 455 or y1 < 331:
                continue
        if name.startswith(("V4_","V5_","V6_","V7_")) and "Arch" not in name:
            x0,x1,y0,y1,_,_ = bounds(o)
            x,y = (x0+x1)*.5,(y0+y1)*.5
            occupied[floor(x/12),floor(y/12)].append((x,y,min(6,(x1-x0+y1-y0)*.2)))
        elif name in ("YMY_Park_Land","宫城地坪与金水河岸","OuterDefenses_outer_ground",
                      "SurroundGround_outer_ground") or name.endswith(("_grass","_hill","_lawn")) or name.startswith("YMY_Hill_"):
            if idx!=1 or name=="宫城地坪与金水河岸":
                land.append(o)
        elif name.endswith("_water") or name=="YMY_Water_1780_Network":
            water.append(o)
        elif name not in ("Ground_outer_ground","YMY_Outer_Ground","YMY_Park_Footprint_Base"):
            if idx == 2 and name.startswith("Beijing_") and "street" not in name:
                continue
            solids.append(o)
    if idx==1:
        area = (-61,61,341,446)
    elif idx==2:
        area = (-1530,350,-900,1610)
    else:
        base = next(o for o in land if o.name.endswith("_grass") or o.name=="YMY_Park_Land")
        area = bounds(base)[:4]
    return bvh(land),bvh(water),bvh(solids),occupied,area,water



# Design extents derived from the saved stair and gate bounds. Inferred courtyard
# paving only: no changes to the historical water, wall, bridge or plinth meshes.
PAVING = {
    "大宫门": [(-567, -664.85,-651.65,5.8),(-567,-556.35,-545.93,5.8),
              (-512,-563.34,-552.97,4),(-622,-563.34,-552.97,4)],
    "前朝": [(-566.7,-522.24,-423.42,6.8),(-566.67,-404,-378.82,8),
             (-566.67,-348,-336.68,5.2)],
    "九洲清晏": [(-566,-260.34,-193.76,4.8),(-442,-222.12,-214.68,3.2),
                  (-442,-197.32,-191.59,3.2)],
    "勤政亲贤": [(-403.97,-305.37,-294.72,4)],
    "含经堂": [(866.72,180.6,234.68,4.8),(866.72,249.65,295.78,5.6),
               (866.72,327.31,377.15,4.8),(866.72,396.72,425.18,3.6)],
    "正觉寺": [(527.68,-680.82,-677.67,3.4),(522.91,-633.47,-620.53,3.4),
               (522.91,-608.23,-601.35,3.4)],
}


def pave(root, ground, lake, block):
    dest = collection("03·院落甬路",root)
    count = 0
    for name,runs in PAVING.items():
        parts = Parts()
        segments = 0
        for x,start,end,w in runs:
            n = max(1,round((end-start)/1.5))
            for i in range(n):
                a = start + (end-start)*i/n
                b = start + (end-start)*(i+1)/n
                if any(abs(elevation(ground,xx,y)-.4)>.002 or elevation(lake,xx,y)>-.5
                       for xx in (x-w/2,x,x+w/2) for y in (a,(a+b)/2,b)):
                    continue
                l,r = x-w/2,x+w/2
                # Clip against steps and walls at paving height, not overhanging roofs.
                box = [(xx,y,z) for z in (.401,.46) for xx,y in ((l,a),(r,a),(r,b),(l,b))]
                if block.overlap(BVHTree.FromPolygons(box,[(0,1,2,3),(4,5,6,7),(0,1,5,4),
                                                           (1,2,6,5),(2,3,7,6),(3,0,4,7)])):
                    continue
                for u,v,mat in ((l,l+.21,"路缘"),(l+.21,r-.21,"青砖" if i%3 else "灰砖"),(r-.21,r,"路缘")):
                    parts.loft([[(u,a,z),(v,a,z),(v,b,z),(u,b,z)] for z in (.4,.44)],mat)
                segments += 1
        if segments:
            o = bpy.data.objects.new("甬路·"+name,parts.finish("铺地·"+name))
            o["铺地段"] = segments
            dest.objects.link(o)
            count += 1
    return count


def build(site):
    title,source,budget,pine_share,heights = site
    idx = int(title[:2])
    if isinstance(source,str):
        source, = (ROOT/"models/v10").glob(f"*/{source}/{source}_refined.blend")
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    for o in scene.objects:
        if not o.library and o.name.startswith("Label_"):
            o.hide_render = o.hide_viewport = True
    print("SURVEY",title,flush=True)
    ground,lake,block,used,area,waters = survey(scene.objects,idx)
    parent = bpy.data.collections["宫城母版"] if idx==1 else scene.collection
    root = collection("整体建模·"+title,parent)
    root["说明"] = "按现有地形与建筑布置的景观推演，树种、株位和槅扇样式为示意。"
    rng = Random(178000+idx)
    groups,templates,counts = {},{},Counter()

    def add(kind,x,y,size):
        z = elevation(ground,x,y)
        if z < -.1 or elevation(lake,x,y)>=z-.01:
            return False
        if idx==1 and (abs(x)<7 or abs(y-389)<3 or z>.02):
            return False
        if idx==2 and not ((-288<x<288 and 615<y<1317 and abs(x)>13) or -1500<x<-493):
            return False
        if idx==3:
            if -591<x<-541 and y < -140:
                return False
            if any(abs(x-cx)<width/2+size*.34 and a-2<y<b+2
                   for runs in PAVING.values() for cx,a,b,width in runs):
                return False
        radius = size*(.31 if kind=="松柏" else .42 if kind in ("垂柳","乔木") else 1)
        ix,iy = floor(x/12),floor(y/12)
        for u in range(ix-1,ix+2):
            for v in range(iy-1,iy+2):
                if any(hypot(xx-x,yy-y)<.9*(radius+rr) for xx,yy,rr in used.get((u,v),())):
                    return False
        if elevation(block,x,y)>z-.01:
            return False
        for i in range(8):
            xx,yy = x+radius*cos(i*tau/8),y+radius*sin(i*tau/8)
            if elevation(block,xx,yy)>z-.01:
                return False
        if kind not in groups:
            groups[kind] = collection(title[:2]+"·"+kind,root)
        key = (kind,rng.randrange(6))
        if key not in templates:
            templates[key] = plant(*key)
        # Sparse root probes miss sloping roofs and thin walls. Check the
        # transformed branches and crown before inserting this instance.
        angle = rng.random()*tau
        if block.find_nearest((x,y,z+.5*size),.85*size)[0] is not None:
            world = Matrix.Translation((x,y,z)) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Scale(size,4)
            mesh = templates[key]
            canopy = BVHTree.FromPolygons([world@v.co for v in mesh.vertices],
                                          [tuple(f.vertices) for f in mesh.polygons])
            if canopy.overlap(block):
                return False
        o = bpy.data.objects.new(f"{kind}_{counts[kind]:04d}",templates[key])
        o.location = (x,y,z)
        o.rotation_euler.z = angle
        o.scale = (size,size,size)
        groups[kind].objects.link(o)
        counts[kind] += 1
        used[ix,iy].append((x,y,radius))
        return True

    # Split sampled shore segments at the wet/dry transition, using the actual land
    # and water surfaces. Skip internal triangulation edges and covered islands.
    def wet(x,y):
        return elevation(lake,x,y)>elevation(ground,x,y)
    if idx!=1:
        for o in waters:
            if idx==2 and o.name!="Huangcheng_water":
                continue
            vs = [o.matrix_world@v.co for v in o.data.vertices]
            edges = Counter(e for f in o.data.polygons if f.normal.z>.8 for e in f.edge_keys)
            for (i,j),freq in edges.items():
                if freq!=1:
                    continue
                a,b = vs[i],vs[j]
                length = (b-a).length
                if length<.25:
                    continue
                side = Vector((a.y-b.y,b.x-a.x,0)).normalized()
                steps = max(1,round(length/(7 if idx==3 else 13)))
                for k in range(steps):
                    c = a.lerp(b,(k+rng.random())/steps)
                    l,r = c+side*.5,c-side*.5
                    if wet(l.x,l.y)==wet(r.x,r.y):
                        continue
                    inward = -side if wet(l.x,l.y) else side
                    d = c+inward*rng.uniform(.48,1.3) if idx in (2,3) else c+inward*rng.uniform(1.4,3.1)
                    if rng.random()<.62:
                        add(rng.choice(["岸石","芦苇","芦苇"]),d.x,d.y,rng.uniform(.72,1.36))
                    d = c+inward*rng.uniform(2.6,8.2)
                    if rng.random()<.55:
                        add("垂柳",d.x,d.y,rng.uniform(*heights))

    # Clustered groves and open areas. Keep the imperial axis and the lake beds clear.
    xmin,xmax,ymin,ymax = area
    placed = 0
    for _ in range(budget*2):
        if placed>=budget:
            break
        x,y = rng.uniform(xmin,xmax),rng.uniform(ymin,ymax)
        if idx==2 and rng.random()<.55:
            x,y = rng.uniform(-287,287),rng.uniform(630,1300)
        if idx==3 and rng.random()<.28:
            x,y = rng.choice([(-590,-65),(95,350),(-819,647),(281,746)])
            x,y = x+rng.gauss(0,122),y+rng.gauss(0,89)
        if idx==9 and abs(y)<450 and abs(x)<350:
            continue
        if elevation(ground,x,y)<-.1 or wet(x,y):
            continue
        kind = "松柏" if rng.random()<pine_share else "乔木"
        extent = 4 if idx==1 else rng.uniform(12,38)
        for _ in range(rng.randint(4,13)):
            if placed>=budget:
                break
            px,py = x+rng.gauss(0,extent),y+rng.gauss(0,extent)
            if xmin<px<xmax and ymin<py<ymax:
                placed += int(add(kind,px,py,rng.uniform(*heights)))
    if idx==3:
        counts["铺地区"] = pave(root,ground,lake,block)
        dest = collection("03·殿堂槅扇与额枋",root)
        for o in list(scene.objects):
            if o.type=="MESH" and o.name.startswith("YMY_"):
                counts["立面开间"] += facade(o,dest,block)
        counts["立面对象"] = len(dest.objects)
    if idx==2:
        # The city uses the same palace master as the independent palace edition.
        linked = bpy.data.collections["宫城母版"].library
        linked.filepath = bpy.path.relpath(str(OUT/(SITES[0][0]+".blend")))
    scene["整体建模来源"] = source.relative_to(ROOT).as_posix()
    scene["整体建模增量"] = dict(counts)
    bpy.context.view_layer.update()
    for area_ui in bpy.context.screen.areas:
        if area_ui.type=='VIEW_3D':
            view = area_ui.spaces.active
            view.clip_end = 40000
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_distance = .9*max(xmax-xmin,ymax-ymin) if idx!=1 else 950
            view.region_3d.view_location = (0,0,0)
            view.region_3d.view_perspective = 'PERSP'
    target = OUT / (title+".blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
    print("BUILT",title,dict(counts),target.stat().st_size,flush=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    selected = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for site in SITES:
        if not selected or site[0][:2] in selected:
            build(site)

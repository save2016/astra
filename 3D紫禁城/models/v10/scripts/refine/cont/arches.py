import bpy, bmesh, math
from mathutils import Vector

path='/workspace/Qing_Imperial_Palace/gardens/qingyiyuan/qingyiyuan_refined.blend'
bpy.ops.wm.open_mainfile(filepath=path)

if bpy.data.objects.get('Qingyiyuan_bridge_arches'):
    print('ALREADY')
else:
    # piers
    o=bpy.data.objects['Qingyiyuan_dark_stone']
    bm=bmesh.new(); bm.from_mesh(o.data)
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
    piers=[]
    for comp in comps:
        vs=set(v for f in comp for v in f.verts)
        ws=[o.matrix_world@v.co for v in vs]
        cx=sum(v.x for v in ws)/len(ws); cy=sum(v.y for v in ws)/len(ws)
        if not (120<cx<460 and -580<cy<-500): continue
        xs=[v.x for v in ws]; ys=[v.y for v in ws]; zs=[v.z for v in ws]
        piers.append(dict(cx=cx, cy=cy, x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys), ztop=max(zs)))
    piers.sort(key=lambda p:p['cx'])
    bm.free()
    print('piers', len(piers))

    marble=bpy.data.materials['WhiteMarble']
    me=bpy.data.meshes.new('Qingyiyuan_bridge_arches')
    out=bmesh.new()

    def add_box(corners):
        vs=[out.verts.new(c) for c in corners]
        # corners: 0-3 bottom loop, 4-7 top loop
        faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
        for f in faces:
            try:
                out.faces.new([vs[i] for i in f])
            except ValueError:
                pass

    SEG=10
    made=0
    for a,b in zip(piers, piers[1:]):
        d=Vector((b['cx']-a['cx'], b['cy']-a['cy'], 0))
        L=d.length
        u=d/L
        n=Vector((-u.y, u.x, 0))
        # gap between facing pier faces along u
        half_a=((a['x1']-a['x0'])/2)  # approx, pier axis aligned? use projected half width
        # pier boxes are axis aligned; project extents onto u
        def half_along(p):
            hx=(p['x1']-p['x0'])/2; hy=(p['y1']-p['y0'])/2
            return abs(u.x)*hx + abs(u.y)*hy
        def half_across(p):
            hx=(p['x1']-p['x0'])/2; hy=(p['y1']-p['y0'])/2
            return abs(n.x)*hx + abs(n.y)*hy
        start=Vector((a['cx'], a['cy'], 0)) + u*half_along(a)
        end=Vector((b['cx'], b['cy'], 0)) - u*half_along(b)
        span=(end-start).length
        R=span/2
        mid=(start+end)/2
        spring=min(a['ztop'], b['ztop'])
        # arch crown stays below the lower deck underside: spring is pier top which is just under deck
        # so a semicircle rising from spring would go into the deck. Instead use a shallow arch:
        # the opening is below the pier tops. Build arch ring BELOW the spring line, hanging down.
        # Semicircle downward? That would look like inverted arch.
        # Better: lower the springing so the arch rises to just under the deck.
        rise=min(R*0.95, max(1.2, spring-1.6))
        spring_z=spring - rise
        thick=0.55
        width=min(half_across(a), half_across(b))*2 - 0.3
        # segments
        for i in range(SEG):
            t0=math.pi*i/SEG
            t1=math.pi*(i+1)/SEG
            def pt(t, rr, zz_off=0):
                # t from pi (left) to 0 (right): use pi - t so i=0 is left
                ang=math.pi - t
                along=math.cos(ang)*rr
                z=spring_z + math.sin(ang)*rise*(rr/R) + zz_off
                p=mid + u*along
                return p, z
            # outer radius R, inner R-thick, but vertical scale rise/R
            pts=[]
            for rr in (R+0.15, max(0.3, R-thick)):
                for t in (t0, t1):
                    p,z=pt(t, rr)
                    pts.append((p,z,rr))
            # build quad strip across width for outer and inner, plus sides
            def corner(p, z, side):
                q=p + n*side
                return Vector((q.x, q.y, z))
            hw=width/2 + 0.15
            # 8 corners: outer start, outer end, inner end, inner start, both sides
            (p_os,z_os,_)=pts[0]
            (p_oe,z_oe,_)=pts[1]
            (p_ie,z_ie,_)=pts[3]
            (p_is,z_is,_)=pts[2]
            ring=[(p_os,z_os),(p_oe,z_oe),(p_ie,z_ie),(p_is,z_is)]
            bottom=[corner(p,z,-hw) for p,z in ring]
            top=[corner(p,z,hw) for p,z in ring]
            add_box(bottom+top)
        made+=1
    out.normal_update()
    out.to_mesh(me); out.free()
    me.materials.append(marble)
    obj=bpy.data.objects.new('Qingyiyuan_bridge_arches', me)
    # put in same collection as marble
    coll=bpy.data.objects['Qingyiyuan_marble'].users_collection[0]
    coll.objects.link(obj)
    print('ARCHES', made, 'verts', len(me.vertices), 'coll', coll.name)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    import os
    print('SAVED', os.path.getsize(path))

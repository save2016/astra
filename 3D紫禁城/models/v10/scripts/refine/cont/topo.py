import bpy, bmesh
from mathutils import Vector
w=bpy.data.objects['Huangcheng_water']
bm=bmesh.new(); bm.from_mesh(w.data)
print('verts', len(bm.verts), 'edges', len(bm.edges), 'faces', len(bm.faces))
print('nonmanifold edges', sum(1 for e in bm.edges if not e.is_manifold), 'boundary', sum(1 for e in bm.edges if e.is_boundary), 'wire', sum(1 for e in bm.edges if e.is_wire))
# duplicate verts
from collections import Counter
c=Counter(tuple(round(x,3) for x in v.co) for v in bm.verts)
print('dup vert positions', sum(v-1 for v in c.values() if v>1))
# loose?
for f in bm.faces:
    if f.normal.z>0.7:
        print('top face', f.index, 'verts', len(f.verts), 'z', round(f.verts[0].co.z,3))
        # check planarity
        zs=set(round(v.co.z,4) for v in f.verts); print('   zs', zs)
# list all faces with z range
for f in bm.faces:
    zs=[v.co.z for v in f.verts]
    if f.normal.z>0.7 and max(zs)<0.3:
        print('low up face', f.index, round(min(zs),3), round(max(zs),3), len(f.verts))
bm.free()
# objects with faces inside lake volumes: check all objects including hutong? hutongs none.
# Check Huangcheng_marble faces near water
for name in ['Huangcheng_marble','Huangcheng_dark_stone','Huangcheng_hill','Huangcheng_lawn','SurroundGround_outer_ground','OuterDefenses_outer_ground','Huangcheng_bark']:
    o=bpy.data.objects[name]
    me=o.data
    cnt=0; zs=Counter()
    for p in me.polygons:
        cc=o.matrix_world@p.center
        if -1340<cc.x<-560 and -790<cc.y<1610:
            cnt+=1
            nz=(o.matrix_world.to_3x3()@p.normal).z
            zs[(round(cc.z,2), 'up' if nz>0.7 else 'down' if nz<-0.7 else 'side')]+=1
    print(name, 'faces in lake xy', cnt, zs.most_common(12))

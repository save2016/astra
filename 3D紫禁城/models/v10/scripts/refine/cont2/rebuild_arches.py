import bpy, bmesh, os, sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
save = args and args[0]=='save'
src='/workspace/Qing_Imperial_Palace/gardens/qingyiyuan/qingyiyuan_refined.blend'
bpy.ops.wm.open_mainfile(filepath=src)
o=bpy.data.objects['Qingyiyuan_bridge_arches']
me=o.data
parent=list(range(len(me.vertices)))
def find(a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]]
        a=parent[a]
    return a
for e in me.edges:
    ra,rb=find(e.vertices[0]), find(e.vertices[1])
    if ra!=rb: parent[rb]=ra
comps={}
for i,v in enumerate(me.vertices):
    comps.setdefault(find(i), []).append(i)
# faces per component
comp_faces={}
for p in me.polygons:
    comp_faces.setdefault(find(p.vertices[0]), []).append(p)
groups=[]
for root, idxs in comps.items():
    vs=[me.vertices[i].co.copy() for i in idxs]
    cx=sum(v.x for v in vs)/len(vs)
    groups.append((cx, root, idxs))
groups.sort()
arches=[]
cur=[groups[0]]
for g in groups[1:]:
    if g[0]-cur[-1][0] > 2.2:
        arches.append(cur); cur=[g]
    else:
        cur.append(g)
arches.append(cur)
print('source arches', len(arches))

def arch_center(arch):
    xs=[]
    ys=[]
    for cx, root, idxs in arch:
        xs.append(cx)
        ys += [me.vertices[i].co.y for i in idxs]
    return sum(xs)/len(xs), sum(ys)/len(ys)

centers=[arch_center(a) for a in arches]
x0,y0=centers[0]
x1,y1=centers[-1]
N=17
targets=[]
for i in range(N):
    t=i/(N-1)
    targets.append((x0+(x1-x0)*t, y0+(y1-y0)*t))
old_span=(x1-x0)/(len(arches)-1)
new_span=(x1-x0)/(N-1)
sx=new_span/old_span
print('scale x', round(sx,3), 'old spacing', round(old_span,2), 'new spacing', round(new_span,2))

bm=bmesh.new()
for tx,ty in targets:
    # nearest source arch
    j=min(range(len(centers)), key=lambda k: abs(centers[k][0]-tx))
    scx, scy=centers[j]
    for cx, root, idxs in arches[j]:
        vmap={}
        for i in idxs:
            co=me.vertices[i].co
            nx=tx + (co.x-scx)*sx
            ny=ty + (co.y-scy)
            vmap[i]=bm.verts.new((nx, ny, co.z))
        for p in comp_faces.get(root, []):
            try:
                bm.faces.new([vmap[vi] for vi in p.vertices])
            except ValueError:
                pass
bm.normal_update()
newme=bpy.data.meshes.new('Qingyiyuan_bridge_arches_17')
bm.to_mesh(newme)
bm.free()
newme.materials.append(me.materials[0])
old=o.data
o.data=newme
print('new verts', len(newme.vertices), 'polys', len(newme.polygons))

sc=bpy.context.scene
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
outdir='/workspace/Qing_Imperial_Palace/refine/cont2/archtest'
os.makedirs(outdir, exist_ok=True)
for name in ['Cam_QY_03_Lake_Bridge','Cam_QY_01_Aerial']:
    sc.camera=bpy.data.objects[name]
    sc.render.filepath=os.path.join(outdir, name+'.png')
    bpy.ops.render.render(write_still=True)
    print('WROTE', name)
if save:
    bpy.ops.wm.save_mainfile(filepath=src)
    print('SAVED')

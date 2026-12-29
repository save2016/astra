import bpy, math, collections
hs=[o for o in bpy.data.objects if o.name.startswith('Hutong')]
print('hutongs', len(hs))
meshes=collections.Counter(o.data.name for o in hs)
print('distinct meshes', len(meshes), meshes.most_common(12))
rots=collections.Counter(round(math.degrees(o.rotation_euler[2]),1) for o in hs)
print('rot z distinct', len(rots), rots.most_common(10))
sc=collections.Counter((round(o.scale[0],2), round(o.scale[1],2), round(o.scale[2],2)) for o in hs)
print('scale distinct', len(sc), sc.most_common(5))
# positions grid?
xs=sorted(set(round(o.location.x,1) for o in hs)); ys=sorted(set(round(o.location.y,1) for o in hs))
print('distinct x', len(xs), 'distinct y', len(ys))
import itertools
dx=collections.Counter(round(b-a,1) for a,b in zip(xs,xs[1:]))
dy=collections.Counter(round(b-a,1) for a,b in zip(ys,ys[1:]))
print('dx', dx.most_common(6)); print('dy', dy.most_common(6))
# material usage per object
mc=collections.Counter()
for o in hs:
    mc[tuple(s.material.name if s.material else '' for s in o.material_slots)]+=1
print('slot combos', len(mc))
for k,v in mc.most_common(8): print('  ', v, k)
# mesh material indices
mm=collections.Counter()
for mname in meshes:
    me=bpy.data.meshes[mname]
    mm[tuple(sorted(set(p.material_index for p in me.polygons)))]+=1
print('mesh mat index sets', mm.most_common(10))

import bpy, statistics
from mathutils import Vector
deps = bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
def hits(x,y):
    origin=Vector((x,y,600.0)); names=[]
    for i in range(12):
        hit, loc, nrm, idx, obj, mat = sc.ray_cast(deps, origin, Vector((0,0,-1)), distance=1200)
        if not hit: break
        names.append(obj.name)
        origin = loc + Vector((0,0,-0.05))
    return names
bad=[]
sizes=[]
n=0
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith('V9'):
        continue
    n+=1
    p=o.matrix_world.translation
    sizes.append(max(o.dimensions.x,o.dimensions.y))
    hs=hits(p.x,p.y)
    # ground under itself
    under=[h for h in hs if not h.startswith('V9') and not h.startswith(('V4_','V5_','V6_','V7','V8'))]
    water = 'Qingyiyuan_water' in hs and (not under or under[0]=='Qingyiyuan_water')
    # check footprint corners for water on top
    r = max(o.dimensions.x,o.dimensions.y)*0.45
    over=False
    for dx,dy in ((r,0),(-r,0),(0,r),(0,-r),(r*0.7,r*0.7),(-r*0.7,-r*0.7),(r*0.7,-r*0.7),(-r*0.7,r*0.7)):
        hh=hits(p.x+dx,p.y+dy)
        if hh and hh[0]=='Qingyiyuan_water':
            over=True
    lab = -68.6 <= p.x <= -51.2 and 45.3 <= p.y <= 53.7
    if water or over or lab:
        bad.append((o.name, round(p.x,1), round(p.y,1), 'water' if water else '', 'over' if over else '', 'label' if lab else '', under[:2]))
print('count', n, 'median width', round(statistics.median(sizes),2), 'min', round(min(sizes),2), 'max', round(max(sizes),2))
fl=[max(o.dimensions.x,o.dimensions.y) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V9') and '_FL' in o.name]
print('FL', len(fl), round(statistics.median(fl),2))
print('bad', len(bad))
for b in bad[:40]:
    print(b)
for o in bpy.data.objects:
    if o.type=='CAMERA':
        print(o.name, 'clip', o.data.clip_start)
m=bpy.data.materials.get('ImperialWater')
if m and m.use_nodes:
    for nd in m.node_tree.nodes:
        if nd.type=='BSDF_PRINCIPLED':
            print('water rough', nd.inputs['Roughness'].default_value)

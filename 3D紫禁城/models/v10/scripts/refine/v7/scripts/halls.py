
import bpy
for o in bpy.data.objects:
    if o.type=='MESH' and o.name in ('Qingyiyuan_yellow_tile','Qingyiyuan_red_wood','Qingyiyuan_marble'):
        pass
# sample yellow tile islands near front halls
import bmesh, sys
sys.path.insert(0,'/workspace/Qing_Imperial_Palace/refine/v5/scripts')
import v5_lakes
o=bpy.data.objects['Qingyiyuan_yellow_tile']
bm=bmesh.new(); bm.from_mesh(o.data)
for iv in v5_lakes._extract_islands(bm):
    pts=[o.matrix_world @ v.co for v in iv]
    xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
    if max(ys)>110 and min(ys)<280 and max(xs)>-160 and min(xs)<160 and len(iv)>20:
        print(f"tile y=[{min(ys):.0f},{max(ys):.0f}] x=[{min(xs):.0f},{max(xs):.0f}] z=[{min(zs):.1f},{max(zs):.1f}] n={len(iv)}")
bm.free()

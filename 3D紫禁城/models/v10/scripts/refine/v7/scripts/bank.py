
import bpy, bmesh, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes
o = bpy.data.objects["Qingyiyuan_dark_stone"]
bm = bmesh.new(); bm.from_mesh(o.data)
isls = v5_lakes._extract_islands(bm)
for iv in isls:
    cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
    if rx > 300 and ry > 300:
        zs = sorted(set(round(v.co.z,3) for v in iv))
        print("zs", zs, "n", len(iv))
        for zz in zs:
            pts = [(v.co.x, v.co.y) for v in iv if abs(v.co.z-zz)<0.01]
            print(" z", zz, "count", len(pts))
bm.free()
# materials
for m in bpy.data.materials:
    if "Water" in m.name or "water" in m.name:
        print("MAT", m.name, "rough", [ (n.name, getattr(n.inputs.get('Roughness'), 'default_value', None)) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'] if m.use_nodes else m.roughness)
print("engine", bpy.context.scene.render.engine)


import bpy, sys, bmesh
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
m = bpy.data.materials["GildedGold"]
print("nodes", m.use_nodes)
if m.use_nodes:
    for n in m.node_tree.nodes:
        print(" node", n.type, n.name)
        if n.type == 'BSDF_PRINCIPLED':
            for inp in n.inputs:
                if not inp.is_linked and hasattr(inp, "default_value"):
                    try:
                        print("   ", inp.name, tuple(inp.default_value) if hasattr(inp.default_value, "__len__") else inp.default_value)
                    except Exception as e:
                        pass
        if n.type == 'EMISSION':
            print("   emission", tuple(n.inputs[0].default_value), n.inputs[1].default_value)
meshes, total = tower2.build()
g = meshes["gold"]
bm = bmesh.new(); bm.from_mesh(g)
bm.faces.ensure_lookup_table()
for fi in (138, 149):
    f = bm.faces[fi]
    print("face", fi, "n", tuple(round(c,2) for c in f.normal), [tuple(round(c,2) for c in v.co) for v in f.verts])
# gold faces near center top
print("--- gold faces with |x|<1.2 and |y|<1.2 and z>10")
for f in bm.faces:
    c = f.calc_center_median()
    if abs(c.x) < 1.3 and abs(c.y) < 1.3 and c.z > 10:
        print(f.index, tuple(round(v,2) for v in c), tuple(round(v,2) for v in f.normal), len(f.verts))

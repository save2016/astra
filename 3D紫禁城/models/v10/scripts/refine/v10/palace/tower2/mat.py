
import bpy
for name in ("YellowGlazedTile","YellowRidge","GildedGold"):
    m = bpy.data.materials.get(name)
    if not m or not m.use_nodes: continue
    print("MAT", name)
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            for k in ("Base Color","Metallic","Roughness","Specular IOR Level","Coat Weight"):
                inp=n.inputs.get(k)
                if inp:
                    v=inp.default_value
                    print(" ", k, tuple(round(x,3) for x in v) if hasattr(v,"__len__") else round(v,3), "linked", inp.is_linked)
s=bpy.context.scene
print("engine", s.render.engine)
ee=s.eevee
for attr in ("use_raytracing","ray_tracing_method"):
    if hasattr(ee, attr):
        print(attr, getattr(ee, attr))

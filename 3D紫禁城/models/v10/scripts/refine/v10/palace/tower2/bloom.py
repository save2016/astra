
import bpy
s=bpy.context.scene
print("compositor", s.use_nodes)
if s.use_nodes and s.node_tree:
    for n in s.node_tree.nodes:
        print(" node", n.type, n.name)
ee=s.eevee
for attr in dir(ee):
    if any(k in attr.lower() for k in ("bloom","ray","shadow","fast","clamp")):
        try:
            print(attr, getattr(ee, attr))
        except Exception:
            pass
print("view transform", s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure)

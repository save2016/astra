
import bpy
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
sc=bpy.context.scene
print("engine", sc.render.engine, "view", sc.view_settings.view_transform, sc.view_settings.look, "exp", sc.view_settings.exposure, "gamma", sc.view_settings.gamma)
print("world", sc.world.name if sc.world else None)
if sc.world and sc.world.use_nodes:
    for n in sc.world.node_tree.nodes:
        print(" WNODE", n.type, getattr(n, "color", None))
        if n.type=="BACKGROUND":
            print("  bg", tuple(n.inputs[0].default_value), n.inputs[1].default_value)
print("mist", sc.world.mist_settings.use_mist if sc.world else None)
for o in bpy.data.objects:
    if o.type=="LIGHT":
        print("LIGHT", o.name, o.data.type, o.data.energy, tuple(round(c,3) for c in o.data.color))
for name in ["HutongGreyRoof","HutongGreyWall","StreetEarth","OuterGround","ImperialWater"]:
    m=bpy.data.materials.get(name)
    if not m: 
        print("missing", name); continue
    for n in m.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            print(name, "base", tuple(round(c,3) for c in n.inputs["Base Color"].default_value), "linked", n.inputs["Base Color"].is_linked, "rough", round(n.inputs["Roughness"].default_value,2))
# ground objects
from collections import Counter
c=Counter()
for o in bpy.data.objects:
    if o.type=="MESH" and o.data==bpy.data.meshes.get("HutongCourtyard"):
        c["hutong"]+=1
print(c)


import bpy, sys
from collections import Counter
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
print("FILE", path)
print("ENGINE", bpy.context.scene.render.engine, "samples", bpy.context.scene.eevee.taa_render_samples, "rt", bpy.context.scene.eevee.use_raytracing, "shadows", bpy.context.scene.eevee.use_shadows)
print("VIEW", bpy.context.scene.view_settings.view_transform, bpy.context.scene.view_settings.look, bpy.context.scene.view_settings.exposure)
print("OBJECTS", len(bpy.data.objects), "MESHES", len(bpy.data.meshes))
mats = []
for m in bpy.data.materials:
    used = sum(1 for o in bpy.data.objects if o.type=='MESH' and m.name in [s.material.name if s.material else '' for s in o.material_slots])
    if "ater" in m.name or "Water" in m.name or used:
        pass
    nodes = []
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bc = n.inputs["Base Color"]
                linked = bc.is_linked
                nodes.append(f"principled base_linked={linked} color={tuple(round(c,3) for c in bc.default_value)} rough={round(n.inputs['Roughness'].default_value,3)} metal={round(n.inputs['Metallic'].default_value,3)} coat={round(n.inputs['Coat Weight'].default_value,3) if 'Coat Weight' in n.inputs else None}")
            else:
                nodes.append(n.type)
    if "ater" in m.name.lower() or "water" in m.name.lower() or "moat" in m.name.lower():
        print("WATERMAT", m.name, nodes)
print("--- water objects ---")
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    names = [s.material.name if s.material else "" for s in o.material_slots]
    if any("ater" in n.lower() or "water" in n.lower() for n in names) or "water" in o.name.lower() or "moat" in o.name.lower() or "lake" in o.name.lower():
        print("WOBJ", o.name, "mats", names, "verts", len(o.data.vertices), "polys", len(o.data.polygons), "loc", tuple(round(v,1) for v in o.location))
print("--- bridge-like ---")
for o in bpy.data.objects:
    n = o.name.lower()
    if "bridge" in n or "桥" in o.name or "qiao" in n:
        print("BRIDGE", o.name, o.type, tuple(round(v,1) for v in o.location))
print("--- cameras ---")
for o in bpy.data.objects:
    if o.type == "CAMERA":
        print("CAM", o.name, tuple(round(v,1) for v in o.location), "lens", o.data.lens)
print("--- collections ---")
for c in bpy.data.collections:
    print("COL", c.name, len(c.objects))


import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing.blend")
hs = [o for o in bpy.data.objects if o.name.startswith("Hutong_")]
o = hs[0]
print("HUTONG0", o.name, tuple(o.location), tuple(o.scale), o.hide_render, o.data.name, len(o.data.vertices), len(o.data.polygons))
print("MATS", [(m.name, tuple(round(c,3) for c in m.diffuse_color)) for m in o.data.materials])
zs = [v.co.z for v in o.data.vertices]
print("ZRANGE", min(zs), max(zs))
print("USERS", o.data.users)
# bounds of all hutongs
xs=[h.location.x for h in hs]; ys=[h.location.y for h in hs]
print("SPAN", min(xs), max(xs), min(ys), max(ys), len(hs))
# ground objects
for ob in bpy.data.objects:
    if "ground" in ob.name.lower() or "Ground" in ob.name:
        bb=[ob.matrix_world @ Vector(c) for c in ob.bound_box]
        print("GROUND", ob.name, "z", round(min(p.z for p in bb),2), round(max(p.z for p in bb),2), "x", round(min(p.x for p in bb)), round(max(p.x for p in bb)), "y", round(min(p.y for p in bb)), round(max(p.y for p in bb)), [m.name if m else None for m in ob.data.materials])
sc=bpy.context.scene
print("WORLD", sc.world.name if sc.world else None)
print("VIEW", sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.view_settings.gamma)
print("FOG?", getattr(sc.eevee, "use_volumetric_lights", None))
for c in bpy.data.objects:
    if c.type=="CAMERA":
        print("CAM", c.name, tuple(round(v,1) for v in c.location), "clip", c.data.clip_start, c.data.clip_end, "lens", c.data.lens)

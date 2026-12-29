
import bpy
from mathutils import Vector
s = bpy.context.scene
print("engine", s.render.engine, s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.render.film_transparent)
print("collections", [c.name for c in bpy.data.collections])
col = bpy.data.collections.get("V10_CornerTowers")
tot = 0
for o in col.objects:
    me = o.data
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    print(o.name, "users", me.users, "polys", len(me.polygons), "loc", tuple(round(v,2) for v in o.location), "rot", tuple(round(v,3) for v in o.rotation_euler), "scale", tuple(o.scale), "bb", tuple(round(v,2) for v in mn), tuple(round(v,2) for v in mx), "hide", o.hide_render)
    if o.name.startswith("V10_CornerTower_SW"): tot += len(me.polygons)
print("SW polys", tot)
for cn in ["Cam_07_CornerTower_Moat", "Cam_01_Aerial_Overview"]:
    c = bpy.data.objects[cn]
    print(cn, "loc", tuple(round(v,2) for v in c.location), "rot", tuple(round(v,3) for v in c.rotation_euler), "lens", c.data.lens, "clip", c.data.clip_start, c.data.clip_end, "type", c.data.type, "ortho", c.data.ortho_scale, "sensor", c.data.sensor_fit, c.data.sensor_width)
print("scene cam", s.camera.name if s.camera else None)
print("mats", sorted(m.name for m in bpy.data.materials))
# objects near SW corner
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    if o.name.startswith("V10_CornerTower"): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    if mn.x < -366 and mx.x > -387 and mn.y < -466 and mx.y > -487:
        print("near SW:", o.name, len(o.data.polygons), tuple(round(v,1) for v in mn), tuple(round(v,1) for v in mx), [c.name for c in o.users_collection])

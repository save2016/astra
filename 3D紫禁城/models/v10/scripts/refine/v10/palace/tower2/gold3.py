
import bpy
for o in bpy.data.collections["V10_CornerTowers"].objects:
    if "_SW_" in o.name:
        print(o.name, "mods", [(m.type, m.name) for m in o.modifiers], "scale", tuple(o.scale), "parent", o.parent.name if o.parent else None)
        print("  mats", [m.name if m else None for m in o.data.materials], "z", round(o.location.z,2))
        zs=[(o.matrix_world @ v.co).z for v in o.data.vertices]
        print("  world z", round(min(zs),2), round(max(zs),2), "users", o.data.users)
# gold material slots and any other gold near
print("collections", [c.name for c in bpy.data.collections])

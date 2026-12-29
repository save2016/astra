
import bpy, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
for o in bpy.data.collections["V10_CornerTowers"].objects:
    if "_SW_" in o.name and ("tile" in o.name or "ridge" in o.name):
        print(o.name, [(s.link, s.material.name if s.material else None) for s in o.material_slots])
# hide gold and see? already did
# print lights
for o in bpy.data.objects:
    if o.type=='LIGHT':
        print("LIGHT", o.name, o.data.type, tuple(round(v,1) for v in o.location), "energy", o.data.energy, "color", tuple(round(c,2) for c in o.data.color))

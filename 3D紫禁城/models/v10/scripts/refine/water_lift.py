
import bpy, sys
args = sys.argv[sys.argv.index("--")+1:]
src, out, lift, camname = args[0], args[1], float(args[2]), args[3]
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
sc.render.resolution_percentage = 45
sc.eevee.taa_render_samples = 8
for o in bpy.data.objects:
    if o.type=='MESH' and any(s.material and 'water' in s.material.name.lower() for s in o.material_slots):
        # move only upward? location z shifts whole object
        o.location.z += lift
        print("LIFT", o.name, lift)
sc.camera = bpy.data.objects[camname]
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)

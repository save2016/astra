
import bpy, sys, os
args=sys.argv[sys.argv.index("--")+1:]
src, outdir = args[0], args[1]
pct = int(args[2]) if len(args)>2 else 50
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
sc.render.resolution_percentage=pct
sc.render.image_settings.file_format='PNG'
cams=[o for o in bpy.data.objects if o.type=="CAMERA"]
for c in sorted(cams, key=lambda o: o.name):
    sc.camera=c
    sc.render.filepath=os.path.join(outdir, c.name + ".png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", c.name, flush=True)

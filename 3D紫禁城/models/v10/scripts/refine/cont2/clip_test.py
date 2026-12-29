import bpy, sys, os
args=sys.argv[sys.argv.index("--")+1:]
src, outdir, clip = args[0], args[1], float(args[2])
names = args[3].split(',') if len(args)>3 and args[3] else None
pct = int(args[4]) if len(args)>4 else 65
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
sc.render.resolution_percentage=pct
sc.render.image_settings.file_format='PNG'
for c in sorted([o for o in bpy.data.objects if o.type=="CAMERA"], key=lambda o: o.name):
    if names and c.name not in names: continue
    if clip>0:
        c.data.clip_start=clip
    sc.camera=c
    sc.render.filepath=os.path.join(outdir, c.name + ".png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", c.name, c.data.clip_start, flush=True)

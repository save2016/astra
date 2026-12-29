import bpy, sys
args=sys.argv[sys.argv.index('--')+1:]
src, cam, out = args[0], args[1], args[2]
pct=int(args[3]) if len(args)>3 else 65
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
sc.camera=bpy.data.objects[cam]
sc.render.resolution_percentage=pct
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
print('WROTE', out)

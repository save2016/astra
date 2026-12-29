import bpy, sys, os
args=sys.argv[sys.argv.index('--')+1:]
clip=float(args[0])
out=f'/workspace/Qing_Imperial_Palace/refine/cont/clip{args[0]}'
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend')
sc=bpy.context.scene
sc.render.resolution_percentage=65
for c in sorted([o for o in bpy.data.objects if o.type=='CAMERA'], key=lambda o:o.name):
    c.data.clip_start=clip
    sc.camera=c
    sc.render.filepath=os.path.join(out, c.name+'.png')
    bpy.ops.render.render(write_still=True)
    print('WROTE', c.name)

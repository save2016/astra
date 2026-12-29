import bpy,sys,os,time
args=sys.argv[sys.argv.index('--')+1:]
outdir=args[0]
os.makedirs(outdir,exist_ok=True)
sc=bpy.context.scene
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
for name in args[1:]:
 t=time.time()
 sc.camera=bpy.data.objects[name]
 sc.render.filepath=os.path.join(outdir,name+'.png')
 bpy.ops.render.render(write_still=True)
 print('WROTE',name,round(time.time()-t,2),flush=True)

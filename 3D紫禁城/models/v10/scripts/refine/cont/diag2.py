import bpy, sys, bmesh
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]; cam=args[1] if len(args)>1 else 'Cam_SB_01_Beijing_Aerial'
bpy.ops.wm.open_mainfile(filepath='/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend')
sc=bpy.context.scene
waters=['Huangcheng_water','OuterDefenses_water','Beijing_water','ImperialGarden_water','OuterCourt_water']
if mode.startswith('sub'):
    cuts=int(mode[3:])
    for name in waters:
        o=bpy.data.objects[name]
        bm=bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for i in range(cuts):
            bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(o.data); bm.free()
        print('SUB', name, len(o.data.polygons))
elif mode=='workbench':
    sc.render.engine='BLENDER_WORKBENCH'
elif mode=='cycles':
    sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=False
elif mode=='samples':
    sc.eevee.taa_render_samples=1
sc.camera=bpy.data.objects[cam]
sc.render.resolution_percentage=50
sc.render.filepath=f'/workspace/Qing_Imperial_Palace/refine/cont/d2_{mode}_{cam[-8:]}.png'
bpy.ops.render.render(write_still=True)
print('WROTE', mode)

import bpy, sys
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]; cam=args[1] if len(args)>1 else 'Cam_SB_01_Beijing_Aerial'
bpy.ops.wm.open_mainfile(filepath='/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend')
sc=bpy.context.scene
if mode=='hidewater':
    bpy.data.objects['Huangcheng_water'].hide_render=True
elif mode=='hidedark':
    bpy.data.objects['Huangcheng_dark_stone'].hide_render=True
elif mode=='noshadow':
    sc.eevee.use_shadows=False
elif mode=='nogi':
    sc.eevee.use_fast_gi=False
elif mode=='cycles':
    sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.device='CPU'
elif mode=='emit':
    m=bpy.data.materials.new('EmitW'); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value=(0.02,0.12,0.18,1)
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    o=bpy.data.objects['Huangcheng_water']; o.data.materials.clear(); o.data.materials.append(m)
elif mode=='tri':
    import bmesh
    o=bpy.data.objects['Huangcheng_water']
    bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if f.normal.z>0.7])
    bm.to_mesh(o.data); bm.free()
elif mode=='raise':
    o=bpy.data.objects['Huangcheng_water']
    for v in o.data.vertices:
        if v.co.z>0.4: v.co.z+=1.0
elif mode=='base':
    pass
sc.camera=bpy.data.objects[cam]
sc.render.resolution_percentage=50
sc.render.filepath=f'/workspace/Qing_Imperial_Palace/refine/cont/diag_{mode}_{cam[-8:]}.png'
bpy.ops.render.render(write_still=True)
print('WROTE', mode)

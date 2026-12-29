import bpy
for n in ['HutongGreyRoof','HutongRoof_Dark','HutongRoof_Blue','HutongRoof_Brown','HutongRoof_Mid','HutongRoof_Char','HutongGreyWall','HutongWall_Warm']:
    m=bpy.data.materials.get(n)
    if not m: print('missing', n); continue
    cols=[]
    for nd in m.node_tree.nodes:
        if nd.type=='BSDF_PRINCIPLED':
            cols.append((tuple(round(c,3) for c in nd.inputs['Base Color'].default_value), nd.inputs['Base Color'].is_linked, round(nd.inputs['Roughness'].default_value,2)))
    print(n, 'users', m.users, cols)

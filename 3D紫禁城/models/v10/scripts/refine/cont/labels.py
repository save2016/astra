import bpy
for o in bpy.data.objects:
    if o.type=='FONT' or o.type=='CAMERA':
        print(o.type, o.name, tuple(round(v,1) for v in o.location), getattr(o.data,'body',''))

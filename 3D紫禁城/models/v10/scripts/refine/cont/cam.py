import bpy
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type=='CAMERA':
        c=o.data
        print('CAM', o.name, 'loc', tuple(round(v,1) for v in o.location), 'rot', tuple(round(v,3) for v in o.rotation_euler), 'lens', c.lens, 'clip', c.clip_start, c.clip_end, 'type', c.type)
ee=sc.eevee
for a in dir(ee):
    if a.startswith('_'): continue
    try:
        v=getattr(ee,a)
    except Exception: continue
    if callable(v): continue
    print('EEVEE', a, v)
print('view', sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.display_settings.display_device)
print('world', sc.world.name if sc.world else None)
if sc.world and sc.world.use_nodes:
    for n in sc.world.node_tree.nodes:
        print('  WNODE', n.type, [ (i.name, tuple(round(x,3) for x in i.default_value) if hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if hasattr(i,'default_value')])
print('compositor', sc.use_nodes)
for o in bpy.data.objects:
    if o.type=='LIGHT':
        print('LIGHT', o.name, o.data.type, 'energy', o.data.energy, 'shadow', o.data.use_shadow, 'loc', tuple(round(v,1) for v in o.location), 'rot', tuple(round(v,2) for v in o.rotation_euler), 'angle', getattr(o.data,'angle',None))

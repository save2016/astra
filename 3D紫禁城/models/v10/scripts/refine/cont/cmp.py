import bpy, sys, collections
path=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
objs=list(bpy.data.objects)
print("FILE", path)
print("objects", len(objs), "scene_objects", len(sc.objects))
print("types", dict(collections.Counter(o.type for o in objs)))
meshes=list(bpy.data.meshes)
print("meshes", len(meshes), "verts", sum(len(m.vertices) for m in meshes), "polys", sum(len(m.polygons) for m in meshes))
print("materials", len(bpy.data.materials), "collections", len(bpy.data.collections), "images", len(bpy.data.images))
inst=[o for o in objs if o.instance_type=='COLLECTION']
print("collection_instances", len(inst))
c=collections.Counter(o.instance_collection.name if o.instance_collection else None for o in inst)
print("inst_by_coll", dict(c))
linked=[o for o in objs if o.type=='MESH' and o.data.users>1]
print("mesh_objs_sharing_data", len(linked))
lib=[o for o in objs if o.library]
print("linked_library_objs", len(lib), "libraries", [l.filepath for l in bpy.data.libraries])
# hidden
print("hide_render", sum(o.hide_render for o in objs), "hide_viewport", sum(o.hide_viewport for o in objs))
print("cameras", [o.name for o in objs if o.type=='CAMERA'], "engine", sc.render.engine, sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage)
pref=collections.Counter()
for o in objs:
    pref[o.name.split('_')[0][:14]]+=1
print("prefixes", pref.most_common(40))
# collections hierarchy
for col in bpy.data.collections:
    print("COL", col.name, len(col.objects), "users", col.users)

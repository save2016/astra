import bpy, collections
hs=[o for o in bpy.data.objects if o.name.startswith('Hutong')]
by=collections.defaultdict(list)
for o in hs:
    base=o.data.name.split('.')[0]
    by[base].append(o)
for base, objs in by.items():
    meshes=collections.Counter(o.data.name for o in objs)
    print(base, 'objs', len(objs), 'meshes', len(meshes), 'users of base mesh', bpy.data.meshes[base].users if base in bpy.data.meshes else None)
    # compare geometry hash of copies
    ref=bpy.data.meshes.get(base)
    if ref is None:
        ref=objs[0].data
    def sig(me):
        return (len(me.vertices), len(me.polygons), tuple(round(c,3) for v in me.vertices for c in v.co))
    rs=sig(ref)
    same=0; diff=0
    for o in objs:
        if sig(o.data)==rs: same+=1
        else: diff+=1
    print('   same geometry as base', same, 'different', diff)
    # object-level material overrides?
    links=collections.Counter(s.link for o in objs for s in o.material_slots)
    print('   slot links', dict(links))

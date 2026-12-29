
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
deps = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
cam = bpy.data.objects['Cam_QY_02_FrontHill']
mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.data and not o.hide_render]
trees = [(o, BVHTree.FromObject(o, deps)) for o in mesh_objs]
def top_hit(x, y):
    best = None
    for o, t in trees:
        hit = t.ray_cast(Vector((x, y, 600.0)), Vector((0, 0, -1.0)), 1000.0)
        if hit[0] is not None and (best is None or hit[0].z > best[0]):
            best = (hit[0].z, o.name)
    return best
for y in range(118, 175, 6):
    row=[]
    for x in range(-300, 301, 20):
        h = top_hit(x,y)
        c = world_to_camera_view(sc, cam, Vector((x,y, (h[0] if h else 0)+1)))
        v = 1-c.y
        name = h[1] if h else 'none'
        row.append(f"{x}:{name[:10]}@{h[0]:.1f}/v{v:.2f}" if h else f"{x}:none")
    print('y', y)
    print('  ', ' | '.join(row))

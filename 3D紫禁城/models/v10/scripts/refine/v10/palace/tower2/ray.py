
import bpy, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
meshes, total = tower2.build()
tower2.replace_towers(meshes)
s = bpy.context.scene
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
# find white pixels in close_diag
from PIL import Image
im = Image.open(tower2.OUT + "/close_diag.png").convert("RGB")
W,H = im.size
whites = [(x,y) for y in range(H) for x in range(W) if min(im.getpixel((x,y))) > 245]
print("white px", len(whites))
if whites:
    xs=[p[0] for p in whites]; ys=[p[1] for p in whites]
    print("bbox", min(xs), max(xs), min(ys), max(ys))
# ray through center of white region
cx = (min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
# camera ray
cam = c1
frame = cam.data.view_frame(scene=s)
# frame corners
tr, br, bl, tl = frame
u = (cx + 0.5) / W
v = 1 - (cy + 0.5) / H
top = tl.lerp(tr, u); bot = bl.lerp(br, u)
p = bot.lerp(top, v)
origin = cam.matrix_world.translation
direction = (cam.matrix_world.to_3x3() @ p).normalized()
o = origin.copy()
for i in range(6):
    hit, loc, nrm, idx, obj, mat = s.ray_cast(dg, o, direction)
    if not hit:
        print("no hit"); break
    print("hit", obj.name, "loc", tuple(round(c,2) for c in loc), "face", idx, "mat", obj.data.materials[obj.data.polygons[idx].material_index].name if obj.type=='MESH' and obj.data.materials else None)
    o = loc + direction*0.01

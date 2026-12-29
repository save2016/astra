
import bpy, sys
from mathutils import Vector
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v10/palace/tower2")
import tower2
from PIL import Image
meshes, total = tower2.build()
tower2.replace_towers(meshes)
s = bpy.context.scene
print("res", s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage)
c1 = tower2.make_temp_cam("Tmp_Close_Diag", (-376.5-16, -476.5-16, 30.0), (-376.5, -476.5, 21.5), lens=50.0)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
im = Image.open(tower2.OUT + "/close_diag_flatgold.png").convert("RGB")
W,H = im.size
print("img", W, H)
# crop was (520,40,740,320) resized 2x to 440x560. Find reddish pixels in lower part
reds=[]
for y in range(H):
    for x in range(W):
        r,g,b = im.getpixel((x,y))
        if r>150 and g<120 and b<120:
            reds.append((x,y))
print("red", len(reds))
if reds:
    print("bbox", min(p[0] for p in reds), max(p[0] for p in reds), min(p[1] for p in reds), max(p[1] for p in reds))
# sample a pixel in the downward triangle: lowest red pixels
low = sorted(reds, key=lambda p: -p[1])[:5]
print("lowest red", low)

def cast(cx, cy):
    frame = c1.data.view_frame(scene=s)
    tr, br, bl, tl = frame
    u = (cx + 0.5) / W
    v = 1 - (cy + 0.5) / H
    top = tl.lerp(tr, u); bot = bl.lerp(br, u)
    p = bot.lerp(top, v)
    origin = c1.matrix_world.translation.copy()
    direction = (c1.matrix_world.to_3x3() @ p).normalized()
    o = origin.copy()
    print("pixel", cx, cy, "color", im.getpixel((int(cx), int(cy))))
    for i in range(4):
        hit, loc, nrm, idx, obj, mat = s.ray_cast(dg, o, direction)
        if not hit:
            print("  no hit"); break
        mn = None
        if obj.type=='MESH' and obj.data.materials:
            mn = obj.data.materials[obj.data.polygons[idx].material_index].name
        print("  hit", obj.name, tuple(round(c,2) for c in loc), "face", idx, mn, "localz", round(loc.z-11.0,2))
        o = loc + direction*0.005

if low:
    cast(*low[0])
    cast(low[0][0], low[0][1]-8)

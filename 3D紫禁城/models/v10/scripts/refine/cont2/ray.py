import bpy, sys
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
src, camname = args[0], args[1]
pixels=[tuple(map(float,p.split(','))) for p in args[2:]]
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
cam=bpy.data.objects[camname]
dg=bpy.context.evaluated_depsgraph_get()
W,H=sc.render.resolution_x, sc.render.resolution_y
# stills are 1248x702 = 65%
sw,sh=1248,702
for px,py in pixels:
    # pixel coords in still image, origin top-left
    nx=(px+0.5)/sw
    ny=1-(py+0.5)/sh
    # camera ray
    frame=cam.data.view_frame(scene=sc)
    # interpolate frame corners
    # frame order: top-right, bottom-right, bottom-left, top-left? 
    tr, br, bl, tl = frame[0], frame[1], frame[2], frame[3]
    top=tl.lerp(tr, nx)
    bot=bl.lerp(br, nx)
    p=bot.lerp(top, ny)
    origin=cam.matrix_world.translation
    direction=(cam.matrix_world @ p - origin).normalized()
    print('PIXEL', px, py, 'origin', tuple(round(v,1) for v in origin))
    o=origin.copy()
    dist=0
    for i in range(8):
        hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, o, direction, distance=50000)
        if not hit: break
        d=(loc-origin).length
        print('  HIT', obj.name, 'dist', round(d,2), 'loc', tuple(round(v,2) for v in loc), 'face', idx, 'nor', tuple(round(v,2) for v in nor), 'mats', [s.material.name if s.material else '' for s in obj.material_slots])
        o=loc+direction*0.01

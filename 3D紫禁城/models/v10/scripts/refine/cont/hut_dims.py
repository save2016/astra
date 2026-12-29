import bpy
for n in ['Hutong_A','Hutong_B','Hutong_C','Hutong_D','Hutong_E','Hutong_F']:
    me=bpy.data.meshes[n]
    xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
    print(n, 'users', me.users, 'x', round(min(xs),1), round(max(xs),1), 'y', round(min(ys),1), round(max(ys),1), 'z', round(min(zs),1), round(max(zs),1), 'polys', len(me.polygons))

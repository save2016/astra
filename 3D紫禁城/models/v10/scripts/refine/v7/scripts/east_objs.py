
import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type!='MESH':
        continue
    cs=[o.matrix_world @ Vector(c) for c in o.bound_box]
    x0,x1=min(c.x for c in cs), max(c.x for c in cs)
    y0,y1=min(c.y for c in cs), max(c.y for c in cs)
    if x1>480 and x0<900 and y1>-560 and y0<-150:
        print(f"{o.name:40s} x=[{x0:.0f},{x1:.0f}] y=[{y0:.0f},{y1:.0f}]")

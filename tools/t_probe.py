
import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render: continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
    ext = max(max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs))
    if ext > 0.5: print("BIG", o.name, round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2), round(min(zs),2), round(max(zs),2))

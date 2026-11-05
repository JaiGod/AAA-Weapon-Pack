# w_bore.py - print the muzzle / blade-tip point of a weapon master (Blender world, metres)
# blender -b blender/<weapon>.blend -P w_bore.py -- <weapon>
import bpy, sys, json
from mathutils import Vector
W = sys.argv[sys.argv.index("--") + 1:][0]
CANDS = ["Muzzle_Brake", "Suppressor", "Barrel", "Inner_Barrel", "Emitter_Head", "Emitter_Nozzle", "Cannon_Barrel", "Launch_Tube", "Blade"]
dg = bpy.context.evaluated_depsgraph_get()
best = None
for n in CANDS:
    o = bpy.data.objects.get(n)
    if not o or o.type != 'MESH':
        continue
    oe = o.evaluated_get(dg)
    pts = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    pts = [p for p in pts if max(abs(v) for v in p) < 50]
    if not pts:
        continue
    mx = max(p.x for p in pts)
    cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
    cz = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
    if best is None or mx > best[0]:
        best = (mx, cy, cz)
print("BORE" + json.dumps({"w": W, "bore": [round(v, 5) for v in (best or (0, 0, 0))]}))

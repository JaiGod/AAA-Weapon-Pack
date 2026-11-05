# t_build.py: blender -b --factory-startup -P t_build.py -- <tower> [samples]
# Builds a tower, saves blender/towers/<tower>.blend, renders renders/towers/<tower>/hero.jpg + side.jpg
import sys, os, importlib, bpy, math
sys.path.insert(0, os.path.dirname(__file__))
import wlib
from wlib import *
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
name = argv[0]
samples = int(argv[1]) if len(argv) > 1 else 160
mod = importlib.import_module("t_" + name)
reset_scene(); M = std_mats(); mod.build(M)
os.makedirs(os.path.join(ROOT, "blender", "towers"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "towers", name + ".blend"))
root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]
mn, mx = weapon_bounds(root)
studio(getattr(mod, "THEME", "cool"), floor=True)
cy = bpy.data.objects.get("Cyclorama")
if cy: cy.location.z = mn.z + 0.5
# the studio rig was tuned for ~1 m weapons: scale it to the tower so big models aren't blown out
ext = max(mx - mn)
k = max(1.0, ext / 0.9)
ctr = (mn + mx) / 2
for o in bpy.data.collections["_STUDIO"].objects:
    if o.type == 'LIGHT':
        o.location = ctr + o.location * k
        o.data.energy *= k * k * 0.55
        o.data.size *= k
        if o.data.shape in ('RECTANGLE', 'ELLIPSE'):
            o.data.size_y *= k
render_settings((1600, 1000), samples)
out = os.path.join(ROOT, "renders", "towers", name); os.makedirs(out, exist_ok=True)
for shot, d in (("hero", getattr(mod, "HERO", (-0.75, 1, -0.38))), ("side", (0.0, 1, -0.12))):
    aim_backdrop(d)
    frame_cam(root, d, lens=60, margin=1.05, aspect=1.6)
    bpy.context.scene.render.filepath = os.path.join(out, shot + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", shot)
print("TOWER DONE", name)

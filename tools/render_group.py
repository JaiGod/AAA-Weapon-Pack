
# render_group.py - lineup (ortho, labeled, scale bar) + armory rack banner
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector, Matrix
W = [("minigun", "JK-M6 TEMPEST  |  ROTARY MINIGUN"), ("plasma_gun", "PX-3 NOVA  |  PLASMA CANNON"), ("laser_rifle", "LR-9 HELIOS  |  LASER RIFLE"),
     ("assault_rifle", "AR-7 VANGUARD  |  ASSAULT RIFLE"), ("shotgun", "SG-12 BREACHER  |  COMBAT SHOTGUN")]
reset_scene()
sc = bpy.context.scene
roots = {}
for w, _ in W:
    path = os.path.join(ROOT, "blender", w + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("WPN_") or c == "_CUTTERS"]
    for c in dst.collections:
        if c is None: continue
        sc.collection.children.link(c)
        if c.name.startswith("_CUTTERS"):
            c.hide_render = True; c.hide_viewport = True
    roots[w] = [o for o in bpy.data.objects if o.type == 'EMPTY' and o.name.startswith("WPN_") and o.name not in [r.name for r in roots.values()]][0]
bpy.context.view_layer.update()
studio('cool', floor=False)
render_settings((1800, 2200), 192)
lab = bpy.data.materials.new("M_Label"); lab.use_nodes = True
b = lab.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (0.85, 0.9, 1.0, 1); b.inputs['Emission Strength'].default_value = 2.5
b.inputs['Base Color'].default_value = (0.8, 0.85, 0.9, 1)
S["col"] = sc.collection; S["root"] = None
# ---- lineup: stack vertically, centered X
z = 0.0
info = []
for w, title in W:
    r = roots[w]
    r.location = (0, 0, 0); bpy.context.view_layer.update()
    mn, mx = weapon_bounds(r)
    h = mx.z - mn.z
    r.location = (-(mn.x + mx.x) / 2, 0, z - mx.z)
    bpy.context.view_layer.update()
    mn2, mx2 = weapon_bounds(r)
    t = text("Label_" + w, title, 0.035, (mn2.x, -0.3, mx2.z + 0.03), align='LEFT', mat=lab)
    info.append((w, mn2, mx2))
    z = mn2.z - 0.13
# scale bar 1 m
bar_z = z + 0.03
box("ScaleBar", (1.0, 0.004, 0.006), (0, -0.3, bar_z), mat=lab, bevel=0)
for i in range(11):
    box("Tick_%d" % i, (0.003, 0.004, 0.02 if i % 5 == 0 else 0.012), (-0.5 + i * 0.1, -0.3, bar_z + 0.008), mat=lab, bevel=0)
text("ScaleTxt", "1 METRE", 0.03, (0, -0.3, bar_z - 0.04), mat=lab)
allmn = Vector((min(i[1].x for i in info), 0, bar_z - 0.07)); allmx = Vector((max(i[2].x for i in info), 0, info[0][2].z + 0.10))
c = (allmn + allmx) / 2
hgt = allmx.z - allmn.z; wid = allmx.x - allmn.x
asp = 1800 / 2200
camera("Cam", (c.x, -6, c.z), (c.x, 0, c.z), 50, ortho=max(hgt * 1.04, wid * 1.08 / asp))
bpy.context.view_layer.update()
sc.render.filepath = os.path.join(ROOT, "renders", "group", "lineup.jpg")
os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
bpy.ops.render.render(write_still=True); print("RENDERED lineup")
# ---- armory rack banner: muzzles up, side by side
for o in [o for o in bpy.data.objects if o.name.startswith(("Label_", "Tick_", "ScaleBar", "ScaleTxt"))]:
    bpy.data.objects.remove(o)
order = ["shotgun", "laser_rifle", "minigun", "plasma_gun", "assault_rifle"]
x = 0.0
for w in order:
    r = roots[w]
    r.location = (0, 0, 0); r.rotation_euler = (0, math.radians(-90), 0)
    bpy.context.view_layer.update()
    mn, mx = weapon_bounds(r)
    r.location = (x - mn.x, 0, -mn.z)
    bpy.context.view_layer.update()
    mn, mx = weapon_bounds(r)
    x = mx.x + 0.10
studio('cool', floor=True)
cy = bpy.data.objects.get("Cyclorama"); cy.location.z = -0.25 + 0.5
render_settings((2560, 1080), 256)
cx = x / 2 - 0.05
camera("Cam", (cx + 0.25, -2.55, 0.42), (cx, 0, 0.47), 35)
sc.render.filepath = os.path.join(ROOT, "renders", "group", "banner.jpg")
bpy.ops.render.render(write_still=True); print("RENDERED banner")
camera("Cam", (cx - 1.6, -1.9, 0.25), (cx - 0.1, 0, 0.5), 40, dof=2.3, fstop=5.6)
render_settings((1920, 1080), 256)
sc.render.filepath = os.path.join(ROOT, "renders", "group", "armory_rack.jpg")
bpy.ops.render.render(write_still=True); print("RENDERED rack")


# render_group.py - lineup (ortho, labeled, scale bar) + armory rack banner
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector, Matrix
W = [("minigun", "JK-M6 TEMPEST  |  ROTARY MINIGUN"), ("plasma_gun", "PX-3 NOVA  |  PLASMA CANNON"), ("laser_rifle", "LR-9 HELIOS  |  LASER RIFLE"),
     ("assault_rifle", "AR-7 VANGUARD  |  ASSAULT RIFLE"), ("shotgun", "SG-12 BREACHER  |  COMBAT SHOTGUN"),
     ("sniper_rifle", "SR-338 LONGBOW  |  PRECISION RIFLE"), ("rocket_launcher", "RL-84 HAMMERFALL  |  ROCKET LAUNCHER"), ("smg", "VX-45 VIPER  |  SUBMACHINE GUN"),
     ("katana", "KT-1 RAIJIN  |  KATANA"), ("pistol", "P-9 WARDEN  |  PISTOL"), ("combat_knife", "CK-7 FANG  |  COMBAT KNIFE")]
# the OX-1 orbital cannon is a 3.4 m satellite: it gets its own renders and stays out of the handheld lineup
COLS = [["minigun", "plasma_gun", "laser_rifle", "assault_rifle", "shotgun"], ["sniper_rifle", "rocket_launcher", "smg", "katana", "pistol", "combat_knife"]]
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
# ---- lineup: two columns, stacked vertically, each column left-aligned
TITLE = dict(W)
info = []
col_x = 0.0
for col in COLS:
    z = 0.0
    wmax = 0.0
    for w in col:
        r = roots[w]
        r.location = (0, 0, 0); bpy.context.view_layer.update()
        mn, mx = weapon_bounds(r)
        r.location = (col_x - mn.x, 0, z - mx.z)
        bpy.context.view_layer.update()
        mn2, mx2 = weapon_bounds(r)
        text("Label_" + w, TITLE[w], 0.032, (mn2.x, -0.3, mx2.z + 0.03), align='LEFT', mat=lab)
        info.append((w, mn2, mx2))
        wmax = max(wmax, mx2.x - mn2.x)
        z = mn2.z - 0.13
    col_x += wmax + 0.28
# scale bar 1 m under the right column
bot = min(i[1].z for i in info)
bar_z = bot - 0.06
bx = col_x - 0.28 - 0.5
box("ScaleBar", (1.0, 0.004, 0.006), (bx, -0.3, bar_z), mat=lab, bevel=0)
for i in range(11):
    box("Tick_%d" % i, (0.003, 0.004, 0.02 if i % 5 == 0 else 0.012), (bx - 0.5 + i * 0.1, -0.3, bar_z + 0.008), mat=lab, bevel=0)
text("ScaleTxt", "1 METRE", 0.03, (bx, -0.3, bar_z - 0.04), mat=lab)
allmn = Vector((min(i[1].x for i in info), 0, bar_z - 0.07)); allmx = Vector((max(i[2].x for i in info), 0, max(i[2].z for i in info) + 0.10))
c = (allmn + allmx) / 2
hgt = allmx.z - allmn.z; wid = allmx.x - allmn.x
render_settings((2560, 1900), 192)
asp = 2560 / 1900
camera("Cam", (c.x, -6, c.z), (c.x, 0, c.z), 50, ortho=max(hgt * 1.04 * asp, wid * 1.06))
bpy.context.view_layer.update()
sc.render.filepath = os.path.join(ROOT, "renders", "group", "lineup.jpg")
os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
bpy.ops.render.render(write_still=True); print("RENDERED lineup")
# ---- armory rack banner: muzzles up, side by side
for o in [o for o in bpy.data.objects if o.name.startswith(("Label_", "Tick_", "ScaleBar", "ScaleTxt"))]:
    bpy.data.objects.remove(o)
order = ["combat_knife", "pistol", "shotgun", "laser_rifle", "smg", "minigun", "rocket_launcher", "plasma_gun", "sniper_rifle", "assault_rifle", "katana"]
for w in roots:
    if w not in order: roots[w].hide_render = True
x = 0.0
for w in order:
    r = roots[w]
    r.location = (0, 0, 0); r.rotation_euler = (0, math.radians(-90), 0)
    bpy.context.view_layer.update()
    mn, mx = weapon_bounds(r)
    r.location = (x - mn.x, 0, -mn.z)
    bpy.context.view_layer.update()
    mn, mx = weapon_bounds(r)
    x = mx.x + 0.09
x -= 0.09
for w in order:                       # centre the rack on the studio lights
    roots[w].location.x -= x / 2
bpy.context.view_layer.update()
studio('cool', floor=True)
cy = bpy.data.objects.get("Cyclorama"); cy.location.z = -0.25 + 0.5
for nm, loc in (("FillL2", (-2.2, -1.6, 1.4)), ("FillR2", (2.2, -1.6, 1.4))):
    ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = 220; ld.size = 1.2; ld.color = (1, 0.97, 0.94)
    o = bpy.data.objects.new(nm, ld); o.location = loc; o.visible_camera = False
    d = Vector((0, 0, 0.5)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.data.collections["_STUDIO"].objects.link(o)
render_settings((2560, 1080), 256)
half = x / 2 + 0.12
H = max(weapon_bounds(roots[w])[1].z for w in order)
dist = max(half / math.tan(math.radians(27.3)), (H / 2 + 0.10) / math.tan(math.radians(12.1))) * 1.02
camera("Cam", (0.10, -dist, H / 2 + 0.03), (0.0, 0, H / 2), 35)
sc.render.filepath = os.path.join(ROOT, "renders", "group", "banner.jpg")
bpy.ops.render.render(write_still=True); print("RENDERED banner")
camera("Cam", (-x / 2 - 0.9, -dist * 0.55, 0.30), (-x / 2 + 0.55, 0, H * 0.42), 40, dof=dist * 0.62, fstop=5.6)
render_settings((1920, 1080), 256)
sc.render.filepath = os.path.join(ROOT, "renders", "group", "armory_rack.jpg")
bpy.ops.render.render(write_still=True); print("RENDERED rack")


# process.py - development-stage renders: blockout / lowpoly wire / UV checker / baked game asset
import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector
exec(open(os.path.join(os.path.dirname(__file__), "render_set.py")).read().split("def main")[0], globals())
w = sys.argv[sys.argv.index("--") + 1:][0]
cfg = CFG[w]
out = os.path.join(ROOT, "renders", w)
root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]
game = bpy.data.collections["GAME_READY"]
lod0 = [o for o in game.objects if o.type == 'MESH' and "_LOD" not in o.name and not o.name.startswith("UCX_")]
mn, mx = weapon_bounds(root)
studio(cfg['theme'], floor=cfg.get('floor', True))
cy = bpy.data.objects.get("Cyclorama")
if cy: cy.location.z = mn.z - 0.10 + 0.5
render_settings((1280, 720), 128)
sc = bpy.context.scene
cam = frame_cam(root, cfg['hero'], 70, margin=cfg.get('margin', 1.02))
bpy.context.view_layer.update(); aim_backdrop(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
hp = [o for o in root.children_recursive if o.type == 'MESH']
def shot(name):
    sc.render.filepath = os.path.join(out, "%s_process_%s.jpg" % (w, name))
    bpy.ops.render.render(write_still=True); print("RENDERED", name)
# 1 blockout
game.hide_render = True
states = []
for o in hp:
    for m in o.modifiers:
        if m.type in ('BEVEL', 'WEIGHTED_NORMAL'):
            states.append((m, m.show_render)); m.show_render = False
    for p in o.data.polygons: pass
swap_materials(root, override_mat('clay'))
small = []
for o in hp:
    if o.get("decal") or max(o.dimensions) < 0.022:
        o.hide_render = True; small.append(o)
shot("1_blockout")
for o in small:
    if not o.get("decal"): o.hide_render = False
for m, s in states: m.show_render = s
# 2 high poly clay
shot("2_highpoly")
swap_materials(root, None)
for o in hp: o.hide_render = True
game.hide_render = False
for o in game.objects: o.hide_render = o not in lod0
# 3 low poly wire
mats = {o.name: [s.material for s in o.material_slots] for o in lod0}
wm = override_mat('wire')
for o in lod0:
    for s in o.material_slots: s.link = 'OBJECT'; s.material = wm
shot("3_lowpoly")
# 4 uv checker
grid = bpy.data.images.new("UVGrid", 2048, 2048); grid.generated_type = 'COLOR_GRID'
cm = bpy.data.materials.new("M_UVChecker"); cm.use_nodes = True
tn = cm.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = grid
cm.node_tree.links.new(tn.outputs['Color'], cm.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
for o in lod0:
    for s in o.material_slots: s.material = cm
shot("4_uv")
# 5 baked
for o in lod0:
    for s in o.material_slots: s.link = 'DATA'
shot("5_baked")

# 6 texture breakdown sheet
import numpy as np
NAMES = {"assault_rifle": "AR7_Vanguard", "shotgun": "SG12_Breacher", "minigun": "M6_Tempest", "laser_rifle": "LR9_Helios", "plasma_gun": "PX3_Nova",
         "pistol": "P9_Warden", "smg": "VX45_Viper", "sniper_rifle": "SR338_Longbow", "rocket_launcher": "RL84_Hammerfall",
         "combat_knife": "CK7_Fang", "katana": "KT1_Raijin", "orbital_cannon": "OX1_Zenith"}
N = NAMES[w]; TD = os.path.join(ROOT, "exports", "textures", w)
cells = []
for k in ("BaseColor.jpg", "Normal.png", "ORM.jpg", "Emissive.jpg"):
    pth = os.path.join(TD, "T_%s_%s" % (N, k))
    if not os.path.exists(pth): continue
    im = bpy.data.images.load(pth); im.scale(900, 900)
    a = np.empty(900 * 900 * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(900, 900, 4)[:, :, :3]
    bpy.data.images.remove(im)
    if k.startswith("ORM"):
        for c in range(3): cells.append(np.repeat(a[:, :, c:c + 1], 3, axis=2))
    else:
        cells.append(a)
gap = np.full((900, 12, 3), 0.02, np.float32)
row = []
for c in cells: row += [c, gap]
sheet = np.concatenate(row[:-1], 1)
h, ww, _ = sheet.shape
im = bpy.data.images.new("tsheet", ww, h)
rgba = np.ones((h, ww, 4), np.float32); rgba[:, :, :3] = sheet
im.pixels.foreach_set(rgba.ravel())
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
im.save_render(os.path.join(out, "%s_textures.jpg" % w))
print("RENDERED texture sheet", len(cells))

import json
sz = mx - mn
json.dump({"length_m": round(sz.x, 3), "width_m": round(sz.y, 3), "height_m": round(sz.z, 3)}, open(os.path.join(ROOT, "documentation", "dims_%s.json" % w), "w"))
print("STAT dims", sz)

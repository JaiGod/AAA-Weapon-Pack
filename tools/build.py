
import sys, os, bpy
sys.path.insert(0, os.path.dirname(__file__))
import wlib, importlib
names = sys.argv[sys.argv.index("--") + 1:]
MAP = {"assault_rifle": "w_rifle", "shotgun": "w_shotgun", "minigun": "w_minigun", "laser_rifle": "w_laser", "plasma_gun": "w_plasma",
       "pistol": "w_pistol", "smg": "w_smg", "sniper_rifle": "w_sniper", "rocket_launcher": "w_rocket",
       "combat_knife": "w_knife", "katana": "w_katana", "orbital_cannon": "w_orbital"}
for n in names:
    mod = importlib.import_module(MAP[n])
    wlib.reset_scene(); M = wlib.std_mats(); mod.build(M)
    dg = bpy.context.evaluated_depsgraph_get()
    bad = [o.name for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'BOOLEAN' for m in o.modifiers) and len(o.evaluated_get(dg).data.polygons) < len(o.data.polygons)]
    print("BOOLCHECK", n, bad)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(wlib.ROOT, "blender", n + ".blend"))

# w_combine.py - merge many exports/roblox/<name>/<name>.fbx into ONE fbx so Roblox Studio needs a single Import 3D
# blender -b --factory-startup -P w_combine.py -- <out_name> <name1,name2,...>
import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from wlib import ROOT

argv = sys.argv[sys.argv.index("--") + 1:]
OUTN, NAMES = argv[0], argv[1].split(",")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
got = []
for n in NAMES:
    p = os.path.join(ROOT, "exports", "roblox", n, n + ".fbx")
    if not os.path.exists(p):
        print("MISSING", n); continue
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=p, axis_forward='-Z', axis_up='Y', use_image_search=True)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if not o.name.startswith(n + "_"):
            o.name = n + "_" + o.name
    got.append((n, len(new)))
for o in bpy.data.objects:
    o.select_set(o.type == 'MESH')
out = os.path.join(ROOT, "exports", "roblox", OUTN + ".fbx")
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'MESH'}, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_ALL', global_scale=1.0, mesh_smooth_type='FACE', use_tspace=True,
                         path_mode='COPY', embed_textures=True, bake_space_transform=True, add_leaf_bones=False)
print("COMBINED", out, got, os.path.getsize(out))

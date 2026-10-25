
# preview.py  usage: blender -b file.blend -P preview.py -- out.jpg dir(x,y,z) lens res samples theme
import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
d = tuple(float(v) for v in argv[1].split(","))
lens = float(argv[2]); res = int(argv[3]); samples = int(argv[4]); theme = argv[5] if len(argv) > 5 else 'warm'
ortho = len(argv) > 6 and argv[6] == 'ortho'
root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]
mn, mx = weapon_bounds(root)
studio(theme)
cy = bpy.data.objects.get("Cyclorama")
if cy: cy.location.z = mn.z - 0.08 + 0.5
render_settings((res, int(res * 9 / 16)), samples)
frame_cam(root, d, lens, margin=1.08, ortho=ortho)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)

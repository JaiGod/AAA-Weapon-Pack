
import bpy, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
out, cols, cw = argv[0], int(argv[1]), int(argv[2])
paths = argv[3:]
cells = []
for p in paths:
    im = bpy.data.images.load(p)
    w, h = im.size
    ch = int(cw * h / w)
    im.scale(cw, ch)
    a = np.empty(cw * ch * 4, np.float32); im.pixels.foreach_get(a)
    cells.append(np.flipud(a.reshape(ch, cw, 4))[:, :, :3])
    bpy.data.images.remove(im)
H = max(c.shape[0] for c in cells)
rows = []
for i in range(0, len(cells), cols):
    row = [np.pad(c, ((0, H - c.shape[0]), (0, 0), (0, 0))) for c in cells[i:i + cols]]
    while len(row) < cols: row.append(np.zeros((H, cw, 3), np.float32))
    rows.append(np.concatenate(row, 1))
sheet = np.concatenate(rows, 0)
h, w, _ = sheet.shape
im = bpy.data.images.new("s", w, h)
rgba = np.ones((h, w, 4), np.float32); rgba[:, :, :3] = sheet
im.pixels.foreach_set(np.flipud(rgba).ravel())
bpy.context.scene.render.image_settings.file_format = 'JPEG'
bpy.context.scene.render.image_settings.quality = 80
im.save_render(out)

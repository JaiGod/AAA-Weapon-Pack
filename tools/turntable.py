
# turntable.py - 24-frame turntable -> GIF (pure python LZW) + contact sheet
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector, Matrix, Euler

def kmeans_palette(px, k=256, iters=12):
    rng = np.random.default_rng(1)
    pal = px[rng.choice(len(px), k, replace=False)].astype(np.float32)
    x = px.astype(np.float32); xx = (x * x).sum(1, keepdims=True)
    for _ in range(iters):
        d = xx - 2 * x @ pal.T + (pal * pal).sum(1)[None, :]
        idx = d.argmin(1)
        for j in range(k):
            m = idx == j
            if m.any(): pal[j] = x[m].mean(0)
    return pal

def quantize(img, pal):
    x = img.reshape(-1, 3).astype(np.float32)
    out = np.empty(len(x), np.uint8)
    pp = (pal * pal).sum(1)[None, :]
    for i in range(0, len(x), 65536):
        c = x[i:i + 65536]
        out[i:i + 65536] = (-2 * c @ pal.T + pp).argmin(1)
    return out

def lzw(data, mcs=8):
    clear = 1 << mcs; eoi = clear + 1
    size = mcs + 1; nxt = eoi + 1
    d = {}
    buf = 0; nb = 0; out = bytearray()
    def emit(code):
        nonlocal buf, nb
        buf |= code << nb; nb += size
        while nb >= 8:
            out.append(buf & 255); buf >>= 8; nb -= 8
    emit(clear)
    w = data[0]
    for c in data[1:]:
        key = (w << 8) | c
        v = d.get(key)
        if v is not None:
            w = v; continue
        emit(w)
        if nxt < 4096:
            d[key] = nxt; nxt += 1
            if nxt > (1 << size) and size < 12: size += 1
        else:
            emit(clear); d = {}; size = mcs + 1; nxt = eoi + 1
        w = c
    emit(w); emit(eoi)
    if nb > 0: out.append(buf & 255)
    return bytes(out)

def write_gif(path, frames, delay=8):
    h, w, _ = frames[0].shape
    sample = np.concatenate([f.reshape(-1, 3)[::61] for f in frames])
    pal = kmeans_palette(sample)
    palb = np.clip(pal, 0, 255).astype(np.uint8).tobytes()
    import struct
    o = bytearray(b'GIF89a' + struct.pack('<HHBBB', w, h, 0xF7, 0, 0) + palb)
    o += b'\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00'
    for f in frames:
        idx = quantize(f, pal)
        o += b'\x21\xF9\x04\x04' + struct.pack('<H', delay) + b'\x00\x00'
        o += b'\x2C' + struct.pack('<HHHHB', 0, 0, w, h, 0) + b'\x08'
        data = lzw(idx.tobytes())
        for i in range(0, len(data), 255):
            ch = data[i:i + 255]; o += bytes([len(ch)]) + ch
        o += b'\x00'
    o += b'\x3B'
    open(path, 'wb').write(bytes(o))

def load_rgb(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return (np.flipud(a.reshape(h, w, 4))[:, :, :3] * 255 + 0.5).astype(np.uint8)

def save_rgb(path, arr, quality=92):
    h, w, _ = arr.shape
    im = bpy.data.images.new("sheet", w, h, alpha=False)
    rgba = np.ones((h, w, 4), np.float32); rgba[:, :, :3] = arr / 255.0
    im.pixels.foreach_set(np.flipud(rgba).ravel())
    im.filepath_raw = path; im.file_format = 'JPEG'
    bpy.context.scene.render.image_settings.quality = quality
    im.save_render(path)
    bpy.data.images.remove(im)

THEME = {"assault_rifle": 'warm', "shotgun": 'warm', "minigun": 'cool', "laser_rifle": 'cool', "plasma_gun": 'violet',
         "pistol": 'warm', "smg": 'cool', "sniper_rifle": 'warm', "rocket_launcher": 'warm', "combat_knife": 'cool', "katana": 'warm', "orbital_cannon": 'violet'}
def main():
    w = sys.argv[sys.argv.index("--") + 1:][0]
    out = os.path.join(ROOT, "renders", w, "turntable"); os.makedirs(out, exist_ok=True)
    root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]
    mn, mx = weapon_bounds(root)
    c = (mn + mx) / 2
    studio(THEME[w], floor=(w != 'orbital_cannon'))
    cy = bpy.data.objects.get("Cyclorama")
    if cy: cy.location.z = mn.z - 0.10 + 0.5 - c.z
    render_settings((520, 292), 40, fmt='PNG')
    r = max((mx - mn).length / 2, 0.3) * (0.8 if w == 'orbital_cannon' else 1.0)
    cam = camera("Cam", (0, -r * 2.9, r * 0.75), (0, 0, 0), 50)
    N = 24
    frames = []
    for i in range(N):
        a = 2 * math.pi * i / N
        R = Matrix.Rotation(a, 4, 'Z')
        root.matrix_world = Matrix.Translation(-(R @ c)) @ R
        bpy.context.view_layer.update()
        p = os.path.join(out, "frame_%02d.png" % i)
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        frames.append(load_rgb(p))
    write_gif(os.path.join(ROOT, "renders", w, w + "_turntable.gif"), frames, delay=9)
    sheet = np.concatenate([np.concatenate(frames[k * 6:(k + 1) * 6:2], axis=1) for k in range(2)], axis=0)
    sheet = np.concatenate([np.concatenate([frames[j] for j in range(0, 12, 3)], axis=1), np.concatenate([frames[j] for j in range(12, 24, 3)], axis=1)], axis=0)
    save_rgb(os.path.join(ROOT, "renders", w, w + "_turntable_sheet.jpg"), sheet)
    print("RENDERED turntable", w)
main()

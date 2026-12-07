"""
PULSAR MK-IX Energy Rifle - procedural hard-surface build script
JaKing Studios  |  Blender 5.x (run:  blender -b -P build_rifle.py   or   python build_rifle.py with bpy)

Builds every modular part, materials, animation and the hologram, then saves
PULSAR_MK9_EnergyRifle.blend next to the repo root.
Axes: +X = muzzle, +Y = left side of the weapon, +Z = up.  Units: metres.
"""
import bpy, bmesh, os, sys
from math import radians as rad, pi, sin, cos
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("JK_ROOT") or os.path.join(os.path.dirname(HERE), "pulsar-mk9")
SKINS = {   # colourways: armour, frame, accent metal, glow, hot core
    "arctic":  dict(ceramic=(0.84, 0.86, 0.88), graphite=(0.040, 0.044, 0.052), alu=(0.72, 0.74, 0.77), glow=(0.0, 0.42, 1.0), core=(0.22, 0.72, 1.0)),
    "crimson": dict(ceramic=(0.022, 0.022, 0.026), graphite=(0.090, 0.092, 0.100), alu=(0.50, 0.51, 0.53), glow=(1.0, 0.045, 0.02), core=(1.0, 0.30, 0.12)),
    "desert":  dict(ceramic=(0.52, 0.39, 0.23), graphite=(0.060, 0.052, 0.042), alu=(0.62, 0.58, 0.50), glow=(1.0, 0.36, 0.02), core=(1.0, 0.62, 0.18)),
    "toxic":   dict(ceramic=(0.115, 0.165, 0.075), graphite=(0.030, 0.034, 0.030), alu=(0.55, 0.58, 0.52), glow=(0.22, 1.0, 0.03), core=(0.60, 1.0, 0.25)),
    "royal":   dict(ceramic=(0.17, 0.035, 0.36), graphite=(0.035, 0.030, 0.050), alu=(0.90, 0.63, 0.22), glow=(1.0, 0.06, 0.62), core=(1.0, 0.45, 0.85)),
    "christmas": dict(ceramic=(0.50, 0.015, 0.025), graphite=(0.015, 0.13, 0.045), alu=(0.95, 0.70, 0.25), glow=(1.0, 0.72, 0.30), core=(1.0, 0.90, 0.60)),
    "halloween": dict(ceramic=(0.85, 0.24, 0.008), graphite=(0.020, 0.018, 0.026), alu=(0.30, 0.13, 0.46), glow=(0.50, 0.06, 1.0), core=(0.50, 1.0, 0.10)),
    "solar":   dict(ceramic=(0.80, 0.21, 0.025), graphite=(0.030, 0.045, 0.075), alu=(0.75, 0.77, 0.80), glow=(0.0, 0.85, 0.75), core=(0.40, 1.0, 0.90)),
}
SKIN = os.environ.get("JK_SKIN") or "arctic"
SK = SKINS[SKIN]
SFX = "" if SKIN == "arctic" else "_" + SKIN.capitalize()
BLEND = os.path.join(ROOT, "blender", "PULSAR_MK9_EnergyRifle%s.blend" % SFX)
HOLO_PNG = os.path.join(ROOT, "textures", "T_Pulsar_MK9_HoloAmmo%s.png" % SFX)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.frame_start, scene.frame_end = 1, 120
scene.render.fps = 30

# ----------------------------------------------------------------------------
# collections (one per assembly, so the weapon stays modular)
# ----------------------------------------------------------------------------
root = bpy.data.collections.new("PULSAR_MK9")
scene.collection.children.link(root)
COL = {}
for n in ["01_Receiver", "02_ArmorPlates", "03_SkeletalFrame", "04_Emitter", "05_EnergyCore",
          "06_TopRail_Optics", "07_Vents_Cooling", "08_Internals", "09_Fasteners",
          "10_Hologram", "11_Branding", "12_FX"]:
    c = bpy.data.collections.new(n)
    root.children.link(c)
    COL[n[:2]] = c

# ----------------------------------------------------------------------------
# materials: procedural PBR (Cycles) with named OUT_* reroutes used by the baker
# ----------------------------------------------------------------------------
CYAN = (*SK["glow"], 1.0)
PARAM = {
    "ceramic":  dict(base=(0.84, 0.86, 0.88), rough=0.27, metal=0.0, coat=0.6, wear=(0.42, 0.44, 0.47), wear_amt=1.0, bump=0.02),
    "graphite": dict(base=(0.040, 0.044, 0.052), rough=0.40, metal=0.90, coat=0.0, wear=(0.55, 0.57, 0.62), wear_amt=1.0, bump=0.05),
    "alu":      dict(base=(0.72, 0.74, 0.77), rough=0.32, metal=1.0, coat=0.0, wear=(0.85, 0.86, 0.88), wear_amt=0.4, bump=0.10, brushed=True),
    "rubber":   dict(base=(0.018, 0.019, 0.021), rough=0.82, metal=0.0, coat=0.0, wear=(0.06, 0.06, 0.065), wear_amt=0.6, bump=0.25),
}
for _k in ("ceramic", "graphite", "alu"):
    PARAM[_k]["base"] = SK[_k]
if SKIN != "arctic":
    PARAM["ceramic"]["wear"] = (0.50, 0.50, 0.52); PARAM["ceramic"]["rough"] = 0.34
MAT, SIMPLE = {}, {}

def _nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return nt, nt.nodes, nt.links

def _reroute(nodes, links, name, sock):
    r = nodes.new("NodeReroute")
    r.name = r.label = name
    links.new(sock, r.inputs[0])
    return r

def mat_surface(key):
    p = PARAM[key]
    mat = bpy.data.materials.new("M_Pulsar_" + key.capitalize())
    nt, N, L = _nodes(mat)
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    L.new(bsdf.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord")
    # edge mask from bevel-normal vs geometric normal
    bev = N.new("ShaderNodeBevel"); bev.samples = 4; bev.inputs["Radius"].default_value = 0.0022
    geo = N.new("ShaderNodeNewGeometry")
    dot = N.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
    L.new(bev.outputs[0], dot.inputs[0]); L.new(geo.outputs["Normal"], dot.inputs[1])
    edge = N.new("ShaderNodeValToRGB")
    edge.color_ramp.elements[0].position = 0.90; edge.color_ramp.elements[0].color = (1, 1, 1, 1)
    edge.color_ramp.elements[1].position = 0.992; edge.color_ramp.elements[1].color = (0, 0, 0, 1)
    L.new(dot.outputs["Value"], edge.inputs[0])
    # chipping noise breaks the edge mask up
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 160; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    chip = N.new("ShaderNodeValToRGB")
    chip.color_ramp.elements[0].position = 0.42; chip.color_ramp.elements[1].position = 0.60
    L.new(nz.outputs["Fac"], chip.inputs[0])
    wear = N.new("ShaderNodeMath"); wear.operation = 'MULTIPLY'
    L.new(edge.outputs[0], wear.inputs[0]); L.new(chip.outputs[0], wear.inputs[1])
    wear2 = N.new("ShaderNodeMath"); wear2.operation = 'MULTIPLY'; wear2.inputs[1].default_value = p["wear_amt"]
    L.new(wear.outputs[0], wear2.inputs[0])
    # large-scale tonal variation + fine grain
    big = N.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 9; big.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], big.inputs["Vector"])
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Detail"].default_value = 8
    mp = N.new("ShaderNodeMapping")
    if p.get("brushed"):
        mp.inputs["Scale"].default_value = (6, 900, 900); fine.inputs["Scale"].default_value = 1.0
    else:
        mp.inputs["Scale"].default_value = (1, 1, 1); fine.inputs["Scale"].default_value = 600
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], fine.inputs["Vector"])
    var = N.new("ShaderNodeMixRGB"); var.blend_type = 'MULTIPLY'; var.inputs[0].default_value = 1.0
    var.inputs[1].default_value = (*p["base"], 1)
    vr = N.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].color = (0.86, 0.86, 0.86, 1); vr.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
    L.new(big.outputs["Fac"], vr.inputs[0]); L.new(vr.outputs[0], var.inputs[2])
    if key == "ceramic" and SKIN in ("christmas", "halloween"):     # candy-cane / hazard stripes painted on the armour
        wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
        wv.inputs["Scale"].default_value = 9.0 if SKIN == "christmas" else 5.0; wv.inputs["Distortion"].default_value = 0.0
        L.new(tc.outputs["Object"], wv.inputs["Vector"])
        sr = N.new("ShaderNodeValToRGB"); sr.color_ramp.interpolation = 'CONSTANT'
        sr.color_ramp.elements[1].position = 0.66 if SKIN == "christmas" else 0.80
        L.new(wv.outputs["Fac"], sr.inputs[0])
        pm = N.new("ShaderNodeMixRGB"); pm.inputs[1].default_value = (*p["base"], 1)
        pm.inputs[2].default_value = (0.86, 0.86, 0.84, 1) if SKIN == "christmas" else (0.012, 0.010, 0.014, 1)
        L.new(sr.outputs[0], pm.inputs[0]); L.new(pm.outputs[0], var.inputs[1])
    col = N.new("ShaderNodeMixRGB"); col.inputs[2].default_value = (*p["wear"], 1)
    L.new(wear2.outputs[0], col.inputs[0]); L.new(var.outputs[0], col.inputs[1])
    # roughness: base + grain, shinier/rougher where worn
    rg = N.new("ShaderNodeMapRange")
    rg.inputs["To Min"].default_value = p["rough"] - 0.06; rg.inputs["To Max"].default_value = p["rough"] + 0.08
    L.new(fine.outputs["Fac"], rg.inputs["Value"])
    rmix = N.new("ShaderNodeMixRGB"); rmix.inputs[2].default_value = (0.48, 0.48, 0.48, 1)
    L.new(wear2.outputs[0], rmix.inputs[0]); L.new(rg.outputs[0], rmix.inputs[1])
    mmix = N.new("ShaderNodeMixRGB")
    mmix.inputs[1].default_value = (p["metal"],) * 3 + (1,)
    mmix.inputs[2].default_value = (1, 1, 1, 1) if key != "rubber" else (0, 0, 0, 1)
    L.new(wear2.outputs[0], mmix.inputs[0])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = p["bump"]; bump.inputs["Distance"].default_value = 0.0004
    L.new(fine.outputs["Fac"], bump.inputs["Height"])
    oc = _reroute(N, L, "OUT_COLOR", col.outputs[0])
    orr = _reroute(N, L, "OUT_ROUGH", rmix.outputs[0])
    om = _reroute(N, L, "OUT_METAL", mmix.outputs[0])
    blk = N.new("ShaderNodeRGB"); blk.outputs[0].default_value = (0, 0, 0, 1)
    _reroute(N, L, "OUT_EMIT", blk.outputs[0])
    L.new(oc.outputs[0], bsdf.inputs["Base Color"]); L.new(orr.outputs[0], bsdf.inputs["Roughness"])
    L.new(om.outputs[0], bsdf.inputs["Metallic"]); L.new(bump.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Coat Weight"].default_value = p["coat"]; bsdf.inputs["Coat Roughness"].default_value = 0.08
    return mat

def mat_emissive(key, color, strength, pulse=True):
    mat = bpy.data.materials.new("M_Pulsar_" + key.capitalize())
    nt, N, L = _nodes(mat)
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    L.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Base Color"].default_value = (0.01, 0.03, 0.05, 1)
    bsdf.inputs["Roughness"].default_value = 0.2
    rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = color
    t = N.new("ShaderNodeValue"); t.name = t.label = "PULSE_T"; t.outputs[0].default_value = 0.0
    if pulse:   # energy pulse travelling along +X
        tc = N.new("ShaderNodeTexCoord")
        wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 0.0
        L.new(tc.outputs["Object"], wv.inputs["Vector"]); L.new(t.outputs[0], wv.inputs["Phase Offset"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = strength * 0.55; mr.inputs["To Max"].default_value = strength * 1.6
        L.new(wv.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs[0], bsdf.inputs["Emission Strength"])
    else:       # whole-body breathing pulse (reactor)
        sn = N.new("ShaderNodeMath"); sn.operation = 'SINE'; L.new(t.outputs[0], sn.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1
        mr.inputs["To Min"].default_value = strength * 0.6; mr.inputs["To Max"].default_value = strength * 1.5
        L.new(sn.outputs[0], mr.inputs["Value"]); L.new(mr.outputs[0], bsdf.inputs["Emission Strength"])
    L.new(rgb.outputs[0], bsdf.inputs["Emission Color"])
    d = N.new("ShaderNodeRGB"); d.outputs[0].default_value = (0.01, 0.03, 0.05, 1)
    v1 = N.new("ShaderNodeRGB"); v1.outputs[0].default_value = (0.2, 0.2, 0.2, 1)
    v0 = N.new("ShaderNodeRGB"); v0.outputs[0].default_value = (0, 0, 0, 1)
    _reroute(N, L, "OUT_COLOR", d.outputs[0]); _reroute(N, L, "OUT_ROUGH", v1.outputs[0])
    _reroute(N, L, "OUT_METAL", v0.outputs[0]); _reroute(N, L, "OUT_EMIT", rgb.outputs[0])
    return mat

def mat_glass():
    mat = bpy.data.materials.new("M_Pulsar_Glass")
    nt, N, L = _nodes(mat)
    out = N.new("ShaderNodeOutputMaterial"); bsdf = N.new("ShaderNodeBsdfPrincipled")
    L.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Base Color"].default_value = (0.75, 0.93, 1.0, 1)
    bsdf.inputs["Roughness"].default_value = 0.03
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = 1.45
    return mat

def make_holo_texture(path):
    """Draws the holographic ammo read-out (PIL). Cyan on transparent."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1024, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = [int(255 * min(1.0, 0.25 + 0.9 * v ** 0.45)) for v in SK["glow"]]
    c = (*g, 255); dim = (*g, 150); faint = (*g, 60)

    def font(sz):
        for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"]:
            if os.path.exists(f):
                return ImageFont.truetype(f, sz)
        return ImageFont.load_default()
    for y in range(0, H, 6):                       # scan lines
        d.line([(0, y), (W, y)], fill=(*g, 26), width=2)
    d.rounded_rectangle([8, 8, W - 8, H - 8], radius=26, outline=dim, width=4)
    for (x0, y0, dx, dy) in [(8, 8, 1, 1), (W - 8, 8, -1, 1), (8, H - 8, 1, -1), (W - 8, H - 8, -1, -1)]:
        d.line([(x0, y0 + dy * 70), (x0, y0), (x0 + dx * 70, y0)], fill=c, width=10)
    # charge ring
    cx, cy, r = 210, 330, 150
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=faint, width=26)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=195, fill=c, width=26)
    d.ellipse([cx - 96, cy - 96, cx + 96, cy + 96], outline=dim, width=3)
    d.text((cx, cy - 12), "79", font=font(96), fill=c, anchor="mm")
    d.text((cx, cy + 62), "% CORE", font=font(30), fill=dim, anchor="mm")
    # ammo count
    d.text((430, 70), "PULSAR MK-IX", font=font(48), fill=c)
    d.text((430, 128), "PLASMA CELL  //  JAKING STUDIOS", font=font(24), fill=dim)
    d.text((430, 190), "32", font=font(230), fill=c)
    d.text((770, 320), "/120", font=font(84), fill=dim)
    for i in range(16):                             # cell segments
        x = 430 + i * 35
        d.rectangle([x, 470, x + 24, 530], fill=c if i < 11 else faint)
    d.text((430, 560), "TEMP 412K   VENT AUTO   MODE: BURST", font=font(26), fill=dim)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)

def mat_holo(path):
    mat = bpy.data.materials.new("M_Pulsar_Hologram")
    nt, N, L = _nodes(mat)
    out = N.new("ShaderNodeOutputMaterial")
    tex = N.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path); tex.name = "HOLO_TEX"
    em = N.new("ShaderNodeEmission")
    t = N.new("ShaderNodeValue"); t.name = t.label = "PULSE_T"; t.outputs[0].default_value = 1.0
    mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2.2
    L.new(t.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], em.inputs["Strength"])
    L.new(tex.outputs["Color"], em.inputs["Color"])
    tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    geo = N.new("ShaderNodeNewGeometry"); inv = N.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(geo.outputs["Backfacing"], inv.inputs[1])
    am = N.new("ShaderNodeMath"); am.operation = 'MULTIPLY'; L.new(tex.outputs["Alpha"], am.inputs[0]); L.new(inv.outputs[0], am.inputs[1])
    L.new(am.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    return mat

def simple(key, base, metal, rough, emit=None, estr=0.0, alpha=1.0, tex=None):
    """glTF/FBX friendly twin of each material (plain Principled values)."""
    m = bpy.data.materials.new("Pulsar_" + key.capitalize())
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = tex
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Emission Strength"].default_value = estr
    m.use_fake_user = True
    if key == "holo":
        m.use_backface_culling = True
    SIMPLE[key] = m

try:
    make_holo_texture(HOLO_PNG)
except ImportError:      # Blender's bundled Python has no PIL: draw a simpler read-out with numpy
    import numpy as np
    W, H = 512, 320
    a = np.zeros((H, W, 4), np.float32); c = np.array([0.24, 0.86, 1.0, 1.0], np.float32)
    a[::4, :, :] = (0.08, 0.45, 1.0, 0.10)
    for r0, r1, c0, c1 in ((4, 8, 4, W - 4), (H - 8, H - 4, 4, W - 4), (4, H - 4, 4, 8), (4, H - 4, W - 8, W - 4)):
        a[r0:r1, c0:c1] = c * (1, 1, 1, 0.6)
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - 105, yy - 160)
    a[(d > 62) & (d < 76)] = c
    SEG = {"3": "abcdg", "2": "abdeg"}
    def digit(ch, x0):
        P = {"a": (250, 262, 0, 70), "g": (160, 172, 0, 70), "d": (70, 82, 0, 70), "f": (172, 250, 0, 12), "b": (172, 250, 58, 70), "e": (82, 160, 0, 12), "c": (82, 160, 58, 70)}
        for k in SEG[ch]:
            r0, r1, c0, c1 = P[k]; a[r0:r1, x0 + c0:x0 + c1] = c
    digit("3", 230); digit("2", 320)
    for i in range(12):
        a[30:52, 230 + i * 20:244 + i * 20] = c * (1, 1, 1, 1.0 if i < 8 else 0.25)
    img = bpy.data.images.new(os.path.basename(HOLO_PNG), W, H, alpha=True)
    img.pixels.foreach_set(a.ravel()); os.makedirs(os.path.dirname(HOLO_PNG), exist_ok=True)
    img.filepath_raw = HOLO_PNG; img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)
for k in PARAM:
    MAT[k] = mat_surface(k)
MAT["cyan"] = mat_emissive("cyan", CYAN, 3.2, pulse=True)
MAT["core"] = mat_emissive("core", (*SK["core"], 1.0), 8.0, pulse=False)
MAT["glass"] = mat_glass()
MAT["holo"] = mat_holo(HOLO_PNG)
simple("ceramic", SK["ceramic"], 0.0, PARAM["ceramic"]["rough"])
simple("graphite", SK["graphite"], 0.9, 0.40)
simple("alu", SK["alu"], 1.0, 0.32)
simple("rubber", (0.018, 0.019, 0.021), 0.0, 0.82)
simple("cyan", (0.0, 0.02, 0.04), 0.0, 0.3, emit=CYAN[:3], estr=6.0)
simple("core", (0.0, 0.02, 0.04), 0.0, 0.3, emit=SK["core"], estr=10.0)
simple("glass", (0.75, 0.93, 1.0), 0.0, 0.05, alpha=0.18)
simple("holo", (0, 0, 0), 0.0, 1.0, emit=(1, 1, 1), estr=3.0, tex=bpy.data.images[os.path.basename(HOLO_PNG)])

# ----------------------------------------------------------------------------
# geometry helpers (all quads except polygon caps)
# ----------------------------------------------------------------------------
AX = {"X": Matrix.Rotation(rad(90), 4, 'Y'), "Y": Matrix.Rotation(rad(-90), 4, 'X'), "Z": Matrix.Identity(4)}

def T(c):
    return Matrix.Translation(Vector(c))

def prism(pts, y0, y1):
    """Side profile (x,z) extruded across Y."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a); bm.faces.new(b)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def box(c, size, rot=None, bm=None):
    bm = bm or bmesh.new()
    M = T(c) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((*size, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    return bm

def cyl(c, r, depth, axis="X", seg=32, r2=None, bm=None):
    bm = bm or bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                          radius2=r if r2 is None else r2, depth=depth, matrix=T(c) @ AX[axis])
    return bm

def ring(c, ro, ri, depth, axis="Y", seg=48, bm=None):
    tmp = bmesh.new(); h = depth / 2
    to, ti, bo, bi = [], [], [], []
    for i in range(seg):
        a = 2 * pi * i / seg; ca, sa = cos(a), sin(a)
        to.append(tmp.verts.new((ro * ca, ro * sa, h))); ti.append(tmp.verts.new((ri * ca, ri * sa, h)))
        bo.append(tmp.verts.new((ro * ca, ro * sa, -h))); bi.append(tmp.verts.new((ri * ca, ri * sa, -h)))
    for i in range(seg):
        j = (i + 1) % seg
        tmp.faces.new((to[i], to[j], ti[j], ti[i])); tmp.faces.new((bo[j], bo[i], bi[i], bi[j]))
        tmp.faces.new((bo[i], bo[j], to[j], to[i])); tmp.faces.new((ti[i], ti[j], bi[j], bi[i]))
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    bmesh.ops.transform(tmp, matrix=T(c) @ AX[axis], verts=tmp.verts)
    if bm is None:
        return tmp
    me = bpy.data.meshes.new("tmp"); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm

def beam(p1, p2, w, t, bm=None, ext=0.0):
    """Box strut between two (x,z) points in the side plane. w = in-plane width, t = Y thickness."""
    a = Vector((p1[0], 0, p1[1])); b = Vector((p2[0], 0, p2[1]))
    d = (b - a); ln = d.length + 2 * ext
    q = d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
    return box((a + b) / 2, (ln, t, w), rot=q, bm=bm)

def gear(c, r, teeth, y0, y1, depth=0.0022):
    pts = []
    for i in range(teeth):
        for k, (rr, off) in enumerate([(r - depth, 0.0), (r, 0.22), (r, 0.50), (r - depth, 0.72)]):
            a = 2 * pi * (i + off) / teeth
            pts.append((c[0] + rr * cos(a), c[1] + rr * sin(a)))
    return prism(pts, y0, y1)

def text_bm(txt, size, depth, xax, yax, center, spacing=1.0):
    cu = bpy.data.curves.new("txt", 'FONT')
    cu.body = txt; cu.size = size; cu.extrude = depth; cu.resolution_u = 2
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = spacing
    ob = bpy.data.objects.new("txt", cu); scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new(); bm.from_mesh(me)
    x = Vector(xax); y = Vector(yax); z = x.cross(y)
    M = Matrix((x, y, z)).transposed().to_4x4()
    bmesh.ops.transform(bm, matrix=T(center) @ M, verts=bm.verts)
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return bm

def finish(ob, bevel=0.0012, seg=2, angle=32):
    if bevel:
        m = ob.modifiers.new("Bevel", 'BEVEL')
        m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = rad(angle)
        m.miter_outer = 'MITER_ARC'
    w = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    w.keep_sharp = True; w.mode = 'FACE_AREA_WITH_ANGLE'; w.weight = 60
    return ob

def bake_mods(ob):
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data; nm = old.name; ob.modifiers.clear(); ob.data = me
    bpy.data.meshes.remove(old); me.name = nm
    while len(me.materials) > 1:
        me.materials.pop(index=len(me.materials) - 1)
    for p in me.polygons:
        p.material_index = 0

def cut(ob, cutters):
    tmp = []
    for i, cb in enumerate(cutters):
        me = bpy.data.meshes.new("cutter"); cb.to_mesh(me); cb.free()
        me.materials.append(ob.data.materials[0])     # cut faces inherit the part's material
        c = bpy.data.objects.new("cutter", me); scene.collection.objects.link(c)
        m = ob.modifiers.new("Bool%d" % i, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
        tmp.append(c)
    bake_mods(ob)
    for c in tmp:
        me = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(me)
    for p in ob.data.polygons:
        p.use_smooth = True

def mk(name, bm, col, key, bevel=0.0012, seg=2, cutters=None, angle=32):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    COL[col].objects.link(ob)
    me.materials.append(MAT[key]); ob["mat"] = key
    if cutters:
        cut(ob, cutters)
    finish(ob, bevel, seg, angle)
    return ob

def recenter(ob, pivot):
    """Move origin to pivot so the part animates about it."""
    pv = Vector(pivot)
    ob.data.transform(Matrix.Translation(-pv)); ob.location = pv

SIDES = ((1, "L"), (-1, "R"))
YC = 0.021        # receiver core half thickness
P0, P1 = 0.0205, 0.0300   # armour plate inner/outer Y
ZE = 0.066        # emitter / bore axis height
CORE_C = (-0.035, 0.078)   # reactor centre (x,z)

# ----------------------------------------------------------------------------
# 01 RECEIVER (graphite titanium chassis with pockets for the internals)
# ----------------------------------------------------------------------------
CORE_PTS = [(0.352, 0.040), (0.352, 0.088), (0.300, 0.110), (0.120, 0.112), (-0.100, 0.114), (-0.190, 0.110),
            (-0.300, 0.088), (-0.352, 0.050), (-0.340, 0.012), (-0.250, -0.002), (-0.050, -0.020), (0.120, -0.018),
            (0.190, -0.006), (0.300, 0.004)]
MECH = (0.165, 0.265, 0.064, 0.090)      # gear window x0,x1,z0,z1
VENT = (-0.315, -0.195, 0.053, 0.091)    # vent bay
cutters = [cyl((CORE_C[0], 0, CORE_C[1]), 0.0215, 0.1, "Y", 48)]
for s, _ in SIDES:
    cutters.append(box(((MECH[0] + MECH[1]) / 2, s * 0.021, (MECH[2] + MECH[3]) / 2), (MECH[1] - MECH[0], 0.022, MECH[3] - MECH[2])))
    cutters.append(box(((VENT[0] + VENT[1]) / 2, s * 0.021, (VENT[2] + VENT[3]) / 2 + 0.001), (VENT[1] - VENT[0] - 0.012, 0.020, VENT[3] - VENT[2] - 0.012)))
mk("Receiver_Chassis", prism(CORE_PTS, -YC, YC), "01", "graphite", bevel=0.0018, cutters=cutters)
# belly trigger housing + energy cell well
mk("Trigger_Housing", prism([(0.035, -0.016), (0.150, -0.014), (0.158, -0.036), (0.140, -0.052), (0.050, -0.052), (0.030, -0.036)], -0.0185, 0.0185), "01", "graphite", bevel=0.002)
tb = prism([(0.082, -0.050), (0.092, -0.050), (0.089, -0.066), (0.094, -0.082), (0.088, -0.084), (0.081, -0.068)], -0.0045, 0.0045)
trig = mk("Trigger_Blade", tb, "01", "alu", bevel=0.0008)
recenter(trig, (0.087, 0, -0.050))
g = beam((0.150, -0.050), (0.132, -0.094), 0.007, 0.016)
beam((0.132, -0.094), (0.046, -0.100), 0.007, 0.016, bm=g, ext=0.003)
mk("Trigger_Guard", g, "01", "graphite", bevel=0.0012)
mk("Safety_Selector", cyl((0.060, 0, -0.030), 0.0065, 0.043, "Y", 20), "01", "alu", bevel=0.0008)
# energy cell (magazine)
mk("EnergyCell_Body", prism([(0.185, -0.010), (0.300, -0.002), (0.304, -0.050), (0.290, -0.066), (0.200, -0.066), (0.186, -0.052)], -0.019, 0.019), "01", "graphite", bevel=0.002)
mk("EnergyCell_Cap", prism([(0.205, -0.066), (0.288, -0.066), (0.280, -0.076), (0.213, -0.076)], -0.016, 0.016), "01", "alu", bevel=0.0012)
for s, sn in SIDES:
    for i in range(4):
        mk("EnergyCell_ChargeLED_%s_%d" % (sn, i), box((0.215 + i * 0.020, s * 0.0193, -0.040), (0.012, 0.0014, 0.018)), "05", "cyan", bevel=0.0004)
mk("EnergyCell_Release", box((0.178, 0, -0.030), (0.010, 0.030, 0.014)), "01", "alu", bevel=0.001)

# ----------------------------------------------------------------------------
# 02 ARMOUR PLATES (white ceramic composite) + cut-outs
# ----------------------------------------------------------------------------
PLATES = {
    "A_FrontUpper": [(0.342, 0.048), (0.342, 0.085), (0.296, 0.104), (0.142, 0.106), (0.126, 0.048)],
    "B_MidUpper":   [(0.114, 0.048), (0.130, 0.107), (-0.100, 0.109), (-0.176, 0.104), (-0.150, 0.048)],
    "C_RearUpper":  [(-0.162, 0.048), (-0.188, 0.103), (-0.296, 0.083), (-0.342, 0.050), (-0.340, 0.048)],
    "D_FrontLower": [(0.342, 0.034), (0.342, 0.016), (0.296, 0.011), (0.200, 0.004), (0.178, 0.034)],
    "E_MidLower":   [(0.166, 0.034), (0.186, 0.002), (0.120, -0.011), (-0.050, -0.013), (-0.150, -0.002), (-0.124, 0.034)],
    "F_RearLower":  [(-0.136, 0.034), (-0.162, 0.001), (-0.250, 0.006), (-0.334, 0.019), (-0.338, 0.034)],
}
for s, sn in SIDES:
    y0, y1 = sorted((s * P0, s * P1))
    ym = s * (P0 + P1) / 2
    for pname, pts in PLATES.items():
        cuts = []
        if pname.startswith("A"):
            cuts.append(box(((MECH[0] + MECH[1]) / 2, ym, (MECH[2] + MECH[3]) / 2), (MECH[1] - MECH[0] - 0.008, 0.03, MECH[3] - MECH[2] - 0.008)))
            for i in range(3):   # recessed channels for the dash lights
                cuts.append(box((0.305 - i * 0.050, s * P1, 0.0965), (0.040, 0.004, 0.005)))
        if pname.startswith("B"):
            cuts.append(cyl((CORE_C[0], ym, CORE_C[1]), 0.0215, 0.03, "Y", 48))
        if pname.startswith("C"):
            for i in range(4):
                z = 0.058 + i * 0.0085
                x1 = -0.200 - i * 0.004; x0 = -0.305 + (3 - i) * 0.012
                cuts.append(box(((x0 + x1) / 2, ym, z), (x1 - x0, 0.03, 0.0048)))
        if pname.startswith("D"):
            for i in range(5):   # intake slots
                cuts.append(box((0.232 + i * 0.020, ym, 0.0225), (0.011, 0.03, 0.012), rot=Matrix.Rotation(rad(-25), 4, 'Y')))
        mk("Armor_%s_%s" % (pname, sn), prism(pts, y0, y1), "02", "ceramic", bevel=0.0016, seg=3, cutters=cuts or None)
    # dorsal spine caps beside the rail
    mk("Armor_Spine_%s" % sn, prism([(0.290, 0.106), (0.280, 0.116), (-0.180, 0.118), (-0.196, 0.106)], *sorted((s * 0.0145, s * 0.0215))), "02", "ceramic", bevel=0.0012)
# nose cap around the emitter collar
mk("Armor_NoseCap", prism([(0.344, 0.040), (0.356, 0.044), (0.356, 0.086), (0.344, 0.092)], -0.030, 0.030), "02", "ceramic", bevel=0.002,
   cutters=[cyl((0.35, 0, ZE), 0.030, 0.05, "X", 32)])

# ----------------------------------------------------------------------------
# 05 ENERGY CORE (reactor) + conduits
# ----------------------------------------------------------------------------
cx, cz = CORE_C
mk("Reactor_Core", cyl((cx, 0, cz), 0.0105, 0.050, "Y", 32), "05", "core", bevel=0.001)
for i, (yy, rr) in enumerate([(-0.012, 0.0185), (0.0, 0.0165), (0.012, 0.0185)]):
    r = ring((cx, yy, cz), rr, rr - 0.0032, 0.0045, "Y", 40)
    for k in range(6):
        a = 2 * pi * k / 6 + i * 0.5
        box((cx + (rr - 0.0055) * cos(a), yy, cz + (rr - 0.0055) * sin(a)), (0.0052, 0.0045, 0.0030), rot=Matrix.Rotation(-a, 4, 'Y'), bm=r)
    ob = mk("Reactor_ContainmentRing_%d" % i, r, "05", "alu", bevel=0.0004, seg=1)
    recenter(ob, (cx, yy, cz)); ob["spin"] = 1.0 if i != 1 else -1.5
mk("Reactor_Liner", ring((cx, 0, cz), 0.0215, 0.0205, 0.058, "Y", 48), "05", "graphite", bevel=0)
for s, sn in SIDES:
    mk("Reactor_WindowBezel_%s" % sn, ring((cx, s * 0.0312, cz), 0.0275, 0.0195, 0.0042, "Y", 48), "05", "alu", bevel=0.0008)
    mk("Reactor_WindowGlass_%s" % sn, cyl((cx, s * 0.0285, cz), 0.0200, 0.0012, "Y", 48), "05", "glass", bevel=0)
    bz = bmesh.new()
    for k in range(8):
        a = 2 * pi * k / 8 + pi / 8
        cyl((cx + 0.0236 * cos(a), s * 0.0334, cz + 0.0236 * sin(a)), 0.0014, 0.0012, "Y", 8, bm=bz)
    mk("Reactor_BezelBolts_%s" % sn, bz, "09", "graphite", bevel=0)
    # main conduit running the full length of the mid channel, plus housing rails
    mk("Conduit_Main_%s" % sn, box((0.0, s * 0.0222, 0.041), (0.672, 0.0030, 0.0052)), "05", "cyan", bevel=0.0006)
    for zz in (0.0365, 0.0455):
        mk("Conduit_Rail_%s_%d" % (sn, int(zz * 1e4)), box((0.0, s * 0.0222, zz), (0.680, 0.0044, 0.0026)), "01", "alu", bevel=0.0006)
    for i in range(3):
        mk("Conduit_Dash_%s_%d" % (sn, i), box((0.305 - i * 0.050, s * 0.0291, 0.0965), (0.037, 0.0018, 0.0034)), "05", "cyan", bevel=0.0004)
    # feed line from the reactor bezel down into the main conduit
    mk("Conduit_Feed_%s" % sn, box((cx, s * 0.0304, 0.0500), (0.006, 0.0014, 0.012)), "05", "cyan", bevel=0.0004)
    mk("Conduit_Rear_%s" % sn, box((-0.250, s * 0.0304, 0.0300), (0.110, 0.0014, 0.0026)), "05", "cyan", bevel=0.0004)

# ----------------------------------------------------------------------------
# 08 INTERNALS seen through the cut-outs (gear train, actuator, heat exchanger)
# ----------------------------------------------------------------------------
for s, sn in SIDES:
    ya, yb = sorted((s * 0.0125, s * 0.0165))
    g1 = mk("Mech_Gear_Drive_%s" % sn, gear((0.190, 0.0785), 0.0105, 14, ya, yb), "08", "alu", bevel=0.0003, seg=1)
    recenter(g1, (0.190, s * 0.0145, 0.0785)); g1["spin"] = 2.0 * s
    g2 = mk("Mech_Gear_Idler_%s" % sn, gear((0.2085, 0.0785), 0.0078, 10, ya, yb), "08", "graphite", bevel=0.0003, seg=1)
    recenter(g2, (0.2085, s * 0.0145, 0.0785)); g2["spin"] = -2.8 * s
    hb = cyl((0.190, s * 0.0170, 0.0785), 0.0034, 0.004, "Y", 12)
    cyl((0.2085, s * 0.0170, 0.0785), 0.0026, 0.004, "Y", 12, bm=hb)
    mk("Mech_GearHubs_%s" % sn, hb, "08", "graphite", bevel=0.0004, seg=1)
    mk("Mech_Actuator_Body_%s" % sn, cyl((0.243, s * 0.0150, 0.0715), 0.0056, 0.034, "X", 20), "08", "alu", bevel=0.0006)
    rod = mk("Mech_Actuator_Rod_%s" % sn, cyl((0.214, s * 0.0150, 0.0715), 0.0024, 0.036, "X", 12), "08", "alu", bevel=0.0003, seg=1)
    rod["stroke"] = 0.006
    mk("Mech_Bus_%s" % sn, box((0.238, s * 0.0118, 0.0850), (0.046, 0.003, 0.0050)), "08", "graphite", bevel=0.0005)
    mk("Mech_StatusLED_%s" % sn, box((0.255, s * 0.0135, 0.0850), (0.006, 0.002, 0.0026)), "05", "cyan", bevel=0.0003)
    # heat exchanger behind the vent louvres
    hx = bmesh.new()
    for i in range(14):
        box((-0.300 + i * 0.0075, s * 0.0150, 0.0725), (0.0022, 0.007, 0.024), bm=hx)
    mk("HeatExchanger_Fins_%s" % sn, hx, "08", "alu", bevel=0.0003, seg=1)
    mk("HeatExchanger_Glow_%s" % sn, box((-0.255, s * 0.0116, 0.0725), (0.100, 0.0012, 0.018)), "05", "cyan", bevel=0)

# ----------------------------------------------------------------------------
# 07 VENTS + COOLING (animated louvres, fin stacks)
# ----------------------------------------------------------------------------
for s, sn in SIDES:
    for i in range(4):
        z = 0.058 + i * 0.0085
        x1 = -0.200 - i * 0.004; x0 = -0.305 + (3 - i) * 0.012
        lv = mk("Vent_Louvre_%s_%d" % (sn, i), box(((x0 + x1) / 2, s * 0.0262, z), (x1 - x0 - 0.002, 0.0012, 0.0050)), "07", "graphite", bevel=0.0003, seg=1)
        recenter(lv, ((x0 + x1) / 2, s * 0.0262, z)); lv["louvre"] = float(i); lv["side"] = float(s)
    fb = bmesh.new()   # dorsal cooling fins behind the rear sight
    for i in range(10):
        xx = -0.212 - i * 0.0088
        zt = 0.1045 - i * 0.0019
        box((xx, s * 0.0135, zt + 0.004), (0.0026, 0.014, 0.014), rot=Matrix.Rotation(rad(-12), 4, 'Y'), bm=fb)
    mk("CoolingFins_Dorsal_%s" % sn, fb, "07", "alu", bevel=0.0004, seg=1)
mk("CoolingFins_DorsalBase", prism([(-0.200, 0.108), (-0.300, 0.087), (-0.300, 0.092), (-0.200, 0.113)], -0.021, 0.021), "07", "graphite", bevel=0.001)

# ----------------------------------------------------------------------------
# 06 TOP RAIL + OPTIC MOUNTS
# ----------------------------------------------------------------------------
rb = box((0.050, 0, 0.1160), (0.470, 0.0250, 0.0080))
for i in range(43):
    box((0.277 - i * 0.0108, 0, 0.1228), (0.0062, 0.0300, 0.0058), bm=rb)
mk("TopRail_Picatinny", rb, "06", "graphite", bevel=0.0007, seg=1)
mk("TopRail_UnderGlow_L", box((0.050, 0.0128, 0.1175), (0.440, 0.0012, 0.0016)), "05", "cyan", bevel=0)
mk("TopRail_UnderGlow_R", box((0.050, -0.0128, 0.1175), (0.440, 0.0012, 0.0016)), "05", "cyan", bevel=0)
# sight pylons (front leans forward, rear leans back) with emitter tips
fs = [(0.250, 0.1255), (0.286, 0.1255), (0.304, 0.176), (0.290, 0.181), (0.272, 0.150)]
rs = [(-0.130, 0.1255), (-0.166, 0.1255), (-0.184, 0.170), (-0.170, 0.175), (-0.152, 0.146)]
for nm, pts in (("Front", fs), ("Rear", rs)):
    for s, sn in SIDES:
        mk("SightMount_%s_Pylon_%s" % (nm, sn), prism(pts, *sorted((s * 0.0070, s * 0.0125))), "06", "ceramic", bevel=0.0012)
    x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts[:2])
    mk("SightMount_%s_Clamp" % nm, box(((pts[0][0] + pts[1][0]) / 2, 0, 0.1235), (abs(pts[0][0] - pts[1][0]) + 0.006, 0.036, 0.012)), "06", "graphite", bevel=0.0012)
    top = Vector((pts[2][0], 0, pts[2][1])); t2 = Vector((pts[3][0], 0, pts[3][1])); mid = (top + t2) / 2
    mk("SightMount_%s_CrossPin" % nm, cyl((mid.x, 0, mid.z - 0.006), 0.0030, 0.030, "Y", 16), "06", "alu", bevel=0.0005, seg=1)
    for s, sn in SIDES:
        a = Vector((pts[3][0], 0, pts[3][1])); b = Vector((pts[4][0], 0, pts[4][1]))
        q = (b - a).normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
        gc = (a + b) / 2 + Vector((0.004 if nm == "Front" else -0.004, s * 0.0126, 0.001))
        mk("SightMount_%s_Glow_%s" % (nm, sn), box(gc, ((b - a).length * 0.8, 0.0012, 0.0040), rot=q), "05", "cyan", bevel=0.0003)
# optic interface plate between the pylons with 4 QD mounting points
mk("OpticMount_Plate", prism([(0.180, 0.1255), (0.170, 0.1330), (-0.060, 0.1330), (-0.070, 0.1255)], -0.0165, 0.0165), "06", "graphite", bevel=0.001,
   cutters=[box((0.055, 0, 0.1335), (0.200, 0.012, 0.004))])
qb = bmesh.new()
for xx in (0.150, -0.040):
    for yy in (-0.0125, 0.0125):
        ring((xx, yy, 0.1338), 0.0036, 0.0020, 0.0022, "Z", 16, bm=qb)
mk("OpticMount_QDSockets", qb, "06", "alu", bevel=0.0003, seg=1)
mk("OpticMount_LockLever", box((0.055, 0.0185, 0.1290), (0.040, 0.004, 0.0060)), "06", "alu", bevel=0.001)

# ----------------------------------------------------------------------------
# 04 EMITTER (enlarged focusing array at the muzzle)
# ----------------------------------------------------------------------------
mk("Emitter_Barrel", cyl((0.415, 0, ZE), 0.0115, 0.150, "X", 32), "04", "graphite", bevel=0.001)
mk("Emitter_Collar", cyl((0.364, 0, ZE), 0.036, 0.016, "X", 8), "04", "graphite", bevel=0.002)
mk("Emitter_Housing", cyl((0.400, 0, ZE), 0.046, 0.056, "X", 8, r2=0.041), "04", "ceramic", bevel=0.0025, seg=3,
   cutters=[cyl((0.43, 0, ZE), 0.033, 0.04, "X", 32)] + [box((0.400, sy * 0.046, ZE), (0.030, 0.012, 0.016)) for sy in (1, -1)])
for sy, sn in SIDES:
    mk("Emitter_SideGlow_%s" % sn, box((0.400, sy * 0.0385, ZE), (0.027, 0.002, 0.013)), "05", "cyan", bevel=0.0004)
mk("Emitter_LensRing", ring((0.4285, 0, ZE), 0.0335, 0.0245, 0.005, "X", 48), "04", "cyan", bevel=0.0006)
mk("Emitter_Lens", cyl((0.4235, 0, ZE), 0.0245, 0.003, "X", 48), "05", "core", bevel=0)
mk("Emitter_BackPlate", ring((0.419, 0, ZE), 0.034, 0.0115, 0.004, "X", 48), "04", "graphite", bevel=0.0005)
for i, xx in enumerate((0.444, 0.459, 0.474)):
    ro = 0.0270 - i * 0.0032
    mk("Emitter_FocusCoil_%d" % i, ring((xx, 0, ZE), ro, ro - 0.0075, 0.0068, "X", 40), "04", "alu", bevel=0.0010)
    mk("Emitter_FocusCoilGlow_%d" % i, ring((xx + 0.0045, 0, ZE), ro - 0.0030, ro - 0.0070, 0.0022, "X", 40), "05", "cyan", bevel=0)
mk("Emitter_MuzzleCrown", ring((0.4895, 0, ZE), 0.0150, 0.0080, 0.007, "X", 32), "04", "graphite", bevel=0.001)
mk("Emitter_BoreGlow", cyl((0.4880, 0, ZE), 0.0080, 0.004, "X", 24), "05", "core", bevel=0)
for s, sn in SIDES:   # stabiliser prongs (exoskeleton forks)
    mk("Emitter_Prong_%s" % sn, prism([(0.360, 0.044), (0.360, 0.088), (0.432, 0.082), (0.498, ZE + 0.006), (0.498, ZE - 0.006), (0.432, 0.050)], *sorted((s * 0.0475, s * 0.0540))), "04", "graphite", bevel=0.0016,
       cutters=[prism([(0.378, 0.054), (0.378, 0.078), (0.428, 0.074), (0.462, ZE), (0.428, 0.058)], *sorted((s * 0.040, s * 0.060)))])
    mk("Emitter_ProngGlow_%s" % sn, box((0.474, s * 0.0545, ZE), (0.030, 0.0012, 0.0030)), "05", "cyan", bevel=0)
    mk("Emitter_ProngBrace_%s" % sn, box((0.366, s * 0.042, ZE), (0.010, 0.016, 0.030)), "04", "graphite", bevel=0.0012)
ef = bmesh.new()   # radial cooling fin stack on top of the housing
for i in range(8):
    xx = 0.378 + i * 0.0060
    box((xx, 0, ZE + 0.0475 - i * 0.0006), (0.0024, 0.050, 0.013), bm=ef)
    box((xx, 0, ZE - 0.0475 + i * 0.0006), (0.0024, 0.050, 0.013), bm=ef)
mk("Emitter_CoolingFins", ef, "07", "alu", bevel=0.0004, seg=1)

# ----------------------------------------------------------------------------
# 03 SKELETAL LOWER FRAME, GRIP, STOCK
# ----------------------------------------------------------------------------
GT, GB, SR = (0.000, -0.018), (0.070, -0.158), (-0.238, -0.010)
mk("Frame_GripSpine", beam(GT, GB, 0.030, 0.030, ext=0.004), "03", "graphite", bevel=0.003, seg=3)
for s, sn in SIDES:
    a = Vector((GT[0], 0, GT[1])); b = Vector((GB[0], 0, GB[1]))
    q = (b - a).normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
    gp = box((a + b) / 2 + Vector((0, s * 0.0160, 0)), ((b - a).length * 0.80, 0.0040, 0.0260), rot=q)
    cuts = [box(a + (b - a) * (0.22 + 0.08 * i) + Vector((0, s * 0.0185, 0)), (0.0035, 0.004, 0.040), rot=q) for i in range(8)]
    mk("Frame_GripPanel_%s" % sn, gp, "03", "rubber", bevel=0.0012, cutters=cuts)
mk("Frame_Strut_Main", beam(GB, SR, 0.018, 0.022, ext=0.004), "03", "graphite", bevel=0.002,
   cutters=[beam((GB[0] + (SR[0] - GB[0]) * (0.18 + 0.2 * i), GB[1] + (SR[1] - GB[1]) * (0.18 + 0.2 * i)),
                 (GB[0] + (SR[0] - GB[0]) * (0.30 + 0.2 * i), GB[1] + (SR[1] - GB[1]) * (0.30 + 0.2 * i)), 0.007, 0.05) for i in range(4)])
mk("Frame_Strut_Brace", beam((0.040, -0.100), (-0.130, -0.016), 0.008, 0.012), "03", "alu", bevel=0.001)
hub = bmesh.new()
for (px, pz, rr) in ((GB[0], GB[1], 0.019), (SR[0], SR[1], 0.014), (GT[0], GT[1] + 0.002, 0.014)):
    cyl((px, 0, pz), rr, 0.034, "Y", 24, bm=hub)
mk("Frame_PivotHubs", hub, "03", "graphite", bevel=0.0016)
pin = bmesh.new()
for (px, pz, rr) in ((GB[0], GB[1], 0.008), (SR[0], SR[1], 0.006), (GT[0], GT[1] + 0.002, 0.006), (0.040, -0.100, 0.004), (-0.130, -0.016, 0.004)):
    cyl((px, 0, pz), rr, 0.040, "Y", 6, bm=pin)
mk("Frame_PivotPins", pin, "09", "alu", bevel=0.0006, seg=1)
mk("Frame_GripGlow", box((0.0715, 0, -0.160), (0.012, 0.036, 0.004)), "05", "cyan", bevel=0.0004)
# stock: shoulder pad + exoskeleton braces
mk("Stock_ShoulderPad", prism([(-0.350, 0.056), (-0.374, 0.034), (-0.380, -0.030), (-0.364, -0.096), (-0.340, -0.096), (-0.346, -0.030), (-0.344, 0.030)], -0.024, 0.024), "03", "rubber", bevel=0.003, seg=3)
mk("Stock_PadFrame", prism([(-0.340, 0.052), (-0.348, 0.030), (-0.350, -0.030), (-0.344, -0.092), (-0.330, -0.092), (-0.334, -0.030), (-0.330, 0.030)], -0.018, 0.018), "03", "graphite", bevel=0.0016)
mk("Stock_Brace_Lower", beam(SR, (-0.338, -0.082), 0.012, 0.016, ext=0.003), "03", "graphite", bevel=0.0015)
mk("Stock_Brace_Upper", beam((-0.262, -0.002), (-0.336, -0.030), 0.008, 0.012), "03", "alu", bevel=0.001)
mk("Stock_CheekRest", prism([(-0.205, 0.113), (-0.300, 0.094), (-0.336, 0.070), (-0.340, 0.078), (-0.302, 0.103), (-0.206, 0.122)], -0.012, 0.012), "03", "rubber", bevel=0.002)

# ----------------------------------------------------------------------------
# 09 FASTENERS (hex-socket bolts on every plate corner)
# ----------------------------------------------------------------------------
for s, sn in SIDES:
    fb = bmesh.new()
    for pname, pts in PLATES.items():
        cxp = sum(p[0] for p in pts) / len(pts); czp = sum(p[1] for p in pts) / len(pts)
        for (px, pz) in pts:
            v = Vector((cxp - px, czp - pz)); v = v.normalized() * 0.0085
            ring((px + v.x, s * (P1 + 0.0003), pz + v.y), 0.0024, 0.0011, 0.0012, "Y", 6, bm=fb)
    mk("Fasteners_PlateBolts_%s" % sn, fb, "09", "graphite", bevel=0)

# ----------------------------------------------------------------------------
# 11 BRANDING ("JaKing Studios" maker's mark + model designation)
# ----------------------------------------------------------------------------
CROWN = [(-1.0, -0.62), (1.0, -0.62), (1.15, 0.45), (0.55, -0.05), (0.0, 0.75), (-0.55, -0.05), (-1.15, 0.45)]
for s, sn in SIDES:
    xa = (-s, 0, 0); ya = (0, 0, 1); ys = s * (P1 + 0.0003)
    mk("Brand_JaKingStudios_Text_%s" % sn, text_bm("JaKing Studios", 0.0135, 0.0005, xa, ya, (0.004, ys, 0.0115), spacing=1.1), "11", "graphite", bevel=0)
    cr = [(0.094 + (-s) * px * 0.0085, 0.0125 + pz * 0.0085) for px, pz in CROWN]
    mk("Brand_JaKing_Crown_%s" % sn, prism(cr, *sorted((s * P1, s * (P1 + 0.0008)))), "11", "cyan", bevel=0)
    mk("Brand_Pulsar_Text_%s" % sn, text_bm("PULSAR", 0.0150, 0.0004, xa, ya, (-0.215, ys, 0.0170), spacing=1.25), "11", "graphite", bevel=0)
    mk("Brand_Model_Text_%s" % sn, text_bm("MK-IX  PROTOTYPE 2150", 0.0052, 0.0003, xa, ya, (0.236, ys, 0.0565), spacing=1.1), "11", "graphite", bevel=0)
    mk("Brand_Serial_Text_%s" % sn, text_bm("JKS-2150-0001", 0.0046, 0.0003, xa, ya, (-0.086, ys, 0.0555), spacing=1.1), "11", "graphite", bevel=0)

for s, sn in SIDES:
    ab = bmesh.new()
    for i in range(3):      # slanted hazard bars on the mid plate, parallel to its leading edge
        beam((0.092 - i * 0.013, 0.052), (0.106 - i * 0.013, 0.103), 0.0055, 0.0008, bm=ab)
    for i in range(3):      # short tally bars on the rear plate
        box((-0.305 + i * 0.008, 0, 0.0265 - i * 0.001), (0.004, 0.0008, 0.010), bm=ab)
    box((0.320, 0, 0.066), (0.012, 0.0008, 0.030), bm=ab)
    bmesh.ops.translate(ab, vec=(0, s * (P1 + 0.0002), 0), verts=ab.verts)
    mk("Brand_AccentBars_%s" % sn, ab, "11", "graphite", bevel=0)

# ----------------------------------------------------------------------------
# 10 HOLOGRAPHIC AMMO DISPLAY
# ----------------------------------------------------------------------------
mk("Holo_Projector_Base", cyl((0.055, 0, 0.1375), 0.0090, 0.0060, "Z", 24), "10", "graphite", bevel=0.0008)
mk("Holo_Projector_Lens", cyl((0.055, 0, 0.1412), 0.0060, 0.0016, "Z", 24), "05", "cyan", bevel=0)
hw, hh = 0.096, 0.060
hc = Vector((0.050, 0.004, 0.186))
hx = Vector((-0.97, 0.25, 0)).normalized(); hy = Vector((0, 0, 1))
holos = []
for side, nm in ((1, "Holo_AmmoDisplay"), (-1, "Holo_AmmoDisplay_Back")):
    bm = bmesh.new()
    vs = [bm.verts.new(hc + hx.cross(hy) * (0.0008 * side) + hx * side * sx * hw / 2 + hy * sy * hh / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new("UVMap")
    for lp, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = co
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
    h = bpy.data.objects.new(nm, me); COL["10"].objects.link(h)
    me.materials.append(MAT["holo"]); h["mat"] = "holo"; h.visible_shadow = False
    holos.append(h)
holo = holos[0]; holos[1].parent = holo

# ----------------------------------------------------------------------------
# 12 FX: particle energy sparks at the muzzle
# ----------------------------------------------------------------------------
src_col = bpy.data.collections.new("FX_Source"); COL["12"].children.link(src_col)
sb = bmesh.new(); bmesh.ops.create_icosphere(sb, subdivisions=1, radius=1.0)
sme = bpy.data.meshes.new("FX_Spark"); sb.to_mesh(sme); sb.free()
spark = bpy.data.objects.new("FX_Spark", sme); src_col.objects.link(spark)
sme.materials.append(MAT["core"]); spark["mat"] = "core"; spark.location = (0, 0, -5)
eb = bmesh.new()
bmesh.ops.create_circle(eb, cap_ends=True, segments=16, radius=0.020, matrix=T((0.495, 0, ZE)) @ AX["X"])
eme = bpy.data.meshes.new("FX_MuzzleEmitter"); eb.to_mesh(eme); eb.free()
emit = bpy.data.objects.new("FX_MuzzleEmitter", eme); COL["12"].objects.link(emit)
emit["fx"] = 1
pm = emit.modifiers.new("EnergySparks", 'PARTICLE_SYSTEM')
ps = pm.particle_system.settings
ps.count = 420; ps.frame_start = -40; ps.frame_end = 120; ps.lifetime = 34; ps.lifetime_random = 0.6
ps.emit_from = 'FACE'; ps.normal_factor = 0.22; ps.factor_random = 0.10; ps.brownian_factor = 0.35
ps.effector_weights.gravity = 0.0
ps.render_type = 'OBJECT'; ps.instance_object = spark; ps.particle_size = 0.0016; ps.size_random = 0.75
emit.show_instancer_for_render = False; emit.show_instancer_for_viewport = False

# ----------------------------------------------------------------------------
# ANIMATION (120 frame loop @30fps): reactor, vents, gears, hologram, pulses
# ----------------------------------------------------------------------------
def lin(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = []
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcs.extend(bag.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

for ob in list(bpy.data.objects):
    if "spin" in ob:
        for fr, turns in ((1, 0.0), (121, round(2 * ob["spin"]))):
            ob.rotation_euler = (0, 2 * pi * turns, 0); ob.keyframe_insert("rotation_euler", frame=fr)
        lin(ob)
    if "louvre" in ob:
        ph = int(ob["louvre"]) * 4
        for fr, ang in ((1, 0), (20 + ph, 0), (40 + ph, 55), (80 + ph, 55), (100 + ph, 0), (121, 0)):
            ob.rotation_euler = (rad(ang) * ob["side"], 0, 0); ob.keyframe_insert("rotation_euler", frame=fr)
    if "stroke" in ob:
        x0 = ob.location.x
        for fr, dx in ((1, 0), (30, -ob["stroke"]), (61, 0), (90, -ob["stroke"]), (121, 0)):
            ob.location.x = x0 + dx; ob.keyframe_insert("location", frame=fr)
        ob.location.x = x0
for key, frames in (("cyan", ((1, 0.0), (121, 4 * pi))), ("core", ((1, 0.0), (121, 8 * pi)))):
    nt = MAT[key].node_tree
    for fr, v in frames:
        nt.nodes["PULSE_T"].outputs[0].default_value = v
        nt.keyframe_insert('nodes["PULSE_T"].outputs[0].default_value', frame=fr)
    lin(nt)
nt = MAT["holo"].node_tree
for fr, v in ((1, 1.0), (14, 1.0), (15, 0.35), (17, 1.0), (58, 1.0), (60, 0.55), (62, 1.0), (96, 0.9), (97, 0.3), (99, 1.0), (121, 1.0)):
    nt.nodes["PULSE_T"].outputs[0].default_value = v
    nt.keyframe_insert('nodes["PULSE_T"].outputs[0].default_value', frame=fr)
z0 = holo.location.z
for fr, dz in ((1, 0), (31, 0.0025), (61, 0), (91, -0.0025), (121, 0)):
    holo.location.z = z0 + dz; holo.keyframe_insert("location", frame=fr)
holo.location.z = z0
scene.frame_set(1)

os.makedirs(os.path.dirname(BLEND), exist_ok=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
n = [o for o in bpy.data.objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get()
tris = sum(len(o.evaluated_get(dg).data.loop_triangles) or sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons) for o in n)
print("PARTS", len(n), "TRIS(with modifiers)", tris)

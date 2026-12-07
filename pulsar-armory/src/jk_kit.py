"""JaKing Studios hard-surface kit: PBR materials, quad primitives, sub-assemblies, animation.
Executed by each weapon script after it defines CFG."""
import bpy, bmesh, os, sys
from math import radians as rad, pi, sin, cos
from mathutils import Vector, Matrix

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
SKIN = os.environ.get("JK_SKIN") or CFG.get("skin", "arctic")
SK = SKINS[SKIN]
SFX = "" if SKIN == "arctic" else "_" + SKIN.capitalize()
CFG["file"] += SFX
HERE = CFG["here"]
ROOT = os.environ.get("JK_ROOT") or os.path.join(os.path.dirname(HERE), CFG["slug"])
BLEND = os.path.join(ROOT, "blender", CFG["file"] + ".blend")
HOLO_PNG = os.path.join(ROOT, "textures", "T_%s_HoloAmmo%s.png" % (CFG["name"], SFX))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.frame_start, scene.frame_end = 1, 120
scene.render.fps = 30

# ----------------------------------------------------------------------------
# collections (one per assembly, so the weapon stays modular)
# ----------------------------------------------------------------------------
root = bpy.data.collections.new(CFG["file"])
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
    d.text((430, 70), CFG["title"], font=font(48), fill=c)
    d.text((430, 128), CFG.get("sub", "PLASMA CELL  //  JAKING STUDIOS"), font=font(24), fill=dim)
    d.text((430, 190), CFG["ammo"], font=font(230), fill=c)
    d.text((770, 320), CFG["reserve"], font=font(84), fill=dim)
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


make_holo_texture(HOLO_PNG)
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


# ----------------------------------------------------------------------------
# shared sub-assemblies
# ----------------------------------------------------------------------------
def picatinny(name, x0, x1, z, w=0.025, col="06"):
    n = int((x1 - x0 - 0.008) / 0.0108)
    rb = box(((x0 + x1) / 2, 0, z + 0.004), (x1 - x0, w, 0.008))
    for i in range(n):
        box((x1 - 0.008 - i * 0.0108, 0, z + 0.0108), (0.0062, w + 0.005, 0.0058), bm=rb)
    return mk(name, rb, col, "graphite", bevel=0.0007, seg=1)


def strip(name, c, size, key="cyan", col="05", rot=None, bevel=0.0004):
    return mk(name, box(c, size, rot=rot), col, key, bevel=bevel)


def brand(sn, s, y, items):
    """items: (label, text, size, x, z). Embossed text on the +/-Y face at depth y."""
    for label, txt, size, x, z in items:
        mk("Brand_%s_%s" % (label, sn), text_bm(txt, size, 0.0004, (-s, 0, 0), (0, 0, 1), (x, s * (y + 0.0003), z), spacing=1.12), "11", "graphite", bevel=0)


CROWN = [(-1.0, -0.62), (1.0, -0.62), (1.15, 0.45), (0.55, -0.05), (0.0, 0.75), (-0.55, -0.05), (-1.15, 0.45)]


def crown(sn, s, y, cx, cz, sc=0.0085):
    """Maker's emblem: JaKing crown, or a snowflake / jack-o'-lantern on the holiday colourways."""
    ys = sorted((s * y, s * (y + 0.0008)))
    if SKIN == "christmas":
        bm = None
        for k in range(3):
            a = pi * k / 3
            bm = beam((cx - sc * 1.1 * cos(a), cz - sc * 1.1 * sin(a)), (cx + sc * 1.1 * cos(a), cz + sc * 1.1 * sin(a)), sc * 0.22, 0.0008, bm=bm)
        bmesh.ops.translate(bm, vec=(0, s * (y + 0.0004), 0), verts=bm.verts)
        mk("Brand_Snowflake_%s" % sn, bm, "11", "cyan", bevel=0)
    elif SKIN == "halloween":
        mk("Brand_Pumpkin_%s" % sn, cyl((cx, s * (y + 0.0004), cz), sc * 1.15, 0.0008, "Y", 20), "11", "cyan", bevel=0)
        f = [[(cx + (-s) * px * sc, cz + pz * sc) for px, pz in tri] for tri in (
            [(-0.62, 0.15), (-0.18, 0.15), (-0.40, 0.55)], [(0.18, 0.15), (0.62, 0.15), (0.40, 0.55)],
            [(-0.70, -0.20), (-0.35, -0.38), (0.0, -0.22), (0.35, -0.38), (0.70, -0.20), (0.40, -0.66), (0.0, -0.50), (-0.40, -0.66)])]
        bm = prism(f[0], ys[0], ys[1] + s * 0.0004)
        for q in f[1:]:
            me = bpy.data.meshes.new("t"); t2 = prism(q, ys[0], ys[1] + s * 0.0004); t2.to_mesh(me); t2.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        mk("Brand_PumpkinFace_%s" % sn, bm, "11", "graphite", bevel=0)
    else:
        cr = [(cx + (-s) * px * sc, cz + pz * sc) for px, pz in CROWN]
        mk("Brand_JaKing_Crown_%s" % sn, prism(cr, *ys), "11", "cyan", bevel=0)

def reactor(c, r, half, sides_y, name="Reactor"):
    """Glowing core with counter-rotating containment rings behind a glass window on each side.
    c=(x,z) centre, r=window radius, half=core half length, sides_y=bezel Y."""
    cx, cz = c
    mk(name + "_Core", cyl((cx, 0, cz), r * 0.5, half * 2, "Y", 32), "05", "core", bevel=0.0008)
    for i, (yy, rr) in enumerate([(-half * 0.55, r * 0.86), (0.0, r * 0.76), (half * 0.55, r * 0.86)]):
        g = ring((cx, yy, cz), rr, rr * 0.82, 0.004, "Y", 40)
        for k in range(6):
            a = 2 * pi * k / 6 + i * 0.5
            box((cx + rr * 0.72 * cos(a), yy, cz + rr * 0.72 * sin(a)), (rr * 0.28, 0.004, rr * 0.16), rot=Matrix.Rotation(-a, 4, 'Y'), bm=g)
        ob = mk("%s_ContainmentRing_%d" % (name, i), g, "05", "alu", bevel=0.0004, seg=1)
        recenter(ob, (cx, yy, cz)); ob["spin"] = 1.0 if i != 1 else -2.0
    for s, sn in SIDES:
        mk("%s_WindowBezel_%s" % (name, sn), ring((cx, s * (sides_y + 0.0012), cz), r * 1.28, r * 0.92, 0.004, "Y", 48), "05", "alu", bevel=0.0008)
        mk("%s_WindowGlass_%s" % (name, sn), cyl((cx, s * (sides_y - 0.0015), cz), r * 0.94, 0.0012, "Y", 48), "05", "glass", bevel=0)


def holo_display(c, w=0.096, h=0.060, nxy=(0.25, 0.97), projector=None):
    if projector:
        mk("Holo_Projector_Base", cyl(projector, 0.0090, 0.0060, "Z", 24), "10", "graphite", bevel=0.0008)
        mk("Holo_Projector_Lens", cyl((projector[0], projector[1], projector[2] + 0.0037), 0.0060, 0.0016, "Z", 24), "05", "cyan", bevel=0)
    hc = Vector(c); n = Vector((nxy[0], nxy[1], 0)).normalized(); hy = Vector((0, 0, 1)); hx = hy.cross(n)
    hs = []
    for side, nm in ((1, "Holo_AmmoDisplay"), (-1, "Holo_AmmoDisplay_Back")):
        bm = bmesh.new()
        vs = [bm.verts.new(hc + n * (0.0008 * side) + hx * side * sx * w / 2 + hy * sy * h / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = bm.faces.new(vs); uv = bm.loops.layers.uv.new("UVMap")
        for lp, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = co
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nm, me); COL["10"].objects.link(o)
        me.materials.append(MAT["holo"]); o["mat"] = "holo"; o.visible_shadow = False
        hs.append(o)
    hs[1].parent = hs[0]; hs[0]["holo"] = 1
    return hs[0]


def muzzle_fx(x, z, r=0.02, y=0.0, count=320):
    src_col = bpy.data.collections.get("FX_Source")
    if not src_col:
        src_col = bpy.data.collections.new("FX_Source"); COL["12"].children.link(src_col)
        sb = bmesh.new(); bmesh.ops.create_icosphere(sb, subdivisions=1, radius=1.0)
        sme = bpy.data.meshes.new("FX_Spark"); sb.to_mesh(sme); sb.free()
        spark = bpy.data.objects.new("FX_Spark", sme); src_col.objects.link(spark)
        sme.materials.append(MAT["core"]); spark["mat"] = "core"; spark.location = (0, 0, -5)
    spark = bpy.data.objects["FX_Spark"]
    eb = bmesh.new()
    bmesh.ops.create_circle(eb, cap_ends=True, segments=16, radius=r, matrix=T((x, y, z)) @ AX["X"])
    eme = bpy.data.meshes.new("FX_MuzzleEmitter"); eb.to_mesh(eme); eb.free()
    emit = bpy.data.objects.new("FX_MuzzleEmitter", eme); COL["12"].objects.link(emit); emit["fx"] = 1
    pm = emit.modifiers.new("EnergySparks", 'PARTICLE_SYSTEM'); ps = pm.particle_system.settings
    ps.count = count; ps.frame_start = -40; ps.frame_end = 120; ps.lifetime = 34; ps.lifetime_random = 0.6
    ps.emit_from = 'FACE'; ps.normal_factor = 0.22; ps.factor_random = 0.10; ps.brownian_factor = 0.35
    ps.effector_weights.gravity = 0.0
    ps.render_type = 'OBJECT'; ps.instance_object = spark; ps.particle_size = 0.0016; ps.size_random = 0.75
    emit.show_instancer_for_render = False; emit.show_instancer_for_viewport = False


def _lin(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return
    try:
        fcs = list(ad.action.fcurves)
    except AttributeError:
        fcs = []
        for layer in ad.action.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    fcs.extend(bag.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


def finalize():
    """120-frame loop: spinning parts, louvres, actuators, energy pulses, hologram flicker. Saves the .blend."""
    for ob in list(bpy.data.objects):
        if "spin" in ob:
            ax = int(ob.get("spin_axis", 1))
            for fr, turns in ((1, 0.0), (121, round(2 * ob["spin"]))):
                e = [0.0, 0.0, 0.0]; e[ax] = 2 * pi * turns
                ob.rotation_euler = e; ob.keyframe_insert("rotation_euler", frame=fr)
            ob.rotation_euler = (0, 0, 0); _lin(ob)
        if "louvre" in ob:
            ph = int(ob["louvre"]) * 4
            for fr, ang in ((1, 0), (20 + ph, 0), (40 + ph, 55), (80 + ph, 55), (100 + ph, 0), (121, 0)):
                ob.rotation_euler = (rad(ang) * ob["side"], 0, 0); ob.keyframe_insert("rotation_euler", frame=fr)
            ob.rotation_euler = (0, 0, 0)
        if "stroke" in ob:
            x0 = ob.location.x
            for fr, dx in ((1, 0), (30, -ob["stroke"]), (61, 0), (90, -ob["stroke"]), (121, 0)):
                ob.location.x = x0 + dx; ob.keyframe_insert("location", frame=fr)
            ob.location.x = x0
        if "holo" in ob:
            z0 = ob.location.z
            for fr, dz in ((1, 0), (31, 0.0025), (61, 0), (91, -0.0025), (121, 0)):
                ob.location.z = z0 + dz; ob.keyframe_insert("location", frame=fr)
            ob.location.z = z0
    for key, frames in (("cyan", ((1, 0.0), (121, 4 * pi))), ("core", ((1, 0.0), (121, 8 * pi)))):
        nt = MAT[key].node_tree
        for fr, v in frames:
            nt.nodes["PULSE_T"].outputs[0].default_value = v
            nt.keyframe_insert('nodes["PULSE_T"].outputs[0].default_value', frame=fr)
        _lin(nt)
    nt = MAT["holo"].node_tree
    for fr, v in ((1, 1.0), (14, 1.0), (15, 0.35), (17, 1.0), (58, 1.0), (60, 0.55), (62, 1.0), (96, 0.9), (97, 0.3), (99, 1.0), (121, 1.0)):
        nt.nodes["PULSE_T"].outputs[0].default_value = v
        nt.keyframe_insert('nodes["PULSE_T"].outputs[0].default_value', frame=fr)
    scene.frame_set(1)
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("BUILT", CFG["file"], "parts:", len([o for o in bpy.data.objects if o.type == 'MESH']))


def plate_bolts(name, plates, y, inset=0.0075, r=0.0022):
    for s, sn in SIDES:
        fb = bmesh.new()
        for pts in plates:
            cxp = sum(p[0] for p in pts) / len(pts); czp = sum(p[1] for p in pts) / len(pts)
            for (px, pz) in pts:
                v = Vector((cxp - px, czp - pz)).normalized() * inset
                ring((px + v.x, s * (y + 0.0003), pz + v.y), r, r * 0.45, 0.0012, "Y", 6, bm=fb)
        mk("%s_%s" % (name, sn), fb, "09", "graphite", bevel=0)


def grip(name, top, bot, w, t, grooves=7):
    """Graphite grip spine with grooved rubber side panels, between two (x,z) points."""
    mk(name + "_Spine", beam(top, bot, w, t, ext=0.003), "03", "graphite", bevel=0.003, seg=3)
    a = Vector((top[0], 0, top[1])); b = Vector((bot[0], 0, bot[1]))
    q = (b - a).normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
    for s, sn in SIDES:
        gp = box((a + b) / 2 + Vector((0, s * (t / 2 + 0.001), 0)), ((b - a).length * 0.80, 0.004, w * 0.86), rot=q)
        cuts = [box(a + (b - a) * (0.2 + 0.6 * i / max(grooves - 1, 1)) + Vector((0, s * (t / 2 + 0.0035), 0)), (0.003, 0.004, w * 1.4), rot=q) for i in range(grooves)]
        mk("%s_Panel_%s" % (name, sn), gp, "03", "rubber", bevel=0.0012, cutters=cuts)


def trigger(x, z, guard):
    tb = prism([(x - 0.005, z), (x + 0.005, z), (x + 0.002, z - 0.016), (x + 0.007, z - 0.032), (x + 0.001, z - 0.034), (x - 0.006, z - 0.018)], -0.0045, 0.0045)
    tr = mk("Trigger_Blade", tb, "01", "alu", bevel=0.0008); recenter(tr, (x, 0, z))
    g = None
    for p1, p2 in zip(guard[:-1], guard[1:]):
        g = beam(p1, p2, 0.006, 0.014, bm=g, ext=0.003)
    mk("Trigger_Guard", g, "01", "graphite", bevel=0.0012)


def louvres(slots, y, pocket_y=None):
    """slots: list of (x0, x1, z). Returns plate cutters factory + builds animated slats per side."""
    for s, sn in SIDES:
        for i, (x0, x1, z) in enumerate(slots):
            lv = mk("Vent_Louvre_%s_%d" % (sn, i), box(((x0 + x1) / 2, s * y, z), (x1 - x0 - 0.002, 0.0012, 0.0050)), "07", "graphite", bevel=0.0003, seg=1)
            recenter(lv, ((x0 + x1) / 2, s * y, z)); lv["louvre"] = float(i); lv["side"] = float(s)


def slot_cutters(slots, ym):
    return [box(((x0 + x1) / 2, ym, z), (x1 - x0, 0.03, 0.0048)) for (x0, x1, z) in slots]

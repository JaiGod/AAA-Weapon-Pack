
# KT-1 "Raijin" katana - Jaking Armory (traditional tachi-zukuri geometry, real sori)
from wlib import *
from wlib import _node, _math, _maprange, _noise, _mixc, _mixf

L = 0.705            # nagasa (blade length, habaki to tip)
SORI = 0.018         # curvature depth
K = 4 * SORI / (L * L)
YOK = 0.94           # yokote (kissaki boundary) as fraction of L
W0, WY = 0.031, 0.0225
T_TAB = [(0.0, 0.0072), (YOK * L, 0.0052), (L, 0.0010)]

def section(x):
    u = x / L
    t = interp(T_TAB, max(x, 0.0))
    if u <= YOK:
        w = W0 + (WY - W0) * max(u, 0.0) / YOK
        zt, ze, peak = w / 2, -w / 2, 1.0
    else:
        s = min((u - YOK) / (1 - YOK), 1.0)
        ztip = WY / 2 - 0.35 * WY
        zt = WY / 2 - (WY / 2 - ztip) * s * s
        ze = ztip - (ztip + WY / 2) * math.sqrt(max(1 - s * s, 0.0))
        peak = 1 - s
    zsh = zt - 0.28 * (zt - ze)
    return [(0.0, zt + 0.0012 * peak), (0.40 * t, zt), (t / 2, zsh), (0.00012, ze), (-0.00012, ze), (-t / 2, zsh), (-0.40 * t, zt)]

def place(x, y, dz):
    xc = max(x, 0.0)
    phi = math.atan(2 * K * xc)
    return (x - dz * math.sin(phi), y, K * xc * xc + dz * math.cos(phi))

def blade_rings():
    xs = [-0.006] + [L * (i / 60.0) * YOK for i in range(0, 61)] + [L * (YOK + (1 - YOK) * i / 14.0) for i in range(1, 14)]
    rings = [[place(x, y, z) for (y, z) in section(x)] for x in xs]
    zt = WY / 2 - 0.35 * WY
    rings.append([place(L, 0.0, zt)])
    return rings

def katana_steel():
    name = 'M_KT1_Tamahagane'
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputMaterial', 1400, 0)
    bs = _node(nt, 'ShaderNodeBsdfPrincipled', 1100, 0)
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    tc = _node(nt, 'ShaderNodeTexCoord', -1600, 0)
    sep = _node(nt, 'ShaderNodeSeparateXYZ', -1400, 0)
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    X, Z = sep.outputs['X'], sep.outputs['Z']
    edge = _math(nt, 'SUBTRACT', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', X, X, -1200, 100), K, -1050, 100),
                 _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', W0, _math(nt, 'MULTIPLY', X, (W0 - WY) / (YOK * L), -1200, -100), -1050, -100), 0.5, -900, -100), -750, 0)
    rel = _math(nt, 'SUBTRACT', Z, edge, -600, 0)
    width = _math(nt, 'SUBTRACT', W0, _math(nt, 'MULTIPLY', X, (W0 - WY) / (YOK * L), -1200, -300), -1050, -300)
    nz = _noise(nt, tc.outputs['Object'], 28.0, 4, 0.55, -1200, -500)
    wave = _math(nt, 'ADD', _math(nt, 'MULTIPLY', _math(nt, 'SINE', _math(nt, 'MULTIPLY', X, 150.0, -1050, -650), None, -900, -650), 0.0016, -750, -650),
                 _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', nz.outputs['Fac'], 0.5, -1050, -500), 0.0040, -900, -500), -600, -550)
    thr = _math(nt, 'ADD', _math(nt, 'MULTIPLY', width, 0.30, -900, -300), wave, -450, -350)
    ham = _maprange(nt, _math(nt, 'SUBTRACT', rel, thr, -300, -100), 0.0006, -0.0006, 0.0, 1.0, -150, -100)
    # forging grain (hada) stretched along the blade
    gm = _node(nt, 'ShaderNodeMapping', -1200, 400)
    nt.links.new(tc.outputs['Object'], gm.inputs['Vector'])
    gm.inputs['Scale'].default_value = (6.0, 260.0, 260.0)
    gn = _noise(nt, gm.outputs[0], 1.0, 10, 0.7, -1000, 400, dist=1.5)
    grain = _maprange(nt, gn.outputs['Fac'], 0.35, 0.65, -1.0, 1.0, -800, 400)
    col = _mixc(nt, ham, (0.30, 0.31, 0.33), (0.80, 0.80, 0.82), 'MIX', 100, 300)
    col = _mixc(nt, _math(nt, 'MULTIPLY', _math(nt, 'ABSOLUTE', grain, None, -600, 500), 0.12, -450, 500), col, (0.18, 0.18, 0.19), 'MIX', 300, 300)
    nt.links.new(col, bs.inputs['Base Color'])
    rough = _mixf(nt, ham, 0.11, 0.36, 100, 0)
    rough = _math(nt, 'ADD', rough, _math(nt, 'MULTIPLY', grain, 0.035, -450, 300), 300, 0)
    nt.links.new(rough, bs.inputs['Roughness'])
    nt.links.new(_mixf(nt, ham, 1.0, 0.88, 100, -150), bs.inputs['Metallic'])
    bump = _node(nt, 'ShaderNodeBump', 800, -300)
    bump.inputs['Strength'].default_value = 0.15; bump.inputs['Distance'].default_value = 0.0001
    nt.links.new(gn.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Anisotropic'].default_value = 0.35
    return m

def build(M):
    root = begin_weapon("KT1_Raijin")
    brass = M['brass']
    iron = pbr('M_KT1_Iron_Patina', (0.035, 0.030, 0.026), 0.75, 0.55, wear=0.35, bare=(0.45, 0.32, 0.22), scratch=0.15, micro=0.5, seed=81)
    same = pbr('M_KT1_Samegawa', (0.80, 0.78, 0.70), 0.0, 0.62, wear=0.1, bare=(0.9, 0.88, 0.82), bare_metal=0.0, stipple=1.0, micro=0.9, dirt=0.6, seed=82)
    ito = pbr('M_KT1_Ito_Silk', (0.012, 0.012, 0.016), 0.0, 0.72, wear=0.15, bare=(0.05, 0.05, 0.06), bare_metal=0.0, bare_rough=0.6, micro=0.8, scratch=0.0, seed=83)
    bamboo = pbr('M_KT1_Bamboo', (0.50, 0.37, 0.18), 0.0, 0.55, wear=0.1, bare=(0.6, 0.5, 0.3), bare_metal=0.0, seed=84)
    gold = pbr('M_KT1_Gold', (0.85, 0.62, 0.22), 1.0, 0.22, wear=0.15, bare=(0.95, 0.75, 0.35), dirt=0.6, seed=85)

    # ---------------- blade
    loft("Blade", blade_rings(), mat=katana_steel(), bevel=0.0001, segs=1, angle=8, sharp=6)

    # ---------------- koshirae (mounts) along -X
    prism("Habaki", fillet([(-0.0058, 0.0178), (0.0058, 0.0178), (0.0064, 0.0020), (0.0060, -0.0060), (0.0022, -0.0178), (-0.0022, -0.0178), (-0.0060, -0.0060), (-0.0064, 0.0020)],
                           0.0016, 3), 0.032, loc=(0, 0, 0), plane='YZ', center=False, taper=0.93, mat=brass, bevel=0.0006, segs=2)
    def oval(a, b, n=48):
        return [(a * cos(2 * pi * i / n), b * sin(2 * pi * i / n)) for i in range(n)]
    for nm, x0 in (("Seppa_Front", -0.0016), ("Seppa_Rear", -0.0112)):
        prism(nm, oval(0.0155, 0.0225), 0.0016, loc=(x0, 0, 0), plane='YZ', center=False, mat=brass, bevel=0.0003, segs=1)
    holes = [('cyl', 0.0034, 0.03, (-0.006, 0.027 * cos(radians(a)), 0.027 * sin(radians(a))), 'X', 18) for a in range(0, 360, 45) if a % 90]
    holes += [('box', (0.03, 0.006, 0.020), (-0.006, s * 0.027, 0.0), (0, 0, s * 0)) for s in (1, -1)]
    prism("Tsuba", oval(0.0365, 0.0395, 64), 0.0080, loc=(-0.0096, 0, 0), plane='YZ', center=False, mat=iron, bevel=0.0007, segs=2,
          cut=cutters("tsuba_cut", holes))
    lathe("Tsuba_Rim_F", [(-0.0018, 0.0350), (-0.0018, 0.0395), (-0.0010, 0.0395), (-0.0010, 0.0350)], segs=64, closed=True, mat=iron, bevel=0.0003)
    rim = bpy.data.objects["Tsuba_Rim_F"]; rim.scale = (1, 0.925, 1)
    lathe("Fuchi", [(-0.0250, 0.0001), (-0.0250, 0.0150), (-0.0125, 0.0156), (-0.0112, 0.0148), (-0.0112, 0.0001)], segs=40, mat=gold, bevel=0.0005).scale = (1, 0.74, 1)
    lathe("Tsuka_Core", [(-0.2700, 0.0001), (-0.2700, 0.0136), (-0.1450, 0.0146), (-0.0250, 0.0137), (-0.0250, 0.0001)], segs=40, mat=same, bevel=0.0004).scale = (1, 0.74, 1)
    lathe("Kashira", [(-0.2880, 0.0001), (-0.2880, 0.0095), (-0.2855, 0.0128), (-0.2790, 0.0143), (-0.2695, 0.0143), (-0.2695, 0.0001)], segs=40, mat=gold, bevel=0.0005).scale = (1, 0.74, 1)
    # ito: two counter-wound flat silk ribbons forming the hishigami diamond windows
    x0, x1, turns, RW, RT = -0.262, -0.031, 8, 0.0105, 0.0016
    for hand, nm in ((1, "Ito_A"), (-1, "Ito_B")):
        rings = []
        N = turns * 24
        for i in range(N + 1):
            f = i / N
            x = x0 + (x1 - x0) * f
            th = hand * 2 * pi * turns * f + pi / 2
            r = 0.0148 - 0.0010 * (2 * abs(f - 0.5)) ** 2 + RT / 2 + 0.0001 * hand
            n = Vector((0.0, cos(th), sin(th)))
            tng = Vector(((x1 - x0) / N, -r * sin(th) * hand * 2 * pi * turns / N, r * cos(th) * hand * 2 * pi * turns / N)).normalized()
            bn = tng.cross(n).normalized()
            c = Vector((x, r * cos(th), r * sin(th)))
            rings.append([tuple(c + bn * (RW / 2) * sx + n * (RT / 2) * sy) for (sx, sy) in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
        loft(nm, rings, mat=ito, bevel=0.0004, segs=2, angle=30, sharp=40).scale = (1, 0.74, 1)
    # menuki: gold thunder-bolt ornaments (Raijin, the thunder god) under the wrap
    bolt = [(-0.152, 0.0060), (-0.132, 0.0010), (-0.138, 0.0010), (-0.118, -0.0065), (-0.140, -0.0005), (-0.134, -0.0005), (-0.156, 0.0060)]
    for s in (1, -1):
        prism("Menuki_%s" % ("L" if s > 0 else "R"), fillet(bolt, 0.0008, 2), 0.0030, loc=(0, s * 0.0110, 0), mat=gold, bevel=0.0005, segs=2)
    cyl("Mekugi", 0.0024, 0.0250, (-0.0420, -0.0125, 0.0), axis='Y', segs=16, mat=bamboo, bevel=0.0003)
    text("Mark_Habaki", "JK", 0.0060, (0.0160, -0.0063, 0.0040), rot=(90, 0, 0), mat=iron)
    return root

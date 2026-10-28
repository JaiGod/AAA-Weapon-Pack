
# CK-7 "Fang" fixed-blade combat knife - Jaking Armory
from wlib import *

SPINE = [(0.000, 0.0145), (0.105, 0.0145), (0.125, 0.0127), (0.150, 0.0085), (0.170, 0.0042), (0.1835, 0.0005)]
EDGE = [(0.000, -0.0095), (0.011, -0.0095), (0.017, -0.0126), (0.110, -0.0128), (0.140, -0.0110), (0.160, -0.0075), (0.175, -0.0030), (0.1835, 0.0005)]
THICK = [(0.000, 0.0048), (0.100, 0.0048), (0.150, 0.0030), (0.1835, 0.0006)]
TIP = 0.1835

def blade_rings():
    xs = [-0.004, 0.0, 0.006, 0.0105, 0.0115, 0.013, 0.015, 0.017, 0.020]
    xs += [0.020 + i * 0.010 for i in range(1, 9)]          # 0.03 .. 0.10
    xs += [0.100 + i * 0.006 for i in range(1, 14)]         # .. 0.178
    xs += [0.180, 0.1820]
    rings = []
    for x in xs:
        zs, ze, t = interp(SPINE, x), interp(EDGE, x), interp(THICK, x)
        sharp = min(max((x - 0.0115) / 0.0055, 0.0), 1.0)    # ricasso -> sharpened
        e = t / 2 * (1 - sharp) + 0.00012 * sharp
        zg = ze + (zs - ze) * (0.78 * sharp + 1.0 * (1 - sharp)) - 0.0004 * (1 - sharp)
        h = t / 2
        rings.append([(x, h, zs), (x, h, zg), (x, e, ze), (x, -e, ze), (x, -h, zg), (x, -h, zs)])
    rings.append([(TIP, 0.0, 0.0005)])
    return rings

def build(M):
    root = begin_weapon("CK7_Fang")
    ST = M['steel']
    dlc = pbr('M_CK7_DLC_Steel', (0.030, 0.030, 0.032), 0.9, 0.30, wear=0.35, bare=(0.72, 0.72, 0.73), bare_rough=0.18, brushed=0.06, aniso=0.4, scratch=0.45, seed=71)
    g10 = pbr('M_CK7_G10', (0.016, 0.020, 0.013), 0.0, 0.64, wear=0.35, bare=(0.12, 0.14, 0.10), bare_metal=0.0, bare_rough=0.45, micro=0.7, stipple=0.45, seed=72)
    iron = M['dark']

    # ---------------- blade
    cut = cutters("blade_cut", [('box', (0.078, 0.0016, 0.0022), (0.064, 0.0024, 0.0118), (0, 0, 0))] +                         # fuller (left)
                  [('box', (0.0011, 0.010, 0.0016), (0.089 + i * 0.0026, 0, 0.0145), (0, 0, 0)) for i in range(7)])               # thumb jimping
    loft("Blade", blade_rings(), mat=dlc, bevel=0.00012, segs=1, angle=8, sharp=6, cut=cut)
    text("Mark_Blade", "JAKING ARMORY  CK-7", 0.0026, (0.060, -0.0025, 0.0118), mat=M['engrave'])

    # ---------------- guard
    guard = fillet([(-0.0120, 0.0190), (0.0120, 0.0190), (0.0125, 0.0050), (0.0105, -0.0240), (0.0065, -0.0310), (-0.0065, -0.0310), (-0.0105, -0.0240), (-0.0125, 0.0050)], 0.0035, 3)
    prism("Guard", guard, 0.0060, loc=(-0.0030, 0, 0), plane='YZ', mat=iron, bevel=0.0008, segs=2)
    box("Guard_Ferrule", (0.010, 0.0215, 0.028), (-0.011, 0, -0.0005), mat=iron, bevel=0.0012, segs=2)

    # ---------------- handle (textured G10 scales on a full tang)
    hp = fillet([(-0.016, 0.0130, 0.002), (-0.040, 0.0138, 0.02), (-0.080, 0.0142, 0.02), (-0.108, 0.0135, 0.008), (-0.120, 0.0105, 0.006), (-0.124, 0.0000, 0.006),
                 (-0.121, -0.0120, 0.006), (-0.110, -0.0165, 0.006), (-0.096, -0.0145, 0.006), (-0.085, -0.0175, 0.006), (-0.071, -0.0145, 0.006),
                 (-0.058, -0.0182, 0.006), (-0.044, -0.0138, 0.006), (-0.030, -0.0188, 0.006), (-0.017, -0.0148, 0.004)], 0.004, 3)
    lan = cutters("lanyard_cut", [('cyl', 0.0034, 0.05, (-0.1115, 0, 0.0010), 'Y', 24)])
    prism("Tang", hp, 0.0050, mat=iron, bevel=0.0004, cut=lan)
    for s in (1, -1):
        prism("Scale_%s" % ("L" if s > 0 else "R"), hp, 0.0080, loc=(0, s * 0.0065, 0), mat=g10, bevel=0.0022, segs=3, angle=30,
              cut=cutters("scale_cut_%d" % (s + 1), [('cyl', 0.0034, 0.05, (-0.1115, 0, 0.0010), 'Y', 24),
                                                     ('box', (0.020, 0.010, 0.040), (-0.128, s * 0.0065, 0), (0, 0, 0))]))
        for x in (-0.030, -0.074):
            screw("Scale_Bolt_%s_%d" % ("L" if s > 0 else "R", int(-x * 1000)), (x, s * 0.0105, -0.0010), axis=('Y' if s > 0 else '-Y'), r=0.0030, mat=ST)
    tube("Lanyard_Tube", 0.0040, 0.0032, 0.0212, (-0.1115, -0.0106, 0.0010), axis='Y', segs=24, mat=ST, bevel=0.0002)
    lathe("Pommel", [(-0.1180, 0.0001), (-0.1180, 0.0095), (-0.1240, 0.0098), (-0.1310, 0.0080), (-0.1355, 0.0045), (-0.1365, 0.0001)], segs=32, mat=iron, bevel=0.0005,
          cut=cutters("pommel_cut", [('box', (0.006, 0.004, 0.030), (-0.134, 0, 0), (0, 0, 0)), ('box', (0.006, 0.030, 0.004), (-0.134, 0, 0), (0, 0, 0))]))
    return root

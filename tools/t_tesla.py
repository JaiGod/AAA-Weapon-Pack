# t_tesla.py - "TESLA SHOCKER" chain-lightning tower (Outbreak Zero TD)
# Real substation hardware (ribbed ceramic insulators, copper coil, aluminium toroid, capacitor bank)
# + Genesis containment glow and live arcs.
from math import degrees
from wlib import *
from t_common import *

THEME = "cool"


def torus(name, R, r, loc, segs=64, ring=20, mat=None):
    prof = [(r * sin(2 * pi * i / ring), R + r * cos(2 * pi * i / ring)) for i in range(ring)]
    return lathe(name, prof, loc, axis='Z', segs=segs, closed=True, mat=mat, bevel=0)


def bolt(name, a, b, jag, n, mat, r=0.006, seed=1):
    import random
    rnd = random.Random(seed)
    a, b = Vector(a), Vector(b)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t)
        if 0 < i < n:
            p += Vector((rnd.uniform(-jag, jag), rnd.uniform(-jag, jag), rnd.uniform(-jag, jag)))
        pts.append(p)
    return pipe(name, pts, r, smooth=False, mat=mat)


def build(M):
    tmats(M)
    begin_weapon("tesla")
    pad(M, r=1.15)
    # ---------------- cabinet
    group("cabinet")
    box("Cabinet", (0.9, 0.9, 0.5), (0, 0, 0.25), mat=M['od'], bevel=0.008,
        cut=cutters("CabVents", [('box', (0.5, 0.06, 0.02), (0.0, -0.45, 0.12 + i * 0.05)) for i in range(5)] +
                    [('box', (0.06, 0.5, 0.02), (0.45, 0.0, 0.12 + i * 0.05)) for i in range(5)]))
    box("CabPlinth", (0.98, 0.98, 0.05), (0, 0, 0.025), mat=M['steel'], bevel=0.004)
    box("CabLid", (0.96, 0.96, 0.04), (0, 0, 0.52), mat=M['steel'], bevel=0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            screw("LidBolt%d%d" % (sx, sy), (sx * 0.43, sy * 0.43, 0.542), axis='Z', r=0.012, mat=M['brushed'])
    box("Sign", (0.3, 0.004, 0.18), (-0.22, -0.452, 0.36), mat=M['hazard'], bevel=0.001)
    text("SignTxt", "DANGER", 0.045, (-0.22, -0.4545, 0.39), rot=(90, 0, 0), mat=M['dark'])
    text("SignTxt2", "HIGH VOLTAGE", 0.03, (-0.22, -0.4545, 0.33), rot=(90, 0, 0), mat=M['dark'])
    text("Plate", "GENESIS  ARC-9  //  480 kV", 0.026, (0.18, -0.4525, 0.46), rot=(90, 0, 0), mat=M['engrave'])
    # beacon
    cyl("BeaconBase", 0.04, 0.03, (0.36, 0.36, 0.54), axis='Z', segs=24, mat=M['dark'], bevel=0.002)
    lathe("Beacon", [(0, 0.035), (0.05, 0.035), (0.07, 0.02), (0.075, 0.0)], (0.36, 0.36, 0.57), axis='Z', segs=24, mat=M['amber'], bevel=0)
    # capacitor bank
    group("caps")
    for i in range(4):
        a = radians(45 + i * 90)
        x, y = cos(a) * 0.62, sin(a) * 0.62
        cyl("CapPlinth%d" % i, 0.13, 0.04, (x, y, 0.0), axis='Z', segs=32, mat=M['steel'], bevel=0.004)
        cyl("Cap%d" % i, 0.1, 0.55, (x, y, 0.04), axis='Z', segs=40, mat=M['white'], bevel=0.004)
        tube("CapBand%d" % i, 0.103, 0.098, 0.03, (x, y, 0.42), axis='Z', segs=40, mat=M['cyan'], bevel=0)
        cyl("CapTerm%d" % i, 0.03, 0.06, (x, y, 0.59), axis='Z', segs=16, mat=M['copper'], bevel=0.002)
        pipe("CapCable%d" % i, [(x, y, 0.65), (x * 0.8, y * 0.8, 0.72), (x * 0.55, y * 0.55, 0.62), (x * 0.4, y * 0.4, 0.545)], 0.014, mat=M['cable'])
    # ---------------- insulator stack (ribbed sheds)
    group("insulator")
    prof = [(0, 0.11)]
    z = 0.0
    for k in range(9):
        prof += [(z + 0.012, 0.11), (z + 0.02, 0.2), (z + 0.03, 0.2), (z + 0.05, 0.11)]
        z += 0.075
    prof += [(z + 0.02, 0.11)]
    lathe("Insulator", prof, (0, 0, 0.56), axis='Z', segs=48, mat=M['ceramic'], bevel=0)
    tube("FlangeLow", 0.16, 0.0, 0.03, (0, 0, 0.54), axis='Z', segs=48, mat=M['brushed'], bevel=0.003)
    zc = 0.56 + z + 0.02
    tube("FlangeHigh", 0.16, 0.0, 0.03, (0, 0, zc), axis='Z', segs=48, mat=M['brushed'], bevel=0.003)
    for i in range(8):
        a = radians(i * 45)
        screw("FlangeBolt%d" % i, (cos(a) * 0.135, sin(a) * 0.135, 0.57), axis='Z', r=0.008, mat=M['steel'])
        screw("FlangeBoltH%d" % i, (cos(a) * 0.135, sin(a) * 0.135, zc + 0.03), axis='Z', r=0.008, mat=M['steel'])
    # ---------------- secondary coil
    group("coil")
    zc += 0.03
    cyl("CoilForm", 0.13, 0.7, (0, 0, zc), axis='Z', segs=48, mat=M['white'], bevel=0.003)
    h = [(p[1], p[2], zc + 0.03 + p[0]) for p in helix(0.137, 0.018, 0.64, 28)]
    pipe("CoilWire", h, 0.006, smooth=False, mat=M['copper'])
    for i in range(6):
        a = radians(i * 60)
        box("CoilRib%d" % i, (0.018, 0.018, 0.7), (cos(a) * 0.15, sin(a) * 0.15, zc + 0.35), rot=(0, 0, i * 60), mat=M['dark'], bevel=0.002)
    tube("CoilGlowRing", 0.16, 0.155, 0.01, (0, 0, zc + 0.1), axis='Z', segs=48, mat=M['cyan'], bevel=0)
    tube("CoilGlowRing2", 0.16, 0.155, 0.01, (0, 0, zc + 0.58), axis='Z', segs=48, mat=M['cyan'], bevel=0)
    # ---------------- toroid top-load
    group("toroid")
    zt = zc + 0.78
    cyl("TopPost", 0.04, 0.1, (0, 0, zc + 0.7), axis='Z', segs=24, mat=M['brushed'], bevel=0.002)
    torus("Toroid", 0.36, 0.11, (0, 0, zt), mat=M['chrome'])
    lathe("ToroidCap", [(0, 0.27), (0.03, 0.26), (0.05, 0.15), (0.055, 0.0)], (0, 0, zt - 0.02), axis='Z', segs=64, mat=M['chrome'], bevel=0)
    tube("ToroidGlow", 0.4725, 0.46, 0.014, (0, 0, zt - 0.007), axis='Z', segs=64, mat=M['cyan'], bevel=0)
    cyl("BreakoutPoint", 0.012, 0.12, (0.47, 0, zt), axis='X', segs=12, mat=M['chrome'])
    lathe("BreakoutBall", [(0, 0.0), (0.02, 0.022), (0.04, 0.0)], (0.58, 0, zt), axis='X', segs=20, mat=M['chrome'], bevel=0)
    # ---------------- live arcs
    group("arcs")
    bolt("Arc0", (0.62, 0, zt), (1.15, 0.25, zt - 0.5), 0.06, 9, M['violet'], 0.007, seed=3)
    bolt("Arc1", (0.62, 0, zt), (1.05, -0.35, zt - 0.2), 0.05, 8, M['cyan'], 0.006, seed=9)
    bolt("Arc2", (-0.3, 0.3, zt + 0.08), (-0.55, 0.55, zt + 0.45), 0.05, 7, M['cyan'], 0.005, seed=5)
    bolt("Arc3", (0.0, -0.46, zt), (0.1, -0.72, zt - 0.3), 0.04, 6, M['violet'], 0.004, seed=12)

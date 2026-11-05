# t_piston.py - "V4 PISTON CANNON" (Outbreak Zero TD)
# A short heavy cannon driven by a V4 gas-piston engine: 4 finned cylinders in two banks, chrome
# piston rods, 4 brass gas valves, intake manifold into the breech, flywheel, exhaust stacks, CO2 tanks.
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"
HERO = (0.75, 1, -0.38)  # rear 3/4: show off the engine


def build(M):
    tmats(M)
    M['redpaint'] = pbr('M_Paint_Red', (0.32, 0.03, 0.02), 0.0, 0.35, wear=0.45, bare=(0.35, 0.35, 0.36), scratch=0.4, dirt=0.5, coat=0.3, seed=41)
    M['gas'] = pbr('M_Paint_GasGreen', (0.04, 0.12, 0.05), 0.0, 0.4, wear=0.4, bare=(0.4, 0.4, 0.4), scratch=0.4, dirt=0.5, seed=42)
    begin_weapon("piston")
    pad(M, r=1.3)
    brass(M, n=10, center=(0.5, -0.55), spread=0.25, case_r=0.03, case_l=0.12)
    B = 0.006
    # ---------------- turret base
    group("base")
    cyl("BaseDrum", 0.48, 0.16, (0, 0, 0), axis='Z', segs=64, mat=M['steel'], bevel=B)
    tube("YawRing", 0.5, 0.42, 0.05, (0, 0, 0.16), axis='Z', segs=64, mat=M['brushed'], bevel=0.003)
    for i in range(16):
        a = radians(i * 22.5)
        screw("YawBolt%d" % i, (cos(a) * 0.46, sin(a) * 0.46, 0.21), axis='Z', r=0.012, mat=M['steel'])
    box("Deck", (1.2, 0.86, 0.08), (-0.05, 0, 0.25), mat=M['tan'], bevel=B)
    box("DeckPlate", (1.16, 0.82, 0.006), (-0.05, 0, 0.292), mat=M['steel'], bevel=0.001)
    for sy in (-1, 1):
        prism("Cheek%d" % sy, [(-0.3, 0.0), (0.38, 0.0), (0.3, 0.42), (0.02, 0.62), (-0.2, 0.5)], 0.05,
              (0.1, sy * 0.27, 0.29), plane='XZ', mat=M['tan'], bevel=B,
              cut=cutters("CheekHole%d" % sy, [('cyl', 0.07, 0.1, (0.0, sy * 0.27, 0.62), 'Y', 28)]))
        cyl("Trunnion%d" % sy, 0.09, 0.08, (0.12, sy * 0.25 - 0.04, 0.75), axis='Y', segs=40, mat=M['brushed'], bevel=0.004)
    # ---------------- cannon
    group("cannon")
    box("Breech", (0.42, 0.44, 0.38), (0.12, 0, 0.75), mat=M['gunmetal'], bevel=0.012)
    box("BreechBlock", (0.12, 0.3, 0.3), (-0.12, 0, 0.75), mat=M['steel'], bevel=0.01)
    cyl("Barrel", 0.085, 1.45, (0.33, 0, 0.78), axis='X', segs=48, r2=0.075, mat=M['gunmetal'], bevel=0.003)
    for k, x in enumerate((0.36, 0.6, 0.9, 1.2)):
        tube("Band%d" % k, 0.1, 0.07, 0.05, (x, 0, 0.78), axis='X', segs=48, mat=M['steel'], bevel=0.004)
    lathe("Muzzle", [(0, 0.06), (0, 0.1), (0.04, 0.115), (0.2, 0.115), (0.22, 0.1), (0.22, 0.06)], (1.76, 0, 0.78), axis='X', segs=48, closed=True, mat=M['dark'], bevel=0,
          cut=cutters("MuzzlePorts", [('box', (0.035, 0.3, 0.07), (1.81 + i * 0.05, 0, 0.78)) for i in range(3)]))
    tube("MuzzleHeat", 0.076, 0.06, 0.03, (1.74, 0, 0.78), axis='X', segs=32, mat=M['amber'], bevel=0)
    for sy in (-1, 1):
        cyl("Recoil%d" % sy, 0.04, 0.55, (0.33, sy * 0.13, 0.64), axis='X', segs=24, mat=M['gunmetal'], bevel=0.003)
        cyl("RecoilRod%d" % sy, 0.018, 0.3, (0.88, sy * 0.13, 0.64), axis='X', segs=16, mat=M['chrome'], bevel=0.001)
        box("RecoilClamp%d" % sy, (0.04, 0.06, 0.12), (1.17, sy * 0.1, 0.7), mat=M['steel'], bevel=0.004)
    text("BarrelTxt", "PNEUMA-V4  120mm", 0.035, (0.75, -0.101, 0.78), rot=(90, 0, 0), mat=M['engrave'])
    # ---------------- V4 engine block behind the breech
    group("engine")
    ex, ez = -0.48, 0.7
    box("Block", (0.6, 0.36, 0.3), (ex, 0, ez), mat=M['gunmetal'], bevel=0.012)
    box("Sump", (0.55, 0.3, 0.12), (ex, 0, ez - 0.2), mat=M['dark'], bevel=0.01)
    for k in range(8):
        box("SumpFin%d" % k, (0.01, 0.32, 0.1), (ex - 0.24 + k * 0.07, 0, ez - 0.2), mat=M['dark'], bevel=0.002)
    heads = []
    for bank, th in (("L", 42), ("R", -42)):
        for j, cx in enumerate((ex - 0.14, ex + 0.14)):
            base = Vector((cx, 0, ez + 0.1))
            d = Vector((0, -sin(radians(th)), cos(radians(th))))
            n = "%s%d" % (bank, j)
            cyl("Cyl" + n, 0.085, 0.3, base, axis='Z', segs=40, rot=(th, 0, 0), mat=M['gunmetal'], bevel=0.004)
            for f in range(6):
                tube("Fin%s_%d" % (n, f), 0.115, 0.085, 0.012, base + d * (0.05 + f * 0.04), axis='Z', segs=40, rot=(th, 0, 0), mat=M['gunmetal'], bevel=0.001)
            head = base + d * 0.3
            box("Head" + n, (0.2, 0.2, 0.08), head + d * 0.04, rot=(th, 0, 0), mat=M['redpaint'], bevel=0.01)
            text("HeadTxt" + n, "V4", 0.04, head + d * 0.081, rot=(th, 0, 0), mat=M['engrave'])
            # exposed chrome piston rod pumping out of the head
            cyl("Rod" + n, 0.028, 0.16, head + d * 0.08, axis='Z', segs=24, rot=(th, 0, 0), mat=M['chrome'], bevel=0.001)
            cyl("RodCap" + n, 0.05, 0.03, head + d * 0.24, axis='Z', segs=24, rot=(th, 0, 0), mat=M['brushed'], bevel=0.003)
            heads.append((n, head, d))
    # 4 gas valves (brass hand-wheels) on the risers, intake manifold into the breech
    group("valves")
    for n, head, d in heads:
        side = Vector((0, d.y, 0)).normalized()
        v = head + side * 0.16 + Vector((0, 0, 0.02))
        pipe("Riser" + n, [head + side * 0.1, v, v + Vector((0.0, 0, 0.12))], 0.02, smooth=False, mat=M['steel'])
        cyl("ValveBody" + n, 0.035, 0.07, v + Vector((0, 0, 0.03)), axis='Z', segs=24, mat=M['brass'], bevel=0.003)
        wc = v + Vector((0, 0, 0.13))
        prof = [(0.01 * sin(2 * pi * i / 12), 0.075 + 0.01 * cos(2 * pi * i / 12)) for i in range(12)]
        lathe("ValveWheel" + n, prof, wc, axis='Z', segs=40, closed=True, mat=M['redpaint'], bevel=0)
        for s in range(4):
            box("Spoke%s%d" % (n, s), (0.15, 0.01, 0.01), wc, rot=(0, 0, s * 45), mat=M['redpaint'], bevel=0)
        cyl("ValveStem" + n, 0.008, 0.06, wc - Vector((0, 0, 0.06)), axis='Z', segs=12, mat=M['chrome'])
    pipe("ManifoldL", [heads[0][1] + Vector((0, -0.02, 0.12)), Vector((ex, -0.22, ez + 0.5)), Vector((-0.15, -0.16, ez + 0.32)), Vector((-0.02, -0.12, 0.88))], 0.032, mat=M['brushed'])
    pipe("ManifoldR", [heads[2][1] + Vector((0, 0.02, 0.12)), Vector((ex, 0.22, ez + 0.5)), Vector((-0.15, 0.16, ez + 0.32)), Vector((-0.02, 0.12, 0.88))], 0.032, mat=M['brushed'])
    for k, (y, z) in enumerate(((-0.12, 0.88), (0.12, 0.88))):
        cyl("ManifoldFlange%d" % k, 0.05, 0.03, (-0.06, y, z), axis='X', segs=24, mat=M['steel'], bevel=0.003)
    # gauges
    for k, (y, n) in enumerate(((-0.2, "PSI"), (0.2, "BAR"))):
        cyl("Gauge%d" % k, 0.045, 0.025, (ex - 0.32, y * 0.6, ez + 0.08), axis='X', segs=32, rot=(0, 0, 180), mat=M['chrome'], bevel=0.002)
        cyl("GaugeFace%d" % k, 0.038, 0.003, (ex - 0.348, y * 0.6, ez + 0.08), axis='X', segs=32, rot=(0, 0, 180), mat=M['engrave'], bevel=0)
        box("Needle%d" % k, (0.002, 0.03, 0.004), (ex - 0.352, y * 0.6 + 0.008, ez + 0.09), rot=(35, 0, 0), mat=M['red'], bevel=0)
    # flywheel
    group("flywheel")
    fx = ex
    cyl("Flywheel", 0.24, 0.06, (fx, -0.2, ez - 0.05), axis='Y', segs=64, rot=(0, 0, 180), mat=M['steel'], bevel=0.006,
        cut=cutters("FlyHoles", [('cyl', 0.05, 0.2, (fx + cos(radians(a)) * 0.14, -0.23, ez - 0.05 + sin(radians(a)) * 0.14), 'Y', 24) for a in range(0, 360, 60)]))
    cyl("FlyHub", 0.06, 0.1, (fx, -0.27, ez - 0.05), axis='Y', segs=32, mat=M['brushed'], bevel=0.004)
    # exhaust stacks + gas tanks
    group("exhaust")
    for sy in (-1, 1):
        pipe("Exhaust%d" % sy, [(ex - 0.25, sy * 0.12, ez + 0.1), (ex - 0.36, sy * 0.15, ez + 0.2), (ex - 0.38, sy * 0.15, ez + 0.75)], 0.035, mat=M['rust'])
        tube("ExhaustTip%d" % sy, 0.045, 0.03, 0.04, (ex - 0.38, sy * 0.15, ez + 0.75), axis='Z', segs=24, mat=M['dark'], bevel=0.002)
        cyl("ExhaustGlow%d" % sy, 0.03, 0.005, (ex - 0.38, sy * 0.15, ez + 0.775), axis='Z', segs=24, mat=M['amber'], bevel=0)
        cyl("Tank%d" % sy, 0.1, 0.62, (ex - 0.62, sy * 0.24, 0.3), axis='Z', segs=40, mat=M['gas'], bevel=0.006)
        lathe("TankDome%d" % sy, [(0, 0.1), (0.05, 0.085), (0.09, 0.03), (0.1, 0.0)], (ex - 0.62, sy * 0.24, 0.92), axis='Z', segs=40, mat=M['gas'], bevel=0)
        cyl("TankValve%d" % sy, 0.025, 0.06, (ex - 0.62, sy * 0.24, 1.01), axis='Z', segs=16, mat=M['brass'], bevel=0.002)
        tube("TankStrap%d" % sy, 0.104, 0.1, 0.03, (ex - 0.62, sy * 0.24, 0.6), axis='Z', segs=40, mat=M['dark'], bevel=0)
        text("TankTxt%d" % sy, "CO2", 0.05, (ex - 0.62, sy * 0.24 - 0.101 * sy, 0.75), rot=(90, 0, 0 if sy < 0 else 180), mat=M['engrave'])
        pipe("TankHose%d" % sy, [(ex - 0.62, sy * 0.24, 1.04), (ex - 0.5, sy * 0.3, 1.1), (ex - 0.3, sy * 0.25, ez + 0.2)], 0.012, mat=M['cable'])

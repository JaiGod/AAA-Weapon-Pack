# t_artillery.py - "ARTILLERY" (Mortar Team path B) - M777-style 155mm towed howitzer
# Split trail legs with spades, saddle + cradle, long tube with double-baffle muzzle brake,
# recuperator/equilibrator cylinders, wheels, ammo pallet with shells, propellant charges.
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"
HERO = (-0.7, 1, -0.32)


def build(M):
    tmats(M)
    begin_weapon("artillery")
    pad(M, r=2.2)
    T = M['tan']
    # ---------------- trails (split, spread toward the rear)
    group("trails")
    for sy in (-1, 1):
        a = Vector((-0.3, sy * 0.25, 0.42))
        b = Vector((-2.6, sy * 1.15, 0.12))
        beam("Trail%d" % sy, a, b, 0.2, 0.22, T, bevel=0.015)
        beam("TrailLip%d" % sy, a + Vector((0, 0, 0.12)), b + Vector((0, 0, 0.12)), 0.24, 0.03, M['steel'], bevel=0.004)
        prism("Spade%d" % sy, [(-0.25, 0.0), (0.25, 0.0), (0.18, -0.45), (-0.18, -0.45)], 0.04, (b.x - 0.1, b.y, b.z + 0.1), plane='YZ', rot=(0, 20, 0), mat=M['steel'], bevel=0.006)
        pipe("TrailHandle%d" % sy, [b + Vector((0.3, -sy * 0.0, 0.12)), b + Vector((0.3, sy * 0.25, 0.25)), b + Vector((0.6, sy * 0.25, 0.3))], 0.02, mat=M['dark'])
    # ---------------- saddle, wheels
    group("carriage")
    box("Saddle", (0.9, 0.7, 0.35), (0.0, 0, 0.55), mat=T, bevel=0.02)
    for sy in (-1, 1):
        prism("Cheek%d" % sy, [(-0.45, 0.0), (0.5, 0.0), (0.35, 0.55), (-0.25, 0.55)], 0.06, (0.0, sy * 0.38, 0.7), plane='XZ', mat=T, bevel=0.01)
        cyl("Trunnion%d" % sy, 0.11, 0.1, (0.05, sy * 0.42 - 0.05, 1.12), axis='Y', segs=32, mat=M['brushed'], bevel=0.006)
        prof = [(-0.16, 0.25), (-0.16, 0.42), (-0.13, 0.5), (-0.05, 0.53), (0.05, 0.53), (0.13, 0.5), (0.16, 0.42), (0.16, 0.25)]
        lathe("Tire%d" % sy, prof, (0.35, sy * 0.95, 0.53), axis='Y', segs=48, closed=True, mat=M['rubber'], bevel=0)
        cyl("Rim%d" % sy, 0.26, 0.28, (0.35, sy * 0.95 - 0.14, 0.53), axis='Y', segs=32, mat=T, bevel=0.006)
        beam("Axle%d" % sy, (0.35, 0.0, 0.53), (0.35, sy * 0.85, 0.53), 0.1, 0.1, M['steel'])
    # ---------------- cradle + tube (elevated ~20 deg)
    prev = sub("Gun", (0.05, 0, 1.12), (0, -20, 0))
    group("gun")
    box("Cradle", (1.6, 0.42, 0.3), (0.2, 0, 0.0), mat=T, bevel=0.015)
    box("Breech", (0.5, 0.36, 0.36), (-0.75, 0, 0.0), mat=M['gunmetal'], bevel=0.02)
    cyl("BreechRing", 0.2, 0.08, (-1.04, 0, 0.0), axis='X', segs=40, mat=M['steel'], bevel=0.006)
    box("BreechHandle", (0.05, 0.3, 0.04), (-1.08, 0, 0.12), rot=(0, 0, 0), mat=M['dark'], bevel=0.004)
    cyl("Tube", 0.11, 4.6, (-0.5, 0, 0.0), axis='X', segs=48, r2=0.085, mat=M['gunmetal'], bevel=0.003)
    tube("TubeCollar", 0.14, 0.1, 0.12, (1.0, 0, 0.0), axis='X', segs=40, mat=M['steel'], bevel=0.006)
    lathe("Brake", [(0, 0.085), (0, 0.16), (0.08, 0.17), (0.4, 0.17), (0.45, 0.13), (0.45, 0.085)], (4.08, 0, 0.0), axis='X', segs=48, closed=True, mat=M['dark'], bevel=0)
    for sy in (-1, 1):
        box("BrakePort%d" % sy, (0.26, 0.02, 0.16), (4.3, sy * 0.172, 0.0), mat=M['dark'], bevel=0.004)
    for sy in (-1, 1):
        cyl("Recup%d" % sy, 0.075, 1.5, (-0.4, sy * 0.13, -0.24), axis='X', segs=32, mat=M['gunmetal'], bevel=0.004)
        cyl("RecupRod%d" % sy, 0.03, 0.4, (1.1, sy * 0.13, -0.24), axis='X', segs=16, mat=M['chrome'], bevel=0.001)
    text("TubeTxt", "155mm  M777-OZ", 0.08, (0.2, -0.212, 0.0), rot=(90, 0, 0), mat=M['engrave'])
    box("Sight", (0.22, 0.12, 0.16), (-0.35, -0.28, 0.2), mat=M['dark'], bevel=0.008)
    cyl("SightLens", 0.035, 0.02, (-0.24, -0.28, 0.22), axis='X', segs=16, mat=M['lens'], bevel=0)
    end_sub(prev)
    for sy in (-1, 1):
        cyl("Equil%d" % sy, 0.07, 0.8, (-0.2, sy * 0.48, 0.5), axis='Z', segs=24, rot=(0, 35, 0), mat=M['gunmetal'], bevel=0.004)
    # ---------------- ammo pallet
    group("ammo")
    box("Pallet", (1.0, 0.8, 0.12), (1.1, -1.55, 0.06), mat=M['wood'], bevel=0.008)
    for r in range(2):
        for c in range(4):
            y = -1.8 + c * 0.17
            x = 0.75 + r * 0.6
            lathe("Shell%d%d" % (r, c), [(0, 0.0), (0, 0.075), (0.02, 0.078), (0.4, 0.078), (0.48, 0.062), (0.6, 0.02), (0.62, 0.0)], (x - 0.3, y, 0.2), axis='X', segs=28, mat=M['od'], bevel=0)
            tube("ShellBand%d%d" % (r, c), 0.08, 0.075, 0.025, (x - 0.24, y, 0.2), axis='X', segs=28, mat=M['copper'], bevel=0)
            cyl("Fuze%d%d" % (r, c), 0.02, 0.03, (x + 0.31, y, 0.2), axis='X', segs=12, mat=M['brass'], bevel=0)
    for k in range(3):
        cyl("Charge%d" % k, 0.09, 0.3, (1.85, -1.4 + k * 0.2, 0.0), axis='Z', segs=24, mat=M['tan'], bevel=0.006)
        tube("ChargeBand%d" % k, 0.092, 0.088, 0.04, (1.85, -1.4 + k * 0.2, 0.2), axis='Z', segs=24, mat=M['red'] if k == 0 else M['dark'], bevel=0)

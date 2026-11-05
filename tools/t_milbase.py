# t_milbase.py - "MILITARY BASE" (Outbreak Zero TD) - deploys gun trucks that drive back up the lane
# Forward operating base: HESCO barrier walls, boom gate, floodlight mast, ammo crates, and an
# up-armoured M1114-style Humvee with a shielded roof turret.
import random
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"
HERO = (-0.8, 1, -0.45)


def hesco(name, loc, M, rot=0):
    box(name, (1.0, 1.0, 1.0), (loc[0], loc[1], 0.5), rot=(0, 0, rot), mat=M['bag'], bevel=0.04, segs=3, angle=60)
    # wire mesh frame
    c, s = cos(radians(rot)), sin(radians(rot))
    def w(x, y):
        return (loc[0] + x * c - y * s, loc[1] + x * s + y * c)
    for k in range(5):
        u = -0.5 + k * 0.25
        for side in (-0.505, 0.505):
            a, b = w(u, side), w(u, side)
            pipe("%sV%d%d" % (name, k, int(side > 0)), [(a[0], a[1], 0.0), (b[0], b[1], 1.0)], 0.005, smooth=False, mat=M['steel'])
            a2, b2 = w(side, u), w(side, u)
            pipe("%sW%d%d" % (name, k, int(side > 0)), [(a2[0], a2[1], 0.0), (b2[0], b2[1], 1.0)], 0.005, smooth=False, mat=M['steel'])
    for h in (0.25, 0.5, 0.75, 1.0):
        pts = [w(-0.505, -0.505), w(0.505, -0.505), w(0.505, 0.505), w(-0.505, 0.505), w(-0.505, -0.505)]
        pipe("%sH%d" % (name, int(h * 100)), [(p[0], p[1], h) for p in pts], 0.005, smooth=False, mat=M['steel'])


def humvee(M, ox, oy, yaw):
    prev = sub("Humvee", (ox, oy, 0), (0, 0, yaw))
    group("humvee")
    tan = M['tan']
    prof = [(-2.3, 0.55), (2.25, 0.55), (2.38, 0.78), (2.3, 1.05), (0.85, 1.2), (0.55, 1.84), (-1.25, 1.86), (-1.32, 1.3),
            (-2.3, 1.28)]
    prism("Body", prof, 1.8, (0, 0, 0), plane='XZ', mat=tan, bevel=0.03, segs=2)
    # glass
    for sy in (-1, 1):
        box("SideGlassF%d" % sy, (0.6, 0.02, 0.42), (0.15, sy * 0.9, 1.55), mat=M['glass'], bevel=0.004)
        box("SideGlassR%d" % sy, (0.6, 0.02, 0.42), (-0.7, sy * 0.9, 1.55), mat=M['glass'], bevel=0.004)
        box("DoorSeamA%d" % sy, (0.012, 0.012, 0.9), (0.52, sy * 0.9, 1.2), mat=M['dark'], bevel=0)
        box("DoorSeamB%d" % sy, (0.012, 0.012, 0.9), (-0.3, sy * 0.9, 1.2), mat=M['dark'], bevel=0)
        box("DoorSeamC%d" % sy, (0.012, 0.012, 0.9), (-1.1, sy * 0.9, 1.2), mat=M['dark'], bevel=0)
        box("DoorHandle%d" % sy, (0.12, 0.03, 0.03), (0.32, sy * 0.915, 1.22), mat=M['dark'], bevel=0.004)
        box("DoorHandleR%d" % sy, (0.12, 0.03, 0.03), (-0.5, sy * 0.915, 1.22), mat=M['dark'], bevel=0.004)
        box("Mirror%d" % sy, (0.06, 0.06, 0.22), (0.7, sy * 1.08, 1.5), mat=M['dark'], bevel=0.008)
        for x in (1.62, -1.55):
            box("Flare%d%d" % (sy, int(x > 0)), (1.25, 0.16, 0.05), (x, sy * 0.96, 1.06), mat=M['dark'], bevel=0.01)
    box("Windshield", (0.04, 1.6, 0.6), (0.71, 0, 1.52), rot=(0, -66, 0), mat=M['glass'], bevel=0.004)
    box("WindshieldBar", (0.05, 0.05, 0.62), (0.715, 0, 1.52), rot=(0, -66, 0), mat=tan, bevel=0.004)
    # nose: grille, lights, bumper, winch
    for k in range(9):
        box("Grille%d" % k, (0.03, 0.05, 0.28), (2.33, -0.4 + k * 0.1, 0.88), rot=(0, -15, 0), mat=M['dark'], bevel=0)
    for sy in (-1, 1):
        cyl("Headlight%d" % sy, 0.08, 0.03, (2.3, sy * 0.72, 0.9), axis='X', segs=24, mat=M['amber'], bevel=0)
        cyl("HeadlightRim%d" % sy, 0.095, 0.03, (2.28, sy * 0.72, 0.9), axis='X', segs=24, mat=M['dark'], bevel=0.003)
    box("Bumper", (0.18, 2.0, 0.2), (2.42, 0, 0.62), mat=M['dark'], bevel=0.01)
    cyl("Winch", 0.08, 0.5, (2.48, -0.25, 0.75), axis='Y', segs=24, mat=M['dark'], bevel=0.004)
    box("TowHookL", (0.1, 0.05, 0.12), (2.52, 0.6, 0.6), mat=M['steel'], bevel=0.004)
    box("Hood", (1.4, 1.75, 0.02), (1.55, 0, 1.13), rot=(0, 6, 0), mat=tan, bevel=0.004)
    text("HoodTxt", "OZ-27", 0.14, (1.55, 0.0, 1.145), rot=(0, 6, 90), mat=M['engrave'])
    # cargo bed + spare
    box("BedWall", (0.98, 0.06, 0.32), (-1.8, 0.87, 1.42), mat=tan, bevel=0.006)
    box("BedWallL", (0.98, 0.06, 0.32), (-1.8, -0.87, 1.42), mat=tan, bevel=0.006)
    box("Tailgate", (0.06, 1.8, 0.32), (-2.3, 0, 1.42), mat=tan, bevel=0.006)
    for k in range(3):
        box("Jerry%d" % k, (0.2, 0.36, 0.48), (-1.95, -0.6 + k * 0.42, 1.52), mat=M['od'], bevel=0.02)
    # wheels
    for x in (1.62, -1.55):
        for sy in (-1, 1):
            prof = [(-0.18, 0.28), (-0.18, 0.4), (-0.15, 0.47), (-0.06, 0.5), (0.06, 0.5), (0.15, 0.47), (0.18, 0.4), (0.18, 0.28)]
            lathe("Tire%d%d" % (int(x > 0), sy), prof, (x, sy * 1.02, 0.5), axis='Y', segs=48, closed=True, mat=M['rubber'], bevel=0)
            for t in range(24):
                a = radians(t * 15)
                box("Tread%d%d_%d" % (int(x > 0), sy, t), (0.08, 0.34, 0.03), (x + cos(a) * 0.5, sy * 1.02, 0.5 + sin(a) * 0.5), rot=(0, -t * 15 + 90, 0), mat=M['rubber'], bevel=0.004)
            cyl("Rim%d%d" % (int(x > 0), sy), 0.28, 0.3, (x, sy * 1.02 - 0.15, 0.5), axis='Y', segs=32, mat=tan, bevel=0.006)
            cyl("HubCap%d%d" % (int(x > 0), sy), 0.11, 0.05, (x, sy * 1.02 + sy * 0.14 - 0.025, 0.5), axis='Y', segs=24, mat=M['dark'], bevel=0.004)
            for b in range(8):
                a = radians(b * 45)
                cyl("Lug%d%d_%d" % (int(x > 0), sy, b), 0.018, 0.04, (x + cos(a) * 0.17, sy * 1.02 + sy * 0.14 - 0.02, 0.5 + sin(a) * 0.17), axis='Y', segs=8, mat=M['steel'], bevel=0)
    # roof turret: ring, gunner shield, M2
    group("turret")
    tube("TurretRing", 0.52, 0.42, 0.1, (-0.4, 0, 1.85), axis='Z', segs=48, mat=M['dark'], bevel=0.006)
    for k, a in enumerate((-50, 0, 50)):
        aa = radians(a)
        prism("GunShield%d" % k, [(-0.32, 0.0), (0.32, 0.0), (0.28, 0.55), (-0.28, 0.55)], 0.03,
              (-0.4 + cos(aa) * 0.5, sin(aa) * 0.5, 1.95), plane='YZ', rot=(0, 0, a), mat=tan, bevel=0.006)
    box("ShieldWindow", (0.035, 0.22, 0.12), (0.1, 0, 2.3), mat=M['glass'], bevel=0.003)
    box("M2Receiver", (0.5, 0.16, 0.16), (-0.25, 0, 2.15), mat=M['gunmetal'], bevel=0.006)
    cyl("M2Barrel", 0.02, 1.0, (0.0, 0, 2.16), axis='X', segs=16, mat=M['steel'], bevel=0.001)
    tube("M2Jacket", 0.04, 0.03, 0.35, (0.0, 0, 2.16), axis='X', segs=24, mat=M['gunmetal'], bevel=0)
    cyl("M2Pintle", 0.04, 0.3, (-0.3, 0, 1.85), axis='Z', segs=16, mat=M['dark'], bevel=0.003)
    box("M2Can", (0.28, 0.14, 0.18), (-0.25, -0.2, 2.05), mat=M['od'], bevel=0.006)
    for sy, h in ((-1, 2.9), (1, 3.2)):
        pipe("Whip%d" % sy, [(-1.2, sy * 0.8, 1.86), (-1.25, sy * 0.81, h)], 0.006, smooth=False, mat=M['dark'])
    end_sub(prev)


def build(M):
    tmats(M)
    rnd = random.Random(11)
    begin_weapon("milbase")
    group("ground")
    box("Slab", (7.4, 6.0, 0.12), (0, 0, -0.06), mat=M['concrete'], bevel=0.03)
    for k in range(6):
        box("SlabJoint%d" % k, (0.02, 6.0, 0.004), (-3.0 + k * 1.2, 0, 0.001), mat=M['dark'], bevel=0)
    # HESCO walls along back and left side
    group("hesco")
    for i in range(7):
        hesco("HescoB%d" % i, (-3.2 + i * 1.02, 2.5), M)
    for i in range(4):
        hesco("HescoL%d" % i, (-3.2, 1.45 - i * 1.02), M)
    # boom gate on the right
    group("gate")
    box("GatePost", (0.3, 0.3, 1.1), (3.2, -2.3, 0.55), mat=M['concrete'], bevel=0.02)
    box("GateBox", (0.36, 0.36, 0.3), (3.2, -2.3, 1.25), mat=M['hazard'], bevel=0.01)
    pts = [(3.2, -2.3 + 0.2, 1.2), (3.2, 1.6, 1.2)]
    for k in range(10):
        a = Vector(pts[0]).lerp(Vector(pts[1]), k / 10)
        b = Vector(pts[0]).lerp(Vector(pts[1]), (k + 1) / 10)
        pipe("BoomSeg%d" % k, [a, b], 0.045, smooth=False, mat=M['red'] if k % 2 else M['white'])
    box("GateSign", (0.02, 0.9, 0.5), (3.35, -2.3, 0.8), mat=M['white'], bevel=0.006)
    text("GateTxt", "FOB HAVEN", 0.12, (3.365, -2.3, 0.88), rot=(90, 0, 90), mat=M['dark'])
    text("GateTxt2", "HALT  //  ID CHECK", 0.06, (3.365, -2.3, 0.7), rot=(90, 0, 90), mat=M['red'])
    # floodlight mast
    group("mast")
    pipe("MastPole", [(-2.6, -2.4, 0.0), (-2.6, -2.4, 3.6)], 0.06, smooth=False, mat=M['steel'])
    box("MastBase", (0.6, 0.6, 0.3), (-2.6, -2.4, 0.15), mat=M['concrete'], bevel=0.02)
    for k in range(4):
        a = radians(k * 90 + 20)
        box("Flood%d" % k, (0.3, 0.12, 0.22), (-2.6 + cos(a) * 0.25, -2.4 + sin(a) * 0.25, 3.5), rot=(0, 0, degrees(a)), mat=M['dark'], bevel=0.01)
        box("FloodLens%d" % k, (0.01, 0.1, 0.18), (-2.6 + cos(a) * 0.405, -2.4 + sin(a) * 0.405, 3.5), rot=(0, 0, degrees(a)), mat=M['amber'], bevel=0)
    # crates + barrels
    group("supplies")
    for k in range(5):
        x, y = -2.3 + (k % 3) * 0.62, 1.5 - (k // 3) * 0.55
        z = 0.0 if k < 3 else 0.42
        box("Crate%d" % k, (0.6, 0.42, 0.42), (x, y if k < 3 else 1.5, z + 0.21), rot=(0, 0, rnd.uniform(-5, 5)), mat=M['od'], bevel=0.012)
        text("CrateTxt%d" % k, "5.56 BALL", 0.05, (x, (y if k < 3 else 1.5) - 0.212, z + 0.24), rot=(90, 0, 0), mat=M['engrave'])
    for k in range(3):
        cyl("Drum%d" % k, 0.29, 0.88, (2.2 + k * 0.6, 2.2, 0.0), axis='Z', segs=36, mat=M['rust'] if k == 1 else M['od'], bevel=0.01)
        for b in (0.25, 0.6):
            tube("DrumRib%d_%d" % (k, b * 100), 0.295, 0.285, 0.03, (2.2 + k * 0.6, 2.2, b), axis='Z', segs=36, mat=M['dark'], bevel=0)
    # the gun truck
    humvee(M, 0.3, -0.4, -12)

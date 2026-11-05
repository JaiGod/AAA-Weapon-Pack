# t_siege.py - "SIEGE LAUNCHER" trebuchet (Outbreak Zero TD, Classic era)
# Survivor-built counterweight trebuchet from salvaged timber and steel: A-frame uprights, iron-banded
# axle, throwing arm, stone-filled counterweight crate, rope sling cradling a boulder, ammo pile.
from math import degrees, atan2
from wlib import *
from t_common import *

THEME = "warm"
HERO = (-0.55, 1, -0.3)


def build(M):
    tmats(M)
    begin_weapon("siege")
    group("ground")
    M['dirt'] = pbr('M_Dirt_Packed', (0.09, 0.07, 0.05), 0.0, 0.95, wear=0.2, bare=(0.12, 0.1, 0.07), bare_metal=0.0, scratch=0.0, dirt=0.9, micro=1.0, macro=0.6, seed=61)
    cyl("Ground", 2.4, 0.06, (0, 0, -0.06), axis='Z', segs=10, mat=M['dirt'], bevel=0.02)
    W = M['wood']
    # ---------------- base frame
    group("frame")
    for sy in (-1, 1):
        beam("Rail%d" % sy, (-1.6, sy * 0.6, 0.12), (1.6, sy * 0.6, 0.12), 0.2, 0.22, W)
        beam("UpFront%d" % sy, (0.9, sy * 0.6, 0.2), (0.0, sy * 0.6, 2.05), 0.16, 0.16, W)
        beam("UpBack%d" % sy, (-0.9, sy * 0.6, 0.2), (0.0, sy * 0.6, 2.05), 0.16, 0.16, W)
        beam("Brace%d" % sy, (-0.5, sy * 0.6, 1.1), (0.5, sy * 0.6, 1.1), 0.12, 0.12, W)
        beam("Diag%d" % sy, (1.5, sy * 0.6, 0.2), (0.6, sy * 0.6, 1.3), 0.1, 0.1, W)
        for x in (-1.2, 1.2):
            lathe("Wheel%d%d" % (sy, int(x > 0)), [(-0.05, 0.05), (-0.05, 0.3), (0.05, 0.3), (0.05, 0.05)], (x, sy * 0.78, 0.3), axis='Y', segs=40, closed=True, mat=W, bevel=0)
            tube("Tyre%d%d" % (sy, int(x > 0)), 0.31, 0.29, 0.1, (x, sy * 0.78 - 0.05, 0.3), axis='Y', segs=40, mat=M['rust'], bevel=0)
            cyl("WheelHub%d%d" % (sy, int(x > 0)), 0.07, 0.14, (x, sy * 0.78 - 0.07, 0.3), axis='Y', segs=20, mat=M['rust'], bevel=0.004)
        for k, (x, z) in enumerate(((0.0, 2.05), (0.45, 1.1), (-0.45, 1.1))):
            box("Bracket%d_%d" % (sy, k), (0.26, 0.03, 0.26), (x, sy * 0.69, z), rot=(0, 45, 0), mat=M['rust'], bevel=0.004)
            screw("BracketBolt%d_%d" % (sy, k), (x, sy * 0.71, z), axis='Y' if sy > 0 else '-Y', r=0.02, mat=M['steel'])
    for x in (-1.5, -0.6, 0.6, 1.5):
        beam("Cross%d" % int(x * 10), (x, -0.6, 0.12), (x, 0.6, 0.12), 0.16, 0.18, W)
    # ---------------- axle + arm (cocked)
    group("arm")
    cyl("Axle", 0.07, 1.6, (0, -0.8, 2.05), axis='Y', segs=24, mat=M['rust'], bevel=0.004)
    for sy in (-1, 1):
        tube("AxleBand%d" % sy, 0.1, 0.07, 0.06, (0, sy * 0.25 - 0.03, 2.05), axis='Y', segs=24, mat=M['steel'], bevel=0.003)
    piv = Vector((0, 0, 2.05))
    tip = Vector((-2.55, 0, 0.42))
    d = (tip - piv).normalized()
    short = piv - d * 0.95
    beam("Arm", short, tip, 0.18, 0.2, W)
    for k in range(5):
        p = piv.lerp(tip, 0.2 + k * 0.17)
        beam("ArmBand%d" % k, p - d * 0.04, p + d * 0.04, 0.2, 0.22, M['rust'], bevel=0.004)
    # counterweight crate hanging from the short end
    group("counterweight")
    cw = Vector((short.x, 0, short.z - 0.75))
    for sy in (-1, 1):
        pipe("Hanger%d" % sy, [Vector((short.x, sy * 0.16, short.z)), Vector((cw.x, sy * 0.3, cw.z + 0.35))], 0.02, smooth=False, mat=M['rust'])
    box("CWCrate", (0.75, 0.7, 0.62), cw, mat=W, bevel=0.015)
    for z in (-0.2, 0.2):
        box("CWBand%d" % int(z * 10), (0.77, 0.72, 0.05), cw + Vector((0, 0, z)), mat=M['rust'], bevel=0.004)
    for k in range(9):
        rock("CWStone%d" % k, 0.12, cw + Vector(((k % 3 - 1) * 0.2, (k // 3 - 1) * 0.2, 0.33)), M['stone'], seed=k)
    # sling + boulder in the trough
    group("sling")
    bl = Vector((-1.85, 0, 0.42))
    pipe("SlingA", [tip, tip + Vector((0.2, -0.15, 0.1)), bl + Vector((0.0, -0.24, 0.08))], 0.012, mat=M['cable'])
    pipe("SlingB", [tip, tip + Vector((0.2, 0.15, 0.1)), bl + Vector((0.0, 0.24, 0.08))], 0.012, mat=M['cable'])
    box("Pouch", (0.5, 0.5, 0.04), bl - Vector((0, 0, 0.22)), mat=M['bag'], bevel=0.02)
    rock("Boulder", 0.24, bl, M['stone'], seed=42, segs=24)
    beam("TroughL", (-2.4, -0.25, 0.14), (-0.4, -0.25, 0.14), 0.06, 0.12, W)
    beam("TroughR", (-2.4, 0.25, 0.14), (-0.4, 0.25, 0.14), 0.06, 0.12, W)
    # trigger + winch
    group("winch")
    cyl("WinchDrum", 0.12, 1.0, (-1.3, -0.5, 0.42), axis='Y', segs=24, mat=W, bevel=0.006)
    for sy in (-1, 1):
        prof = [(0.03 * sin(2 * pi * i / 10), 0.24 + 0.03 * cos(2 * pi * i / 10)) for i in range(10)]
        lathe("WinchWheel%d" % sy, prof, (-1.3, sy * 0.55, 0.42), axis='Y', segs=32, closed=True, mat=M['rust'], bevel=0)
    pipe("WinchRope", [(-1.3, 0.0, 0.54), (-1.8, 0.0, 0.5), (tip.x + 0.1, 0, tip.z + 0.05)], 0.015, mat=M['cable'])
    # ammo pile
    group("ammo")
    for k in range(6):
        rock("Ammo%d" % k, 0.2 + (k % 3) * 0.03, (1.4 + (k % 3) * 0.38, 1.05 + (k // 3) * 0.32, 0.2 + (k // 3) * 0.08), M['stone'], seed=100 + k)
    text("Sign", "ROCK MAIL", 0.12, (1.62, -0.6, 0.12), rot=(90, 0, 0), mat=M['engrave'])

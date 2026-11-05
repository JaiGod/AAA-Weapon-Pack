# t_mortar.py - "MORTAR TEAM" emplacement (Outbreak Zero TD)
# M252-style 81mm mortar: baseplate, tube with blast attenuator, bipod with traverse/elevation gear,
# M64 sight, sandbag pit, opened ammo crates with fin-stabilised rounds, spent charge increments.
import random
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"


def build(M):
    tmats(M)
    rnd = random.Random(9)
    begin_weapon("mortar")
    pad(M, r=1.25)
    sandbags(M, r=1.15, a0=-160, a1=160, layers=3, n=12, seed=4)
    group("baseplate")
    cyl("Baseplate", 0.32, 0.05, (0, 0, 0.0), axis='Z', segs=40, mat=M['od'], bevel=0.006)
    for i in range(8):
        a = radians(i * 45)
        box("PlateRib%d" % i, (0.3, 0.025, 0.04), (cos(a) * 0.15, sin(a) * 0.15, 0.04), rot=(0, 0, i * 45), mat=M['od'], bevel=0.003)
    lathe("BallSocket", [(0, 0.07), (0.05, 0.08), (0.08, 0.05), (0.09, 0.0)], (0, 0, 0.05), axis='Z', segs=32, mat=M['steel'], bevel=0)
    # tube, ~62 degrees elevation, built along local +Z in a pivot
    prev = sub("Tube", (0, 0, 0.1), (0, 28, 0))
    group("tube")
    cyl("Tube", 0.045, 1.25, (0, 0, 0), axis='Z', segs=40, mat=M['od'], bevel=0.002)
    lathe("Breech", [(0, 0.06), (0.04, 0.065), (0.1, 0.05), (0.12, 0.045)], (0, 0, -0.02), axis='Z', segs=32, mat=M['steel'], bevel=0)
    lathe("Muzzle", [(0, 0.05), (0.06, 0.055), (0.1, 0.05)], (0, 0, 1.2), axis='Z', segs=32, mat=M['steel'], bevel=0)
    tube("TubeClamp", 0.058, 0.045, 0.06, (0, 0, 0.78), axis='Z', segs=32, mat=M['gunmetal'], bevel=0.002)
    tube("HeatBand", 0.0465, 0.044, 0.08, (0, 0, 0.3), axis='Z', segs=32, mat=M['gunmetal'], bevel=0)
    text("TubeTxt", "81MM M252", 0.025, (0.046, 0, 0.55), rot=(0, 90, 90), mat=M['engrave'])
    end_sub(prev)
    # bipod
    group("bipod")
    clamp = Vector((0.38, 0, 0.82))
    for sy in (-1, 1):
        pipe("BipodLeg%d" % sy, [clamp + Vector((0, sy * 0.02, -0.05)), Vector((0.62, sy * 0.3, 0.02))], 0.016, smooth=False, mat=M['od'])
        cyl("BipodFoot%d" % sy, 0.035, 0.02, (0.62, sy * 0.3, 0.0), axis='Z', segs=16, mat=M['dark'], bevel=0.002)
    pipe("Spreader", [(0.55, -0.24, 0.18), (0.55, 0.24, 0.18)], 0.008, smooth=False, mat=M['dark'])
    pipe("ElevScrew", [clamp + Vector((0.02, 0, -0.05)), Vector((0.5, 0, 0.35))], 0.022, smooth=False, mat=M['steel'])
    cyl("ElevCrank", 0.04, 0.02, (0.5, -0.05, 0.36), axis='Y', segs=20, mat=M['dark'], bevel=0.002)
    box("TraverseGear", (0.12, 0.2, 0.08), clamp - Vector((0.0, 0, 0.04)), mat=M['gunmetal'], bevel=0.008)
    box("Sight", (0.08, 0.06, 0.12), clamp + Vector((-0.02, -0.13, 0.05)), mat=M['dark'], bevel=0.006)
    cyl("SightLens", 0.016, 0.02, clamp + Vector((0.02, -0.13, 0.1)), axis='X', segs=16, mat=M['lens'], bevel=0)
    box("SightLED", (0.006, 0.01, 0.01), clamp + Vector((0.02, -0.161, 0.07)), mat=M['red'], bevel=0)
    # ammo
    group("ammo")
    for k in range(2):
        cx, cy = -0.55 + k * 0.42, -0.55
        box("Crate%d" % k, (0.36, 0.26, 0.16), (cx, cy, 0.08), rot=(0, 0, 10 * k), mat=M['wood'], bevel=0.006)
        box("CrateLid%d" % k, (0.37, 0.27, 0.02), (cx + 0.05, cy - 0.2, 0.02), rot=(0, 0, 30), mat=M['wood'], bevel=0.003)
        text("CrateTxt%d" % k, "CTG 81MM HE M821", 0.018, (cx, cy - 0.131, 0.1), rot=(90, 0, 10 * k), mat=M['engrave'])
        for r in range(3):
            y = cy - 0.07 + r * 0.07
            prof = [(0, 0.0), (0.0, 0.012), (0.06, 0.012), (0.08, 0.03), (0.2, 0.04), (0.28, 0.025), (0.32, 0.006), (0.33, 0.0)]
            lathe("Round%d_%d" % (k, r), prof, (cx - 0.16, y, 0.16), axis='X', segs=20, mat=M['od'], bevel=0)
            for f in range(4):
                box("Fin%d_%d_%d" % (k, r, f), (0.05, 0.002, 0.03), (cx - 0.14, y, 0.16), rot=(f * 45, 0, 0), mat=M['steel'], bevel=0)
    for k in range(6):
        cyl("Charge%d" % k, 0.018, 0.025, (rnd.uniform(-0.3, 0.3) + 0.2, rnd.uniform(0.2, 0.6), 0.012), axis='X', segs=12, rot=(0, 0, rnd.uniform(0, 360)), mat=M['tan'], bevel=0)

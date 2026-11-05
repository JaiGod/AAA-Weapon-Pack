# t_orbital.py - "ORBITAL CANNON" uplink (Outbreak Zero TD, Mythic)
# Hardened ground station that paints targets for an orbital strike: concrete bunker, azimuth turntable,
# big parabolic dish with sub-reflector on struts, violet Genesis emitter and a live targeting beam.
from math import degrees
from wlib import *
from t_common import *

THEME = "violet"


def build(M):
    tmats(M)
    begin_weapon("orbital")
    pad(M, r=1.6)
    B = 0.01
    # ---------------- bunker
    group("bunker")
    box("Bunker", (1.5, 1.3, 0.62), (0, 0, 0.31), mat=M['concrete'], bevel=0.03)
    box("BunkerRoof", (1.58, 1.38, 0.08), (0, 0, 0.66), mat=M['concrete'], bevel=0.02)
    box("Door", (0.36, 0.02, 0.48), (0.35, -0.655, 0.26), mat=M['od'], bevel=0.006)
    box("DoorFrame", (0.42, 0.015, 0.53), (0.35, -0.651, 0.27), mat=M['steel'], bevel=0.004)
    cyl("DoorWheel", 0.05, 0.02, (0.35, -0.68, 0.28), axis='Y', segs=24, mat=M['brushed'], bevel=0.002)
    box("HazardStripe", (0.5, 0.012, 0.05), (-0.35, -0.652, 0.55), mat=M['hazard'], bevel=0.001)
    text("BunkerTxt", "OZ-7  ORBITAL UPLINK", 0.05, (-0.35, -0.652, 0.42), rot=(90, 0, 0), mat=M['engrave'])
    text("BunkerTxt2", "AUTHORIZED PERSONNEL ONLY", 0.025, (-0.35, -0.652, 0.35), rot=(90, 0, 0), mat=M['engrave'])
    for k in range(3):
        box("Vent%d" % k, (0.02, 0.22, 0.12), (0.76, -0.3 + k * 0.3, 0.38), mat=M['steel'], bevel=0.003)
        for s in range(4):
            box("VentSlat%d%d" % (k, s), (0.025, 0.2, 0.012), (0.765, -0.3 + k * 0.3, 0.34 + s * 0.028), rot=(0, 25, 0), mat=M['dark'], bevel=0)
    # generator + fuel
    box("Generator", (0.5, 0.36, 0.34), (-0.95, 0.45, 0.17), rot=(0, 0, 12), mat=M['od'], bevel=0.008)
    for k in range(7):
        box("GenFin%d" % k, (0.005, 0.3, 0.24), (-1.14 + k * 0.06, 0.41 + k * 0.012, 0.18), rot=(0, 0, 12), mat=M['steel'], bevel=0)
    pipe("GenExhaust", [(-1.05, 0.55, 0.34), (-1.05, 0.58, 0.6)], 0.025, smooth=False, mat=M['rust'])
    pipe("GenCable", [(-0.75, 0.4, 0.25), (-0.6, 0.4, 0.05), (-0.75, 0.0, 0.02), (-0.76, -0.1, 0.3)], 0.016, mat=M['cable'])
    # antenna mast + beacon
    pipe("Mast", [(0.65, 0.55, 0.7), (0.65, 0.55, 1.6)], 0.012, smooth=False, mat=M['steel'])
    for k in range(3):
        box("MastArm%d" % k, (0.18, 0.008, 0.008), (0.65, 0.55, 1.1 + k * 0.18), rot=(0, 0, 30 + k * 40), mat=M['steel'], bevel=0)
    cyl("MastBeacon", 0.02, 0.03, (0.65, 0.55, 1.6), axis='Z', segs=16, mat=M['red'], bevel=0)
    # ---------------- azimuth turntable
    group("mount")
    cyl("AzBase", 0.48, 0.1, (0, 0, 0.7), axis='Z', segs=72, mat=M['steel'], bevel=0.006)
    tube("AzRing", 0.5, 0.4, 0.05, (0, 0, 0.8), axis='Z', segs=72, mat=M['brushed'], bevel=0.003)
    for i in range(24):
        a = radians(i * 15)
        screw("AzBolt%d" % i, (cos(a) * 0.455, sin(a) * 0.455, 0.85), axis='Z', r=0.012, mat=M['steel'])
    cyl("AzDrum", 0.32, 0.25, (0, 0, 0.85), axis='Z', segs=64, mat=M['white'], bevel=0.008)
    tube("AzGlow", 0.322, 0.31, 0.02, (0, 0, 1.0), axis='Z', segs=64, mat=M['violet'], bevel=0)
    for sy in (-1, 1):
        prism("ElArm%d" % sy, [(-0.22, 0.0), (0.22, 0.0), (0.12, 0.42), (-0.12, 0.42)], 0.07, (0, sy * 0.3, 1.1), plane='XZ', mat=M['white'], bevel=0.008)
        cyl("ElHub%d" % sy, 0.1, 0.08, (0, sy * 0.3 - 0.04, 1.5), axis='Y', segs=40, mat=M['brushed'], bevel=0.004)
    box("CounterWt", (0.3, 0.42, 0.25), (-0.3, 0, 1.25), rot=(0, 35, 0), mat=M['od'], bevel=0.01)
    # ---------------- dish assembly (local +Z = boresight), tilted toward the sky
    prev = sub("DishPivot", (0, 0, 1.5), (0, 50, 0))
    group("dish")
    R, D = 1.15, 0.38
    prof = parabola(R, D, 20)
    lathe("Dish", prof, (0, 0, 0.0), axis='Z', segs=96, mat=M['white'], bevel=0)
    sol = [(t - 0.025, r) for (t, r) in reversed(prof)]
    lathe("DishBack", sol, (0, 0, 0.0), axis='Z', segs=96, mat=M['grey'] if 'grey' in M else M['steel'], bevel=0)
    tube("DishRim", R + 0.02, R - 0.02, 0.05, (0, 0, D - 0.03), axis='Z', segs=96, mat=M['steel'], bevel=0.004)
    tube("DishRimGlow", R - 0.02, R - 0.035, 0.012, (0, 0, D + 0.008), axis='Z', segs=96, mat=M['violet'], bevel=0)
    for i in range(12):
        a = radians(i * 30)
        pipe("Rib%d" % i, [(cos(a) * 0.2, sin(a) * 0.2, -0.05), (cos(a) * 0.7, sin(a) * 0.7, 0.07), (cos(a) * (R - 0.03), sin(a) * (R - 0.03), D - 0.06)], 0.012, mat=M['steel'])
    cyl("HubCan", 0.22, 0.2, (0, 0, -0.2), axis='Z', segs=48, mat=M['white'], bevel=0.008)
    # feed horn + Genesis emitter
    lathe("FeedHorn", [(0, 0.06), (0.1, 0.07), (0.22, 0.12), (0.24, 0.12)], (0, 0, 0.02), axis='Z', segs=40, mat=M['brushed'], bevel=0)
    lathe("Emitter", [(0, 0.0), (0.02, 0.06), (0.08, 0.07), (0.12, 0.05), (0.14, 0.0)], (0, 0, 0.27), axis='Z', segs=40, mat=M['plasma'], bevel=0)
    for k, z in enumerate((0.3, 0.36)):
        tube("EmitRing%d" % k, 0.11, 0.095, 0.012, (0, 0, z), axis='Z', segs=40, mat=M['violet'], bevel=0)
    # sub-reflector on 4 struts
    zs = 1.05
    for i in range(4):
        a = radians(45 + i * 90)
        pipe("Strut%d" % i, [(cos(a) * (R - 0.08), sin(a) * (R - 0.08), D - 0.04), (cos(a) * 0.14, sin(a) * 0.14, zs)], 0.018, smooth=False, mat=M['steel'])
    lathe("SubReflector", [(0, 0.22), (-0.05, 0.12), (-0.07, 0.0)], (0, 0, zs + 0.05), axis='Z', segs=48, mat=M['chrome'], bevel=0)
    cyl("SubCap", 0.22, 0.04, (0, 0, zs + 0.05), axis='Z', segs=48, mat=M['white'], bevel=0.004)
    # targeting beam: emitter -> sub-reflector -> sky
    cyl("Beam", 0.018, 0.68, (0, 0, 0.4), axis='Z', segs=16, mat=M['violet'], bevel=0)
    cyl("BeamSky", 0.03, 1.3, (0, 0, zs + 0.09), axis='Z', segs=16, r2=0.012, mat=M['violet'], bevel=0)
    end_sub(prev)

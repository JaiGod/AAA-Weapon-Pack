# t_blades.py - "BLADE SPINNER" (Outbreak Zero TD)
# Road-side shredder: armoured motor housing, geared slewing drive, three arms each carrying a toothed
# industrial saw disc, plus a big central horizontal blade; guard rail, hazard paint, cabling.
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"


def saw(name, r, teeth, thick, loc, rot, mat, hub_mat):
    pts = []
    for i in range(teeth):
        a0 = 2 * pi * i / teeth
        a1 = 2 * pi * (i + 0.65) / teeth
        pts.append((cos(a0) * r * 0.9, sin(a0) * r * 0.9))
        pts.append((cos(a1) * r, sin(a1) * r))
    prism(name, pts, thick, loc, plane='XY', rot=rot, mat=mat, bevel=0.0006, segs=1)
    cyl(name + "Hub", r * 0.22, thick * 3, loc, axis='Z', segs=32, rot=rot, mat=hub_mat, bevel=0.002)
    for k in range(6):
        a = 2 * pi * k / 6
        v = Vector((cos(a) * r * 0.55, sin(a) * r * 0.55, 0))
        v.rotate(Euler([radians(x) for x in rot]))
        cyl(name + "Hole%d" % k, r * 0.08, thick * 1.2, Vector(loc) + v, axis='Z', segs=16, rot=rot, mat=M_DARK[0], bevel=0)


M_DARK = [None]


def build(M):
    tmats(M)
    M_DARK[0] = M['dark']
    begin_weapon("blades")
    pad(M, r=1.25)
    B = 0.008
    # ---------------- motor housing
    group("housing")
    cyl("Housing", 0.42, 0.42, (0, 0, 0), axis='Z', segs=8, phase=22.5, mat=M['tan'], bevel=B)
    box("HousingSkirt", (0.95, 0.95, 0.06), (0, 0, 0.03), mat=M['steel'], bevel=0.006)
    for i in range(8):
        a = radians(i * 45)
        box("Armor%d" % i, (0.02, 0.28, 0.3), (cos(a) * 0.4, sin(a) * 0.4, 0.21), rot=(0, 0, i * 45), mat=M['tan'], bevel=0.004)
        screw("ArmorBolt%d" % i, (cos(a) * 0.412, sin(a) * 0.412, 0.33), axis='X', r=0.01, mat=M['steel'])
    box("HazardBand", (0.002, 0.25, 0.05), (0.42 * cos(radians(-90)), 0.42 * sin(radians(-90)) - 0.005, 0.1), rot=(0, 0, -90), mat=M['hazard'], bevel=0)
    text("HousingTxt", "SHREDDER  MK-III", 0.035, (0, -0.425, 0.25), rot=(90, 0, 0), mat=M['engrave'])
    # slewing gear ring
    tube("SlewRing", 0.36, 0.22, 0.06, (0, 0, 0.42), axis='Z', segs=72, mat=M['brushed'], bevel=0.003)
    for i in range(48):
        a = radians(i * 7.5)
        box("GearTooth%d" % i, (0.03, 0.016, 0.05), (cos(a) * 0.37, sin(a) * 0.37, 0.445), rot=(0, 0, i * 7.5), mat=M['steel'], bevel=0)
    cyl("Pinion", 0.07, 0.07, (0.46, 0.0, 0.41), axis='Z', segs=16, mat=M['steel'], bevel=0.003)
    cyl("DriveMotor", 0.09, 0.22, (0.46, 0.0, 0.19), axis='Z', segs=32, mat=M['gunmetal'], bevel=0.004)
    for k in range(8):
        tube("MotorFin%d" % k, 0.11, 0.09, 0.01, (0.46, 0, 0.21 + k * 0.025), axis='Z', segs=32, mat=M['gunmetal'], bevel=0)
    # ---------------- rotor
    group("rotor")
    cyl("Axle", 0.09, 0.36, (0, 0, 0.42), axis='Z', segs=32, mat=M['chrome'], bevel=0.003)
    cyl("RotorHub", 0.2, 0.1, (0, 0, 0.68), axis='Z', segs=48, mat=M['gunmetal'], bevel=0.006)
    saw("CenterSaw", 0.55, 40, 0.012, (0, 0, 0.8), (0, 0, 0), M['steel'], M['gunmetal'])
    tube("CenterGlow", 0.13, 0.11, 0.015, (0, 0, 0.81), axis='Z', segs=40, mat=M['amber'], bevel=0)
    for i in range(3):
        a = radians(i * 120 + 30)
        c, s = cos(a), sin(a)
        box("Arm%d" % i, (0.62, 0.1, 0.07), (c * 0.42, s * 0.42, 0.7), rot=(0, 0, degrees(a)), mat=M['od'], bevel=0.006)
        box("ArmBrace%d" % i, (0.45, 0.025, 0.12), (c * 0.38, s * 0.38, 0.63), rot=(0, 0, degrees(a)), mat=M['steel'], bevel=0.003)
        cyl("ArmBearing%d" % i, 0.07, 0.08, (c * 0.72, s * 0.72, 0.66), axis='Z', segs=28, mat=M['brushed'], bevel=0.003)
        # vertical saw disc spinning on the arm tip
        saw("Saw%d" % i, 0.28, 30, 0.01, (c * 0.78, s * 0.78, 0.66), (90, 0, degrees(a) + 90), M['chrome'], M['gunmetal'])
    # ---------------- guard rail + cable
    group("rail")
    for i in range(7):
        a = radians(-150 + i * 20)
        pipe("Post%d" % i, [(cos(a) * 1.15, sin(a) * 1.15, 0.0), (cos(a) * 1.15, sin(a) * 1.15, 0.45)], 0.02, smooth=False, mat=M['hazard'])
    pts = [(cos(radians(-150 + i * 5)) * 1.15, sin(radians(-150 + i * 5)) * 1.15, 0.45) for i in range(25)]
    pipe("Rail", pts, 0.018, smooth=False, mat=M['hazard'])
    pipe("Rail2", [(p[0], p[1], 0.25) for p in pts], 0.014, smooth=False, mat=M['hazard'])
    pipe("PowerCable", [(0.55, 0.0, 0.1), (0.8, -0.3, 0.02), (1.0, -0.8, 0.02)], 0.022, mat=M['cable'])

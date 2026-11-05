# t_launcher.py - "MISSILE COMMANDER" launcher (Outbreak Zero TD)
# Truck-bed style quad launcher on a turntable: armoured launch box with 4 open tubes and a missile
# nose showing, elevation actuators, EO/IR targeting turret, cable reels and a missile reload crate.
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"


def missile(M, name, loc, rot, length=1.1, r=0.06):
    prev = sub(name, loc, rot)
    cyl(name + "Body", r, length, (0, 0, 0), axis='X', segs=24, mat=M['white'], bevel=0.002)
    lathe(name + "Nose", [(0, r), (0.12, r * 0.8), (0.2, r * 0.3), (0.22, 0.0)], (length, 0, 0), axis='X', segs=24, mat=M['white'], bevel=0)
    tube(name + "Band", r + 0.002, r - 0.01, 0.03, (length * 0.25, 0, 0), axis='X', segs=24, mat=M['hazard'], bevel=0)
    for k in range(4):
        box(name + "Fin%d" % k, (0.14, 0.004, 0.08), (0.08, 0, 0), rot=(k * 90 + 45, 0, 0), mat=M['white'], bevel=0)
    end_sub(prev)


def build(M):
    tmats(M)
    begin_weapon("launcher")
    pad(M, r=1.4)
    group("base")
    cyl("Base", 0.55, 0.3, (0, 0, 0), axis='Z', segs=8, phase=22.5, mat=M['od'], bevel=0.015)
    tube("Turntable", 0.58, 0.45, 0.05, (0, 0, 0.3), axis='Z', segs=64, mat=M['brushed'], bevel=0.003)
    box("Deck", (1.1, 0.9, 0.1), (0, 0, 0.4), mat=M['od'], bevel=0.01)
    for sy in (-1, 1):
        prism("Mount%d" % sy, [(-0.35, 0.0), (0.2, 0.0), (0.05, 0.45), (-0.25, 0.45)], 0.06, (0, sy * 0.4, 0.45), plane='XZ', mat=M['od'], bevel=0.008)
        pipe("Actuator%d" % sy, [(0.25, sy * 0.3, 0.46), (0.05, sy * 0.3, 0.95)], 0.03, smooth=False, mat=M['gunmetal'])
        pipe("ActRod%d" % sy, [(0.12, sy * 0.3, 0.78), (0.03, sy * 0.3, 1.0)], 0.015, smooth=False, mat=M['chrome'])
    # launch box (pivot at the trunnion, elevated)
    prev = sub("Pod", (-0.15, 0, 0.9), (0, -25, 0))
    group("pod")
    box("PodBox", (1.5, 0.74, 0.62), (0.45, 0, 0.05), mat=M['od'], bevel=0.02)
    for iy in (-1, 1):
        for iz in (-1, 1):
            y, z = iy * 0.18, 0.05 + iz * 0.15
            tube("Tube%d%d" % (iy, iz), 0.12, 0.09, 0.04, (1.19, y, z), axis='X', segs=32, mat=M['dark'], bevel=0.002)
            cyl("TubeDark%d%d" % (iy, iz), 0.09, 0.02, (1.17, y, z), axis='X', segs=32, mat=M['dark'], bevel=0)
    missile(M, "M1", (0.3, -0.18, 0.2), (0, 0, 0), length=0.9)
    for k in range(6):
        box("PodRib%d" % k, (0.02, 0.76, 0.64), (-0.2 + k * 0.26, 0, 0.05), mat=M['od'], bevel=0.003)
    text("PodTxt", "DANGER  ROCKET BLAST", 0.05, (0.45, -0.371, 0.2), rot=(90, 0, 0), mat=M['hazard'])
    text("PodTxt2", "OZ-JAVELIN QUAD", 0.04, (0.45, -0.371, -0.1), rot=(90, 0, 0), mat=M['engrave'])
    end_sub(prev)
    # EO/IR ball
    group("sensor")
    pipe("SensorPost", [(-0.45, 0.3, 0.45), (-0.45, 0.3, 1.2)], 0.03, smooth=False, mat=M['steel'])
    lathe("EOBall", [(-0.14, 0.0), (-0.1, 0.1), (0.0, 0.14), (0.1, 0.1), (0.14, 0.0)], (-0.45, 0.3, 1.32), axis='Z', segs=32, mat=M['white'], bevel=0)
    cyl("EOLens", 0.05, 0.03, (-0.33, 0.3, 1.33), axis='X', segs=24, mat=M['lens'], bevel=0)
    cyl("EOLens2", 0.025, 0.03, (-0.335, 0.37, 1.3), axis='X', segs=16, mat=M['red'], bevel=0)
    # reload crate + reel
    group("crate")
    box("Reload", (1.0, 0.36, 0.3), (0.1, -1.0, 0.15), rot=(0, 0, 8), mat=M['od'], bevel=0.012)
    missile(M, "Spare", (-0.35, -1.0, 0.36), (0, 0, 8), length=0.85)
    cyl("Reel", 0.15, 0.12, (0.8, 0.85, 0.15), axis='Y', segs=32, mat=M['rust'], bevel=0.004)
    pipe("ReelCable", [(0.8, 0.85, 0.3), (0.4, 0.5, 0.4), (0.0, 0.2, 0.5)], 0.012, mat=M['cable'])

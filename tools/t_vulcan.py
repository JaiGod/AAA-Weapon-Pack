# t_vulcan.py - "VULCAN GUNNER" (Outbreak Zero TD) - Phalanx/CIWS-style rotary cannon pedestal
# Pedestal + training base, white radome with search/track radar, 6-barrel M61 rotary cannon with
# barrel clamp + muzzle restraint, ammo drum, flash suppressor, cooling lines.
from math import degrees
from wlib import *
from t_common import *

THEME = "cool"


def build(M):
    tmats(M)
    M['navy'] = pbr('M_Paint_NavyGrey', (0.1, 0.11, 0.115), 0.0, 0.45, wear=0.4, bare=(0.4, 0.4, 0.41), scratch=0.35, dirt=0.45, coat=0.2, seed=43)
    begin_weapon("vulcan")
    pad(M, r=1.35)
    group("pedestal")
    cyl("Pedestal", 0.42, 0.7, (0, 0, 0), axis='Z', segs=8, phase=22.5, mat=M['navy'], bevel=0.012)
    tube("TrainRing", 0.48, 0.38, 0.06, (0, 0, 0.7), axis='Z', segs=72, mat=M['brushed'], bevel=0.003)
    for i in range(16):
        a = radians(i * 22.5)
        screw("RingBolt%d" % i, (cos(a) * 0.43, sin(a) * 0.43, 0.76), axis='Z', r=0.012, mat=M['steel'])
    box("Cradle", (0.7, 0.8, 0.3), (-0.05, 0, 0.92), mat=M['navy'], bevel=0.02)
    for sy in (-1, 1):
        prism("Yoke%d" % sy, [(-0.3, 0.0), (0.3, 0.0), (0.22, 0.5), (-0.22, 0.5)], 0.06, (0, sy * 0.42, 1.0), plane='XZ', mat=M['navy'], bevel=0.008)
    group("radome")
    lathe("Radome", [(0, 0.33), (0.4, 0.34), (0.7, 0.3), (0.86, 0.2), (0.93, 0.0)], (-0.25, 0, 1.2), axis='Z', segs=64, mat=M['white'], bevel=0)
    cyl("RadomeBase", 0.34, 0.08, (-0.25, 0, 1.15), axis='Z', segs=64, mat=M['navy'], bevel=0.006)
    box("TrackRadar", (0.18, 0.3, 0.26), (0.08, 0, 1.6), mat=M['white'], bevel=0.02)
    box("TrackFace", (0.01, 0.26, 0.22), (0.17, 0, 1.6), mat=M['dark'], bevel=0)
    box("RadarLED", (0.012, 0.03, 0.03), (0.175, 0.09, 1.68), mat=M['red'], bevel=0)
    group("gun")
    box("Receiver", (0.5, 0.3, 0.3), (0.15, 0, 1.18), mat=M['gunmetal'], bevel=0.015)
    for k in range(6):
        a = radians(k * 60)
        cyl("Barrel%d" % k, 0.022, 1.6, (0.38, cos(a) * 0.07, 1.18 + sin(a) * 0.07), axis='X', segs=16, mat=M['steel'], bevel=0.001)
    tube("BarrelClamp", 0.12, 0.0, 0.06, (0.9, 0, 1.18), axis='X', segs=40, mat=M['gunmetal'], bevel=0.003)
    tube("MuzzleClamp", 0.12, 0.0, 0.05, (1.9, 0, 1.18), axis='X', segs=40, mat=M['gunmetal'], bevel=0.003)
    lathe("FlashHider", [(0, 0.11), (0.12, 0.13), (0.14, 0.13), (0.14, 0.0)], (1.95, 0, 1.18), axis='X', segs=40, mat=M['dark'], bevel=0)
    tube("BarrelHeat", 0.1, 0.09, 0.06, (1.82, 0, 1.18), axis='X', segs=32, mat=M['amber'], bevel=0)
    cyl("Drum", 0.24, 0.5, (-0.25, -0.25, 0.92), axis='Y', segs=48, rot=(0, 0, 0), mat=M['navy'], bevel=0.01)
    pipe("FeedChute", [(-0.1, -0.1, 1.0), (0.05, -0.05, 1.12), (0.15, 0, 1.16)], 0.04, mat=M['dark'])
    for sy in (-1, 1):
        pipe("Coolant%d" % sy, [(-0.3, sy * 0.3, 0.8), (0.0, sy * 0.25, 1.05), (0.4, sy * 0.15, 1.2), (0.85, sy * 0.1, 1.24)], 0.018, mat=M['cable'])
    text("Stencil", "MK-15 // OZ NAVAL", 0.05, (-0.05, -0.401, 0.92), rot=(90, 0, 0), mat=M['engrave'])

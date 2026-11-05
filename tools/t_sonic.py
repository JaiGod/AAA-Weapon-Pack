# t_sonic.py - "SONIC CANNON" (Outbreak Zero TD)
# Real LRAD-style long-range acoustic device: round emitter head packed with a hex array of drivers,
# pan/tilt yoke on a pedestal, finned amplifier rack - plus Genesis supersonic shock-rings out front.
from math import degrees, sqrt
from wlib import *
from t_common import *

THEME = "cool"


def build(M):
    tmats(M)
    M['grey'] = pbr('M_Paint_NavyGrey', (0.1, 0.11, 0.115), 0.0, 0.45, wear=0.4, bare=(0.4, 0.4, 0.41), scratch=0.35, dirt=0.45, coat=0.2, seed=43)
    begin_weapon("sonic")
    pad(M, r=1.15)
    B = 0.006
    # ---------------- pedestal + yaw
    group("pedestal")
    cyl("PedFoot", 0.42, 0.08, (0, 0, 0), axis='Z', segs=8, phase=22.5, mat=M['grey'], bevel=B)
    lathe("Pedestal", [(0, 0.26), (0.1, 0.2), (0.55, 0.15), (0.6, 0.18)], (0, 0, 0.08), axis='Z', segs=48, mat=M['grey'], bevel=0.004)
    for i in range(8):
        a = radians(i * 45 + 22.5)
        screw("FootBolt%d" % i, (cos(a) * 0.36, sin(a) * 0.36, 0.08), axis='Z', r=0.014, mat=M['steel'])
    tube("YawRing", 0.22, 0.12, 0.05, (0, 0, 0.68), axis='Z', segs=48, mat=M['brushed'], bevel=0.003)
    box("YokeBase", (0.34, 0.86, 0.08), (0, 0, 0.77), mat=M['grey'], bevel=B)
    for sy in (-1, 1):
        prism("YokeArm%d" % sy, [(-0.16, 0.0), (0.16, 0.0), (0.1, 0.5), (-0.1, 0.5)], 0.05, (0, sy * 0.41, 0.81), plane='XZ', mat=M['grey'], bevel=B)
        cyl("TiltHub%d" % sy, 0.08, 0.06, (0, sy * 0.38 - 0.03, 1.25), axis='Y', segs=40, mat=M['brushed'], bevel=0.004)
        cyl("TiltMotor%d" % sy, 0.06, 0.12, (0, sy * 0.44 - (0.12 if sy < 0 else 0), 1.25), axis='Y', segs=32, mat=M['white'], bevel=0.004)
    # ---------------- emitter head
    group("head")
    hx, hz, R = 0.0, 1.25, 0.6
    cyl("HeadShell", R, 0.24, (hx - 0.2, 0, hz), axis='X', segs=72, mat=M['grey'], bevel=0.01)
    lathe("HeadBack", [(0, 0.0), (0.0, 0.45), (0.06, 0.58), (0.06, R)], (hx - 0.26, 0, hz), axis='X', segs=72, mat=M['grey'], bevel=0)
    tube("Bezel", R + 0.03, R - 0.05, 0.08, (hx + 0.03, 0, hz), axis='X', segs=72, mat=M['dark'], bevel=0.004)
    cyl("Baffle", R - 0.02, 0.01, (hx + 0.04, 0, hz), axis='X', segs=72, mat=M['dark'], bevel=0)
    tube("BezelGlow", R - 0.045, R - 0.06, 0.012, (hx + 0.1, 0, hz), axis='X', segs=72, mat=M['cyan'], bevel=0)
    # hex array of drivers
    sp = 0.135
    k = 0
    for q in range(-4, 5):
        for r_ in range(-4, 5):
            y = sp * (q + r_ / 2)
            z = sp * (r_ * sqrt(3) / 2)
            if sqrt(y * y + z * z) > R - 0.11:
                continue
            c = (hx + 0.05, y, hz + z)
            tube("DrvRim%02d" % k, 0.062, 0.05, 0.035, c, axis='X', segs=28, mat=M['rubber'], bevel=0.002)
            lathe("DrvCone%02d" % k, [(0.0, 0.0), (0.004, 0.018), (0.012, 0.022), (0.035, 0.052), (0.035, 0.0)], c, axis='X', segs=28, mat=M['polymer'], bevel=0)
            lathe("DrvCap%02d" % k, [(0.0, 0.0), (0.004, 0.018), (0.012, 0.0)], (c[0] + 0.003, c[1], c[2]), axis='X', segs=20, mat=M['chrome'], bevel=0)
            k += 1
    # centre waveguide horn
    lathe("Horn", [(0, 0.02), (0.04, 0.04), (0.08, 0.085), (0.1, 0.1)], (hx + 0.03, 0, hz), axis='X', segs=40, mat=M['chrome'], bevel=0)
    # handles + side labels
    for sz in (-1, 1):
        pipe("Handle%d" % sz, [(hx - 0.3, -0.25, hz + sz * 0.6), (hx - 0.28, -0.25, hz + sz * 0.67), (hx - 0.12, -0.25, hz + sz * 0.67), (hx - 0.1, -0.25, hz + sz * 0.6)], 0.012, smooth=False, mat=M['dark'])
    text("HeadTxt", "LRAD-X  //  GENESIS ACOUSTICS", 0.035, (hx - 0.05, -0.604, hz + 0.3), rot=(90, 0, 0), mat=M['engrave'])
    text("WarnTxt", "CAUTION  165 dB", 0.03, (hx - 0.05, -0.604, hz - 0.32), rot=(90, 0, 0), mat=M['hazard'])
    # ---------------- amplifier rack
    group("amp")
    box("AmpRack", (0.5, 0.4, 0.42), (-0.6, -0.55, 0.21), rot=(0, 0, 20), mat=M['grey'], bevel=B)
    for i in range(10):
        a = radians(20)
        off = -0.2 + i * 0.044
        box("AmpFin%d" % i, (0.006, 0.36, 0.14), (-0.6 + off * cos(a), -0.55 + off * sin(a), 0.49), rot=(0, 0, 20), mat=M['brushed'], bevel=0.001)
    box("AmpPanel", (0.004, 0.3, 0.26), (-0.6 + 0.25 * cos(radians(20)), -0.55 + 0.25 * sin(radians(20)), 0.22), rot=(0, 0, 20), mat=M['dark'], bevel=0)
    for i in range(6):
        box("AmpMeter%d" % i, (0.006, 0.02, 0.012 + i * 0.012), (-0.6 + 0.253 * cos(radians(20)), -0.55 + 0.253 * sin(radians(20)) - 0.1 + i * 0.04, 0.16 + i * 0.006), rot=(0, 0, 20), mat=M['cyan'] if i < 5 else M['red'], bevel=0)
    pipe("AmpCable", [(-0.45, -0.4, 0.3), (-0.2, -0.2, 0.15), (0.0, -0.25, 0.5), (0.02, -0.3, 0.8), (-0.1, -0.35, 1.1), (-0.32, -0.2, 1.2)], 0.018, mat=M['cable'])
    # ---------------- supersonic shock rings (sci-fi)
    group("rings")
    M['shock'] = pbr('M_Glow_Shock', (0.02, 0.12, 0.16), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(0.2, 0.75, 1.0), estr=3.5, seed=44)
    for i, (x, rr) in enumerate(((0.35, 0.5), (0.65, 0.56), (1.0, 0.62))):
        tube("Shock%d" % i, rr, rr - 0.006, 0.004, (hx + x, 0, hz), axis='X', segs=96, mat=M['shock'], bevel=0)

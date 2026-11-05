# t_accel.py - "PARTICLE ACCELERATOR" (Outbreak Zero TD, Wonder Weapon)
# A short linear accelerator on a heavy turntable: segmented quadrupole magnet stack (copper coils in
# steel yokes), vacuum beamline, RF cavity, cryo feeds, capacitor bank and a glowing charge chamber.
from math import degrees
from wlib import *
from t_common import *

THEME = "cool"


def build(M):
    tmats(M)
    begin_weapon("accel")
    pad(M, r=1.5)
    group("base")
    cyl("Turntable", 0.75, 0.2, (0, 0, 0), axis='Z', segs=64, mat=M['steel'], bevel=0.01)
    tube("TTRing", 0.78, 0.7, 0.04, (0, 0, 0.2), axis='Z', segs=64, mat=M['brushed'], bevel=0.003)
    box("Bed", (2.6, 0.7, 0.18), (0.3, 0, 0.33), mat=M['white'], bevel=0.015)
    for x in (-0.6, 0.3, 1.2):
        box("Support%d" % int(x * 10), (0.14, 0.5, 0.3), (x, 0, 0.57), mat=M['gunmetal'], bevel=0.01)
    # beamline + magnets
    group("magnets")
    zb = 0.86
    cyl("Beamline", 0.06, 2.9, (-1.1, 0, zb), axis='X', segs=32, mat=M['chrome'], bevel=0.002)
    for i in range(6):
        x = -0.75 + i * 0.36
        box("Yoke%d" % i, (0.2, 0.46, 0.46), (x, 0, zb), mat=M['od'] if i % 2 else M['steel'], bevel=0.012)
        for k in range(4):
            a = radians(45 + k * 90)
            cyl("Coil%d_%d" % (i, k), 0.07, 0.22, (x - 0.11, cos(a) * 0.14, zb + sin(a) * 0.14), axis='X', segs=24, mat=M['copper'], bevel=0.003)
        tube("YokeGlow%d" % i, 0.085, 0.065, 0.02, (x + 0.1, 0, zb), axis='X', segs=32, mat=M['cyan'], bevel=0)
    # RF cavity + charge chamber at the rear
    group("chamber")
    lathe("RFCavity", [(0, 0.08), (0.05, 0.22), (0.25, 0.24), (0.3, 0.08)], (-1.3, 0, zb), axis='X', segs=48, mat=M['brushed'], bevel=0)
    cyl("Chamber", 0.26, 0.4, (-1.75, 0, zb), axis='X', segs=48, mat=M['white'], bevel=0.01)
    box("ChamberWin", (0.2, 0.02, 0.16), (-1.55, -0.255, zb), mat=M['glass'], bevel=0.004)
    cyl("ChamberCore", 0.12, 0.3, (-1.7, 0, zb), axis='X', segs=32, mat=M['plasma'], bevel=0)
    # muzzle focusing lens
    group("muzzle")
    lathe("Muzzle", [(0, 0.1), (0.1, 0.2), (0.25, 0.2), (0.3, 0.12), (0.3, 0.05)], (1.8, 0, zb), axis='X', segs=48, mat=M['gunmetal'], bevel=0)
    tube("MuzzleRing", 0.21, 0.19, 0.03, (2.0, 0, zb), axis='X', segs=48, mat=M['violet'], bevel=0)
    cyl("MuzzleLens", 0.11, 0.02, (2.1, 0, zb), axis='X', segs=40, mat=M['lens'], bevel=0)
    # cryo + capacitors
    group("feeds")
    for sy in (-1, 1):
        cyl("Cryo%d" % sy, 0.13, 0.7, (-1.0, sy * 0.95, 0.0), axis='Z', segs=32, mat=M['white'], bevel=0.008)
        tube("CryoBand%d" % sy, 0.133, 0.128, 0.03, (-1.0, sy * 0.95, 0.5), axis='Z', segs=32, mat=M['cyan'], bevel=0)
        pipe("CryoFeed%d" % sy, [(-1.0, sy * 0.95, 0.72), (-0.9, sy * 0.7, 0.95), (-0.4, sy * 0.3, 1.12), (0.4, sy * 0.24, 1.12), (0.9, sy * 0.24, 1.1)], 0.022, mat=M['brushed'])
        for k in range(3):
            cyl("Cap%d_%d" % (sy, k), 0.08, 0.36, (0.6 + k * 0.22, sy * 0.95, 0.0), axis='Z', segs=24, mat=M['gunmetal'], bevel=0.005)
            cyl("CapTop%d_%d" % (sy, k), 0.03, 0.04, (0.6 + k * 0.22, sy * 0.95, 0.36), axis='Z', segs=12, mat=M['copper'], bevel=0.002)
        pipe("CapBus%d" % sy, [(0.6, sy * 0.95, 0.42), (1.04, sy * 0.95, 0.42), (1.0, sy * 0.5, 0.5), (0.7, sy * 0.3, 0.65)], 0.016, mat=M['cable'])
    text("BedTxt", "GENESIS  LINAC-7  //  12 TeV", 0.05, (0.3, -0.352, 0.33), rot=(90, 0, 0), mat=M['engrave'])
    cyl("Beam", 0.02, 1.2, (2.12, 0, zb), axis='X', segs=12, r2=0.006, mat=M['violet'], bevel=0)

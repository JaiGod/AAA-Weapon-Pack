# t_blackhole.py - "BLACK HOLE GENERATOR" (Outbreak Zero TD, Wonder Weapon)
# Genesis containment rig: hex plinth, three curved containment arms, gimbal rings, a pitch-black
# singularity wrapped in a glowing accretion disk, cryo coolant tanks and conduits.
from math import degrees
from wlib import *
from t_common import *

THEME = "violet"


def torus(name, R, r, loc, rot=(0, 0, 0), segs=72, ring=18, mat=None):
    prof = [(r * sin(2 * pi * i / ring), R + r * cos(2 * pi * i / ring)) for i in range(ring)]
    return lathe(name, prof, loc, axis='Z', segs=segs, closed=True, rot=rot, mat=mat, bevel=0)


def build(M):
    tmats(M)
    M['void'] = pbr('M_Singularity', (0.0, 0.0, 0.0), 0.0, 0.03, wear=0.0, scratch=0.0, dirt=0.0, micro=0.0, coat=1.0, seed=51)
    M['frost'] = pbr('M_Glow_Frost', (0.1, 0.25, 0.35), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(0.45, 0.8, 1.0), estr=8.0, seed=52)
    begin_weapon("blackhole")
    pad(M, r=1.35)
    # ---------------- plinth
    group("plinth")
    cyl("Plinth", 0.85, 0.18, (0, 0, 0), axis='Z', segs=6, mat=M['steel'], bevel=0.012)
    cyl("PlinthTop", 0.7, 0.08, (0, 0, 0.18), axis='Z', segs=6, mat=M['white'], bevel=0.01)
    tube("PlinthGlow", 0.62, 0.58, 0.012, (0, 0, 0.26), axis='Z', segs=6, mat=M['violet'], bevel=0)
    lathe("Emitter", [(0, 0.3), (0.06, 0.28), (0.14, 0.12), (0.16, 0.0)], (0, 0, 0.26), axis='Z', segs=48, mat=M['brushed'], bevel=0)
    cyl("EmitterCore", 0.08, 0.04, (0, 0, 0.42), axis='Z', segs=32, mat=M['plasma'], bevel=0)
    text("PlinthTxt", "GENESIS  SINGULARITY  CONTAINMENT  //  CLASS-Ω", 0.03, (0, -0.737, 0.09), rot=(90, 0, 0), mat=M['engrave'])
    # ---------------- three containment arms
    group("arms")
    zc = 1.25
    for i in range(3):
        a = radians(90 + i * 120)
        c, s = cos(a), sin(a)
        pts = [Vector((c * 0.55, s * 0.55, 0.26)), Vector((c * 0.9, s * 0.9, 0.7)), Vector((c * 0.92, s * 0.92, 1.3)), Vector((c * 0.62, s * 0.62, 1.85))]
        pipe("Arm%d" % i, pts, 0.07, mat=M['white'])
        pipe("ArmConduit%d" % i, [p + Vector((-s * 0.09, c * 0.09, 0)) for p in pts], 0.022, mat=M['cable'])
        for k, p in enumerate((pts[1], pts[2])):
            tube("ArmBand%d_%d" % (i, k), 0.085, 0.07, 0.04, p, axis='Z', segs=32, mat=M['violet'], bevel=0)
        cyl("ArmFoot%d" % i, 0.13, 0.08, (c * 0.55, s * 0.55, 0.22), axis='Z', segs=32, mat=M['steel'], bevel=0.006)
        # field projector pointing at the core
        tip = pts[3]
        d = (Vector((0, 0, zc)) - tip).normalized()
        cyl("Projector%d" % i, 0.07, 0.16, tip, axis='Z', segs=32, mat=M['brushed'], bevel=0.004)
        pipe("FieldBeam%d" % i, [tip, tip.lerp(Vector((0, 0, zc)), 0.72)], 0.012, smooth=False, mat=M['violet'])
    # ---------------- gimbal rings
    group("gimbal")
    torus("RingA", 0.62, 0.03, (0, 0, zc), rot=(72, 0, 20), mat=M['chrome'])
    torus("RingB", 0.52, 0.025, (0, 0, zc), rot=(-35, 50, 0), mat=M['chrome'])
    for k, rot in enumerate(((72, 0, 20), (-35, 50, 0))):
        rr = 0.62 if k == 0 else 0.52
        for j in range(6):
            a = radians(j * 60)
            # small emitter nodes on each ring
            v = Vector((cos(a) * rr, sin(a) * rr, 0))
            v.rotate(Euler([radians(x) for x in rot]))
            cyl("Node%d_%d" % (k, j), 0.035, 0.03, Vector((0, 0, zc)) + v, axis='Z', segs=16, mat=M['violet'], bevel=0)
    # ---------------- the singularity + accretion disk
    group("core")
    lathe("Singularity", [(-0.22 + 0.44 * i / 24, (max(0.0, 0.22 ** 2 - (-0.22 + 0.44 * i / 24) ** 2)) ** 0.5) for i in range(25)], (0, 0, zc), axis='Z', segs=64, mat=M['void'], bevel=0)
    lathe("PhotonRing", [(0.0, 0.235), (0.006, 0.25), (0.0, 0.265), (-0.006, 0.25)], (0, 0, zc), axis='Z', segs=72, closed=True, rot=(80, 0, 15), mat=M['amber'], bevel=0)
    lathe("Accretion", [(0.0, 0.28), (0.008, 0.36), (0.004, 0.5), (0.0, 0.58), (-0.004, 0.5), (-0.008, 0.36)], (0, 0, zc), axis='Z', segs=96, closed=True, rot=(12, 0, 0), mat=M['plasma'], bevel=0)
    lathe("Lensing", [(-0.3 + 0.6 * i / 20, (max(0.0, 0.3 ** 2 - (-0.3 + 0.6 * i / 20) ** 2)) ** 0.5) for i in range(21)], (0, 0, zc), axis='Z', segs=48, mat=M['glass'], bevel=0)
    # ---------------- cryo coolant tanks
    group("cryo")
    for i in range(3):
        a = radians(30 + i * 120)
        x, y = cos(a) * 1.0, sin(a) * 1.0
        cyl("Cryo%d" % i, 0.14, 0.62, (x, y, 0.0), axis='Z', segs=40, mat=M['white'], bevel=0.008)
        lathe("CryoDome%d" % i, [(0, 0.14), (0.06, 0.12), (0.12, 0.05), (0.13, 0.0)], (x, y, 0.62), axis='Z', segs=40, mat=M['white'], bevel=0)
        for k in range(3):
            tube("CryoBand%d_%d" % (i, k), 0.143, 0.138, 0.025, (x, y, 0.12 + k * 0.18), axis='Z', segs=40, mat=M['frost'], bevel=0)
        box("CryoWindow%d" % i, (0.02, 0.06, 0.3), (x * 0.86, y * 0.86, 0.33), rot=(0, 0, degrees(a)), mat=M['frost'], bevel=0)
        pipe("CryoPipe%d" % i, [(x, y, 0.76), (x * 0.95, y * 0.95, 0.9), (x * 0.7, y * 0.7, 0.62), (x * 0.5, y * 0.5, 0.3)], 0.025, mat=M['brushed'])

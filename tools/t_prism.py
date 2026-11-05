# t_prism.py - "GENESIS PRISM" (Outbreak Zero TD, adaptive damage type)
# A floating hex crystal held in a magnetic cradle above a lab pedestal; three emitter fins tuned to
# different damage spectra (fire / ice / energy), orbit rings and a refracted output beam.
from math import degrees
from wlib import *
from t_common import *

THEME = "cool"


def build(M):
    tmats(M)
    M['crystal'] = glass_mat('M_Prism_Crystal', (0.75, 0.9, 1.0), 0.04, 1.9)
    M['fire'] = pbr('M_Glow_Fire', (0.3, 0.06, 0.01), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(1.0, 0.3, 0.05), estr=16.0, seed=71)
    begin_weapon("prism")
    pad(M, r=1.1)
    group("pedestal")
    cyl("Base", 0.7, 0.12, (0, 0, 0), axis='Z', segs=6, phase=30, mat=M['steel'], bevel=0.01)
    lathe("Pedestal", [(0, 0.5), (0.1, 0.42), (0.55, 0.22), (0.62, 0.3), (0.66, 0.3)], (0, 0, 0.12), axis='Z', segs=6, phase=30, mat=M['white'], bevel=0.006)
    tube("PedGlow", 0.305, 0.29, 0.02, (0, 0, 0.78), axis='Z', segs=6, phase=30, mat=M['cyan'], bevel=0)
    lathe("Cradle", [(0, 0.3), (0.05, 0.25), (0.08, 0.1), (0.08, 0.0)], (0, 0, 0.78), axis='Z', segs=48, mat=M['brushed'], bevel=0)
    cyl("Emitter", 0.07, 0.04, (0, 0, 0.86), axis='Z', segs=32, mat=M['plasma'], bevel=0)
    text("PedTxt", "GENESIS  PRISM  //  ADAPTIVE SPECTRUM", 0.028, (0, -0.6, 0.06), rot=(90, 0, 0), mat=M['engrave'])
    # three tuned emitter fins
    group("fins")
    for i, mat in enumerate((M['fire'], M['cyan'], M['violet'])):
        a = radians(90 + i * 120)
        c, s = cos(a), sin(a)
        beam("Fin%d" % i, (c * 0.45, s * 0.45, 0.4), (c * 0.62, s * 0.62, 1.55), 0.12, 0.05, M['white'], bevel=0.008)
        beam("FinStrip%d" % i, (c * 0.475, s * 0.475, 0.5), (c * 0.635, s * 0.635, 1.5), 0.03, 0.055, mat, bevel=0)
        cyl("FinNode%d" % i, 0.06, 0.08, (c * 0.62, s * 0.62, 1.55), axis='Z', segs=24, mat=M['brushed'], bevel=0.004)
        pipe("FinBeam%d" % i, [(c * 0.6, s * 0.6, 1.5), (c * 0.08, s * 0.08, 1.35)], 0.008, smooth=False, mat=mat)
    # floating crystal (elongated hex bipyramid) + inner core
    group("crystal")
    zc = 1.35
    rings = [[(0, 0, zc - 0.62)]]
    for z, r in ((-0.3, 0.2), (0.3, 0.2)):
        rings.append([(r * cos(radians(30 + k * 60)), r * sin(radians(30 + k * 60)), zc + z) for k in range(6)])
    rings.append([(0, 0, zc + 0.62)])
    loft("Crystal", rings, mat=M['crystal'], bevel=0, sharp=10)
    lathe("Core", [(-0.18, 0.0), (-0.1, 0.06), (0.1, 0.06), (0.18, 0.0)], (0, 0, zc), axis='Z', segs=24, mat=M['plasma'], bevel=0)
    for k, (rot, R) in enumerate((((70, 0, 0), 0.42), ((-60, 30, 0), 0.5), ((10, 80, 0), 0.36))):
        tube("Orbit%d" % k, R, R - 0.012, 0.012, (0, 0, zc), axis='Z', segs=72, rot=rot, mat=M['cyan'] if k != 1 else M['violet'], bevel=0)
    # refracted output beam toward the lane
    cyl("OutBeam", 0.025, 1.4, (0.05, 0, zc), axis='X', segs=16, r2=0.008, mat=M['cyan'], bevel=0)

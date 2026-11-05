# t_scrapyard.py - "SCRAP YARD" (Outbreak Zero TD, cash farm)
# Fenced salvage lot: rusted scrap heap of car panels, drums, tyres and girders, an electromagnet crane,
# a scrap-baler press with a stack of crushed bales, and a hand-painted sign.
import random
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"
HERO = (-0.7, 1, -0.45)


def build(M):
    tmats(M)
    rnd = random.Random(21)
    begin_weapon("scrapyard")
    M['dirt'] = pbr('M_Dirt_Packed', (0.09, 0.07, 0.05), 0.0, 0.95, wear=0.2, bare=(0.12, 0.1, 0.07), bare_metal=0.0, scratch=0.0, dirt=0.9, micro=1.0, macro=0.6, seed=61)
    M['carpaint'] = pbr('M_CarPaint_Faded', (0.18, 0.04, 0.03), 0.4, 0.5, wear=0.7, bare=(0.16, 0.07, 0.03), scratch=0.6, dirt=0.8, seed=62)
    M['bluepaint'] = pbr('M_Paint_FadedBlue', (0.04, 0.08, 0.16), 0.0, 0.55, wear=0.6, bare=(0.16, 0.07, 0.03), scratch=0.5, dirt=0.7, seed=63)
    group("ground")
    box("Lot", (4.4, 3.6, 0.08), (0, 0, -0.04), mat=M['dirt'], bevel=0.02)
    # chain-link fence on two sides
    group("fence")
    for i in range(9):
        x = -2.1 + i * 0.525
        pipe("FPostB%d" % i, [(x, 1.75, 0.0), (x, 1.75, 1.1)], 0.025, smooth=False, mat=M['steel'])
    for i in range(7):
        y = -1.75 + i * 0.58
        pipe("FPostL%d" % i, [(-2.15, y, 0.0), (-2.15, y, 1.1)], 0.025, smooth=False, mat=M['steel'])
    for z in (0.1, 1.08):
        pipe("FRailB%d" % int(z * 10), [(-2.15, 1.75, z), (2.1, 1.75, z)], 0.018, smooth=False, mat=M['steel'])
        pipe("FRailL%d" % int(z * 10), [(-2.15, -1.75, z), (-2.15, 1.75, z)], 0.018, smooth=False, mat=M['steel'])
    for k in range(40):
        x = -2.1 + k * 0.105
        pipe("MeshB%d" % k, [(x, 1.75, 0.1), (x + 0.5, 1.75, 1.08)], 0.0035, smooth=False, mat=M['steel'])
        pipe("MeshB2_%d" % k, [(x + 0.5, 1.75, 0.1), (x, 1.75, 1.08)], 0.0035, smooth=False, mat=M['steel'])
    # scrap heap
    group("heap")
    for k in range(26):
        x = rnd.gauss(-0.8, 0.45)
        y = rnd.gauss(0.8, 0.35)
        z = max(0.05, 0.75 - ((x + 0.8) ** 2 + (y - 0.8) ** 2) * 0.9) * rnd.uniform(0.3, 1.0)
        kind = k % 4
        rot = (rnd.uniform(-50, 50), rnd.uniform(-50, 50), rnd.uniform(0, 360))
        if kind == 0:
            box("Panel%d" % k, (rnd.uniform(0.4, 0.8), rnd.uniform(0.3, 0.6), 0.02), (x, y, z), rot=rot, mat=rnd.choice((M['carpaint'], M['bluepaint'], M['rust'])), bevel=0.01)
        elif kind == 1:
            cyl("Drum%d" % k, 0.18, 0.5, (x, y, z), axis='Z', segs=24, rot=rot, mat=M['rust'], bevel=0.006)
        elif kind == 2:
            prof = [(-0.09, 0.14), (-0.09, 0.22), (-0.06, 0.26), (0.06, 0.26), (0.09, 0.22), (0.09, 0.14)]
            lathe("Tyre%d" % k, prof, (x, y, z), axis='Y', segs=32, closed=True, rot=rot, mat=M['rubber'], bevel=0)
        else:
            beam("Girder%d" % k, (x - 0.4, y, z), (x + 0.4, y + rnd.uniform(-0.3, 0.3), z + rnd.uniform(-0.2, 0.3)), 0.08, 0.12, M['rust'], bevel=0.004)
    # wrecked car shell on top
    box("CarShell", (1.1, 0.6, 0.3), (-0.75, 0.75, 0.85), rot=(8, -12, 30), mat=M['carpaint'], bevel=0.05, segs=3)
    box("CarRoof", (0.55, 0.52, 0.18), (-0.8, 0.73, 1.06), rot=(8, -12, 30), mat=M['carpaint'], bevel=0.04, segs=3)
    # crane with electromagnet
    group("crane")
    box("CraneBase", (0.7, 0.7, 0.3), (1.2, 1.1, 0.15), mat=M['hazard'], bevel=0.02)
    cyl("CraneTurret", 0.28, 0.35, (1.2, 1.1, 0.3), axis='Z', segs=32, mat=M['hazard'], bevel=0.01)
    box("Cab", (0.4, 0.35, 0.4), (1.35, 0.95, 0.85), mat=M['hazard'], bevel=0.02)
    box("CabGlass", (0.02, 0.3, 0.25), (1.551, 0.95, 0.9), mat=M['glass'], bevel=0.003)
    boom_a, boom_b = Vector((1.2, 1.1, 0.7)), Vector((-0.3, 0.4, 2.3))
    beam("Boom", boom_a, boom_b, 0.16, 0.2, M['hazard'], bevel=0.01)
    for t in (0.25, 0.5, 0.75):
        p = boom_a.lerp(boom_b, t)
        box("BoomBrace%d" % int(t * 100), (0.06, 0.2, 0.22), p, rot=(0, 0, 25), mat=M['dark'], bevel=0.004)
    pipe("Cable", [boom_b, boom_b - Vector((0, 0, 0.9))], 0.012, smooth=False, mat=M['dark'])
    cyl("Magnet", 0.32, 0.14, boom_b - Vector((0, 0, 1.04)), axis='Z', segs=40, mat=M['gunmetal'], bevel=0.01)
    tube("MagnetGlow", 0.325, 0.31, 0.02, boom_b - Vector((0, 0, 0.98)), axis='Z', segs=40, mat=M['amber'], bevel=0)
    # baler + bales
    group("baler")
    box("Baler", (0.9, 0.7, 0.7), (1.3, -0.9, 0.35), mat=M['bluepaint'], bevel=0.02)
    box("BalerRam", (0.15, 0.5, 0.5), (0.8, -0.9, 0.4), mat=M['steel'], bevel=0.01)
    cyl("BalerPiston", 0.06, 0.5, (0.85, -0.9, 0.4), axis='X', segs=16, mat=M['chrome'], bevel=0.002)
    for k in range(5):
        x, z = 0.2 + (k % 3) * 0.42, 0.18 + (k // 3) * 0.36
        box("Bale%d" % k, (0.4, 0.4, 0.36), (x - 0.4, -1.3, z), rot=(0, 0, rnd.uniform(-6, 6)), mat=rnd.choice((M['rust'], M['carpaint'], M['bluepaint'])), bevel=0.03, segs=2)
    # sign
    group("sign")
    pipe("SignPostL", [(1.3, -1.75, 0.0), (1.3, -1.75, 1.3)], 0.03, smooth=False, mat=M['wood'])
    pipe("SignPostR", [(2.0, -1.75, 0.0), (2.0, -1.75, 1.3)], 0.03, smooth=False, mat=M['wood'])
    box("SignBoard", (0.9, 0.04, 0.42), (1.65, -1.78, 1.12), rot=(0, 3, 0), mat=M['wood'], bevel=0.01)
    text("SignTxt", "SCRAP 4 CASH", 0.12, (1.65, -1.802, 1.16), rot=(90, 3, 0), mat=M['hazard'])
    text("SignTxt2", "WE BUY ANYTHING", 0.05, (1.65, -1.802, 1.02), rot=(90, 3, 0), mat=M['engrave'])

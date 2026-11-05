# t_supply.py - "QUARTERMASTER / BLACK MARKET" supply depot (Outbreak Zero TD, cash business)
# Tarp-roofed market stall: pallets of crates, ammo cans, a cash register on a table, a neon OPEN sign,
# fuel jerrycans, a generator and string lights.
import random
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"


def build(M):
    tmats(M)
    rnd = random.Random(31)
    begin_weapon("supply")
    group("ground")
    box("Floor", (2.6, 2.0, 0.08), (0, 0, -0.04), mat=M['concrete'], bevel=0.02)
    group("stall")
    for x in (-1.15, 1.15):
        for y in (-0.85, 0.85):
            pipe("Pole%d%d" % (int(x * 10), int(y * 10)), [(x, y, 0.0), (x, y, 1.6 if y < 0 else 1.35)], 0.025, smooth=False, mat=M['steel'])
    box("Tarp", (2.45, 1.85, 0.02), (0, 0, 1.48), rot=(8, 0, 0), mat=M['tan'], bevel=0.0)
    for k in range(9):
        x = -1.1 + k * 0.275
        cyl("Bulb%d" % k, 0.025, 0.04, (x, -0.86, 1.52 - abs(k - 4) * 0.015), axis='Z', segs=12, mat=M['amber'], bevel=0)
    pipe("LightString", [(-1.15, -0.86, 1.56), (0, -0.86, 1.49), (1.15, -0.86, 1.56)], 0.004, mat=M['cable'])
    # table + register
    group("counter")
    box("Table", (1.4, 0.55, 0.06), (0.2, -0.45, 0.75), mat=M['wood'], bevel=0.006)
    for x in (-0.45, 0.85):
        for y in (-0.68, -0.22):
            box("Leg%d%d" % (int(x * 10), int(y * 10)), (0.05, 0.05, 0.72), (x, y, 0.36), mat=M['wood'], bevel=0.004)
    box("Register", (0.3, 0.25, 0.14), (0.45, -0.45, 0.85), mat=M['gunmetal'], bevel=0.015)
    box("RegScreen", (0.16, 0.02, 0.09), (0.45, -0.58, 0.97), rot=(-20, 0, 0), mat=M['glowgreen'], bevel=0)
    box("CashStack", (0.14, 0.07, 0.04), (0.0, -0.4, 0.8), mat=pbr('M_Cash', (0.2, 0.32, 0.18), 0.0, 0.7, wear=0.1, seed=72), bevel=0.003)
    box("CashStack2", (0.14, 0.07, 0.03), (0.02, -0.38, 0.835), rot=(0, 0, 12), mat=pbr('M_Cash', (0.2, 0.32, 0.18), 0.0, 0.7, wear=0.1, seed=72), bevel=0.003)
    box("Sign", (0.7, 0.04, 0.22), (0.2, -0.86, 1.25), mat=M['dark'], bevel=0.01)
    text("SignTxt", "OPEN 24/7", 0.12, (0.2, -0.882, 1.25), rot=(90, 0, 0), mat=M['red'])
    # crates + cans
    group("stock")
    for k in range(7):
        x = -0.9 + (k % 3) * 0.42
        y = 0.45 + (k // 3) * 0.0
        z = 0.15 + (k // 3) * 0.3
        box("Crate%d" % k, (0.4, 0.4, 0.3), (x, y, z), rot=(0, 0, rnd.uniform(-6, 6)), mat=M['od'] if k % 2 else M['wood'], bevel=0.01)
    box("Pallet", (1.3, 0.9, 0.1), (-0.5, 0.45, 0.0), mat=M['wood'], bevel=0.005)
    for k in range(4):
        box("AmmoCan%d" % k, (0.28, 0.12, 0.18), (0.75, 0.3 + k * 0.14, 0.09), mat=M['od'], bevel=0.01)
    for k in range(3):
        box("Jerry%d" % k, (0.12, 0.3, 0.38), (1.0, -0.2 + k * 0.17, 0.19), mat=pbr('M_Paint_Red', (0.32, 0.03, 0.02), 0.0, 0.35, wear=0.45, bare=(0.35, 0.35, 0.36), scratch=0.4, dirt=0.5, coat=0.3, seed=41), bevel=0.02)
    box("Gen", (0.45, 0.32, 0.3), (-1.0, -0.55, 0.15), mat=M['hazard'], bevel=0.015)
    pipe("GenCable", [(-0.8, -0.55, 0.1), (-0.6, -0.7, 0.02), (-1.1, -0.85, 1.4)], 0.012, mat=M['cable'])

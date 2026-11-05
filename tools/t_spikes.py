# t_spikes.py - "SPIKE TRAP" (Outbreak Zero TD) - sits ON the road
# Diamond-plate road panel, hydraulic rams, rows of hardened conical spikes popping out of slots,
# hazard-striped frame, warning lamps and grime.
import random
from math import degrees
from wlib import *
from t_common import *

THEME = "warm"
HERO = (-0.6, 1, -0.75)


def build(M):
    tmats(M)
    begin_weapon("spikes")
    rnd = random.Random(4)
    W, L = 1.4, 1.0
    # ---------------- asphalt patch it is set into
    group("road")
    M['asphalt'] = pbr('M_Asphalt', (0.03, 0.03, 0.032), 0.0, 0.85, wear=0.2, bare=(0.08, 0.08, 0.08), bare_metal=0.0, scratch=0.1, dirt=0.6, micro=1.0, macro=0.4, seed=53)
    box("Asphalt", (2.4, 1.9, 0.08), (0, 0, -0.04), mat=M['asphalt'], bevel=0.01)
    box("LaneLine", (2.4, 0.1, 0.004), (0, 0.8, 0.002), mat=M['hazard'], bevel=0)
    # ---------------- frame + plate
    group("frame")
    for sy in (-1, 1):
        box("FrameLong%d" % sy, (W + 0.12, 0.06, 0.07), (0, sy * (L / 2 + 0.03), 0.035), mat=M['hazard'], bevel=0.006)
    for sx in (-1, 1):
        box("FrameShort%d" % sx, (0.06, L + 0.12, 0.07), (sx * (W / 2 + 0.03), 0, 0.035), mat=M['hazard'], bevel=0.006)
    for k in range(10):
        box("Stripe%d" % k, (0.05, 0.062, 0.071), (-W / 2 + 0.07 + k * 0.14, -(L / 2 + 0.03), 0.035), rot=(0, 0, 45), mat=M['dark'], bevel=0)
    rows, cols = 5, 7
    cut = cutters("Slots", [('box', (0.07, 0.07, 0.1), (-W / 2 + 0.1 + c * (W - 0.2) / (cols - 1), -L / 2 + 0.1 + r * (L - 0.2) / (rows - 1), 0.05)) for r in range(rows) for c in range(cols)])
    box("Plate", (W, L, 0.05), (0, 0, 0.025), mat=M['steel'], bevel=0.004, cut=cut)
    # diamond-plate bumps
    for i in range(140):
        x = rnd.uniform(-W / 2 + 0.03, W / 2 - 0.03)
        y = rnd.uniform(-L / 2 + 0.03, L / 2 - 0.03)
        gx = -W / 2 + 0.1 + round((x + W / 2 - 0.1) / ((W - 0.2) / (cols - 1))) * (W - 0.2) / (cols - 1)
        gy = -L / 2 + 0.1 + round((y + L / 2 - 0.1) / ((L - 0.2) / (rows - 1))) * (L - 0.2) / (rows - 1)
        if abs(x - gx) < 0.06 and abs(y - gy) < 0.06:
            continue
        box("Tread%03d" % i, (0.03, 0.008, 0.004), (x, y, 0.051), rot=(0, 0, 45 if i % 2 else -45), mat=M['steel'], bevel=0)
    # ---------------- spikes
    group("spikes")
    for r in range(rows):
        for c in range(cols):
            x = -W / 2 + 0.1 + c * (W - 0.2) / (cols - 1)
            y = -L / 2 + 0.1 + r * (L - 0.2) / (rows - 1)
            h = 0.22 + rnd.uniform(-0.03, 0.03)
            tilt = (rnd.uniform(-6, 6), rnd.uniform(-6, 6), 0)
            mat = M['steel'] if (r + c) % 3 else M['rust']
            lathe("Spike%d_%d" % (r, c), [(0, 0.03), (0.02, 0.03), (0.05, 0.026), (h, 0.0)], (x, y, 0.0), axis='Z', segs=16, rot=tilt, mat=mat, bevel=0)
            cyl("SpikeCollar%d_%d" % (r, c), 0.034, 0.012, (x, y, 0.045), axis='Z', segs=16, mat=M['dark'], bevel=0)
    # ---------------- hydraulic rams + lamps
    group("hydraulics")
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 + 0.13), sy * (L / 2 - 0.15)
            box("RamBlock%d%d" % (sx, sy), (0.14, 0.16, 0.08), (x, y, 0.04), mat=M['gunmetal'], bevel=0.006)
            cyl("Ram%d%d" % (sx, sy), 0.035, 0.14, (x, y, 0.08), axis='Z', segs=20, mat=M['gunmetal'], bevel=0.002)
            cyl("RamRod%d%d" % (sx, sy), 0.018, 0.06, (x, y, 0.22), axis='Z', segs=16, mat=M['chrome'], bevel=0.001)
            lathe("Lamp%d%d" % (sx, sy), [(0, 0.03), (0.03, 0.03), (0.05, 0.015), (0.055, 0.0)], (x, y + sy * 0.0, 0.08), axis='Z', segs=20, mat=M['amber'], bevel=0)
        pipe("Hose%d" % sx, [(sx * (W / 2 + 0.13), -(L / 2 - 0.15), 0.1), (sx * (W / 2 + 0.2), 0, 0.06), (sx * (W / 2 + 0.13), (L / 2 - 0.15), 0.1)], 0.012, mat=M['cable'])
    text("PlateTxt", "SPIKE STRIP  //  DO NOT CROSS", 0.04, (0, -(L / 2 + 0.065), 0.04), rot=(90, 0, 0), mat=M['engrave'])

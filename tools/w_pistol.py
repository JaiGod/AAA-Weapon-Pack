
# P-9 "Warden" 9x19mm striker-fired service pistol - Jaking Armory
from wlib import *

def build(M):
    root = begin_weapon("P9_Warden")
    BZ = 0.026          # bore axis height
    W = 0.0245          # slide width
    G = M['gunmetal']; ST = M['steel']; P = M['polymer']; R = M['rubber']
    slide_m = pbr('M_P9_Slide_Nitride', (0.022, 0.023, 0.025), 0.9, 0.34, wear=0.55, bare=(0.6, 0.6, 0.61), brushed=0.05, aniso=0.25, seed=31)
    barrel_m = pbr('M_P9_Barrel_TiN', (0.55, 0.40, 0.12), 1.0, 0.28, wear=0.15, bare=(0.72, 0.64, 0.42), scratch=0.2, seed=32)
    trit = emit_mat('M_Tritium_Green', (0.30, 1.0, 0.25), 6.0)

    # ---------------- slide
    items = [('box', (0.034, 0.016, 0.013), (0.030, -0.0055, 0.0405), (0, 0, 0)),          # ejection port (top right)
             ('cyl', 0.0072, 0.03, (0.115, 0, BZ), 'X', 28),                                 # muzzle opening
             ('box', (0.036, 0.0185, 0.003), (-0.040, 0, 0.0405), (0, 0, 0))]                # optic cut
    for s in (1, -1):
        items.append(('box', (0.20, 0.006, 0.006), (0.020, s * W / 2, 0.040), (45, 0, 0)))  # top chamfers
        for i in range(9):                                                                   # rear serrations
            items.append(('box', (0.0014, 0.0024, 0.024), (-0.069 + i * 0.0034, s * W / 2, 0.026), (0, -12, 0)))
        for i in range(7):                                                                   # front serrations
            items.append(('box', (0.0014, 0.0024, 0.020), (0.078 + i * 0.0034, s * W / 2, 0.028), (0, -12, 0)))
    sl_cut = cutters("slide_cut", items)
    slide = fillet([(-0.075, 0.0115, 0.001), (0.1155, 0.0115, 0.001), (0.1155, 0.036, 0.002), (0.112, 0.040, 0.002),
                    (-0.0725, 0.040, 0.002), (-0.075, 0.037, 0.001)], 0.001, 2)
    prism("Slide", slide, W, mat=slide_m, bevel=0.0007, cut=sl_cut)
    box("Slide_Backplate", (0.0016, 0.0165, 0.022), (-0.0755, 0, 0.026), mat=G, bevel=0.0004)
    cyl("Striker_Indicator", 0.0022, 0.0016, (-0.0775, 0, 0.022), segs=16, mat=pbr('M_Paint_Red', (0.5, 0.02, 0.02), 0.0, 0.4, wear=0.1, seed=33), bevel=0.0002)
    box("Optic_Plate", (0.034, 0.0172, 0.0024), (-0.040, 0, 0.0392), mat=G, bevel=0.0004)
    for x in (-0.052, -0.028):
        screw("Optic_Screw_%d" % int(-x * 1000), (x, 0, 0.0404), axis='Z', r=0.0016, mat=M['dark'])
    box("Extractor", (0.014, 0.0015, 0.004), (0.040, -0.0125, 0.031), mat=M['dark'], bevel=0.0003)

    # barrel (TiN gold), visible in the ejection port and at the muzzle
    lathe("Barrel", [(0.012, 0.0046), (0.012, 0.0068), (0.1145, 0.0068), (0.1145, 0.0046)], (0, 0, BZ), segs=32, closed=True, mat=barrel_m, bevel=0.0003)
    box("Barrel_Hood", (0.033, 0.0102, 0.0105), (0.031, 0, 0.0345), mat=barrel_m, bevel=0.0005)

    # sights with tritium inserts
    prism("Rear_Sight", fillet([(-0.0115, 0), (0.0115, 0), (0.0115, 0.0072), (0.0035, 0.0072), (0.0035, 0.0034), (-0.0035, 0.0034), (-0.0035, 0.0072), (-0.0115, 0.0072)], 0.0006, 2),
          0.009, loc=(-0.062, 0, 0.040), plane='YZ', mat=M['dark'], bevel=0.0004)
    for y in (-0.0065, 0.0065):
        cyl("Rear_Dot_%s" % ("R" if y < 0 else "L"), 0.0011, 0.0006, (-0.0668, y, 0.0450), segs=12, mat=trit, bevel=0, wn=False)
    prism("Front_Sight", [(-0.0018, 0), (0.0018, 0), (0.0016, 0.0068), (-0.0016, 0.0068)], 0.006, loc=(0.104, 0, 0.040), plane='YZ', mat=M['dark'], bevel=0.0003)
    cyl("Front_Dot", 0.0011, 0.0006, (0.1004, 0, 0.0442), segs=12, mat=trit, bevel=0, wn=False)

    text("Mark_Slide_R", "P-9 WARDEN", 0.0042, (-0.020, -W / 2 - 0.0001, 0.0262), mat=M['engrave'])
    text("Mark_Slide_R2", "9x19mm", 0.0030, (0.064, -W / 2 - 0.0001, 0.0175), mat=M['engrave'])
    text("Mark_Slide_L", "JAKING ARMORY", 0.0040, (0.020, W / 2 + 0.0001, 0.0262), rot=(90, 0, 180), mat=M['engrave'])

    # ---------------- polymer frame
    fr = fillet([(-0.074, 0.0115, 0.001), (0.112, 0.0115, 0.001), (0.112, -0.003, 0.002), (0.060, -0.005, 0.002), (0.054, -0.010, 0.003),
                 (0.052, -0.031, 0.006), (0.046, -0.038, 0.004), (0.004, -0.038, 0.004), (-0.002, -0.032, 0.004), (-0.006, -0.022, 0.003),
                 (-0.014, -0.024, 0.004), (-0.020, -0.045, 0.008), (-0.027, -0.070, 0.008), (-0.033, -0.093, 0.004), (-0.035, -0.099, 0.002),
                 (-0.069, -0.101, 0.002), (-0.071, -0.094, 0.004), (-0.065, -0.058, 0.012), (-0.064, -0.030, 0.006), (-0.072, -0.012, 0.004),
                 (-0.088, -0.002, 0.003), (-0.090, 0.004, 0.002), (-0.084, 0.008, 0.002), (-0.076, 0.006, 0.001)], 0.003, 3)
    guard = prism("guard_cut", fillet([(0.046, -0.009), (0.046, -0.030), (0.040, -0.034), (0.006, -0.034), (0.001, -0.028), (-0.001, -0.012)], 0.003, 3),
                  0.05, cutter=True)
    rail = cutters("rail_cut", [('box', (0.004, 0.03, 0.006), (x, 0, -0.004), (0, 0, 0)) for x in (0.072, 0.084, 0.096)] +
                   [('cyl', 0.0045, 0.05, (-0.081, 0, -0.060), 'Y', 20)])
    prism("Frame", fr, 0.0225, mat=P, bevel=0.0012, segs=3, cut=[guard, rail])
    gp = fillet([(-0.016, -0.028), (-0.023, -0.058), (-0.030, -0.087), (-0.065, -0.089), (-0.061, -0.056), (-0.060, -0.030)], 0.005, 3)
    prism("Grip_Panel", gp, 0.0262, mat=R, bevel=0.0018, segs=3)
    prism("Trigger", fillet([(0.026, -0.004), (0.032, -0.004), (0.030, -0.016), (0.027, -0.026), (0.022, -0.031), (0.020, -0.029), (0.023, -0.020), (0.024, -0.010)], 0.001, 2),
          0.006, mat=P, bevel=0.0005)
    box("Trigger_Safety", (0.002, 0.0016, 0.008), (0.0262, 0, -0.018), rot=(0, 10, 0), mat=M['dark'], bevel=0.0002)
    prism("Slide_Stop", fillet([(0.002, 0.006), (0.030, 0.006), (0.032, 0.0098), (0.004, 0.0108), (-0.004, 0.0092)], 0.001, 2), 0.0018, loc=(0, 0.0122, 0), mat=ST, bevel=0.0003)
    for s in (1, -1):
        box("Takedown_%s" % ("L" if s > 0 else "R"), (0.009, 0.0014, 0.0038), (0.046, s * 0.0118, 0.0045), mat=ST, bevel=0.0003)
    cyl("Pin_Trigger", 0.0016, 0.0236, (0.040, -0.0118, -0.0005), axis='Y', segs=14, mat=ST, bevel=0.0002)
    cyl("Pin_Locking", 0.0016, 0.0236, (0.010, -0.0118, 0.0045), axis='Y', segs=14, mat=ST, bevel=0.0002)
    lathe("Mag_Release", [(0, 0.0001), (0, 0.0045), (0.0022, 0.0045), (0.0026, 0.0038), (0.0026, 0.0001)], (-0.004, 0.0112, -0.013), axis='Y', segs=20, mat=P, bevel=0.0002)
    text("Mark_Frame", "JAKING ARMORY", 0.0024, (0.084, -0.01135, 0.004), mat=M['engrave'])
    text("Mark_Grip", "P-9", 0.0050, (-0.044, -0.01320, -0.038), mat=M['engrave'])

    # ---------------- magazine
    group('mag')
    prism("Magazine_Body", [(-0.022, -0.020), (-0.037, -0.094), (-0.067, -0.094), (-0.052, -0.020)], 0.020, mat=ST, bevel=0.0006)
    prism("Magazine_Baseplate", fillet([(-0.0345, -0.0985), (-0.0705, -0.1005), (-0.0725, -0.1095), (-0.0315, -0.1075)], 0.002, 3), 0.0262, mat=P, bevel=0.0012)
    group('body')
    return root

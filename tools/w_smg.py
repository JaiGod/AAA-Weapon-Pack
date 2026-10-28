
# VX-45 "Viper" .45 ACP suppressed submachine gun - Jaking Armory
from wlib import *

def build(M):
    root = begin_weapon("VX45_Viper")
    BZ = 0.030
    G = M['gunmetal']; ST = M['steel']; P = M['polymer']; R = M['rubber']
    sup_m = pbr('M_VX45_Suppressor', (0.07, 0.072, 0.075), 0.6, 0.55, wear=0.3, bare=(0.5, 0.5, 0.52), heat=('X', 0.39, 0.46), micro=0.4, seed=51)
    WR = 0.034   # receiver width

    # ---------------- upper receiver
    up_cut = cutters("up_cut", [
        ('box', (0.046, 0.012, 0.017), (0.035, -WR / 2, 0.034), (0, 0, 0)),     # ejection port
        ('box', (0.130, 0.010, 0.0065), (0.060, WR / 2, 0.040), (0, 0, 0)),     # charging slot
        ('box', (0.090, 0.004, 0.005), (-0.052, -WR / 2, 0.022), (0, 0, 0)),    # side flute R
        ('box', (0.090, 0.004, 0.005), (-0.052, WR / 2, 0.022), (0, 0, 0)),     # side flute L
    ])
    prism("Upper_Receiver", fillet([(-0.105, 0.008, 0.002), (0.150, 0.008, 0.002), (0.150, 0.051, 0.003), (0.145, 0.056, 0.002),
                                    (-0.100, 0.056, 0.002), (-0.105, 0.051, 0.003)], 0.003, 3), WR, mat=G, bevel=0.0009, cut=up_cut)
    box("Bolt", (0.046, 0.004, 0.0145), (0.035, -0.0135, 0.034), mat=M['chrome'], bevel=0.0005)
    box("Extractor", (0.012, 0.0015, 0.004), (0.054, -0.0158, 0.038), mat=M['dark'], bevel=0.0003)
    lathe("Charging_Knob", [(0, 0.0001), (0, 0.0032), (0.013, 0.0032), (0.014, 0.0048), (0.022, 0.0048), (0.023, 0.0036), (0.023, 0.0001)],
          (0.118, WR / 2 - 0.004, 0.040), axis='Y', segs=20, mat=P, bevel=0.0003)
    box("End_Cap", (0.006, WR + 0.002, 0.046), (-0.106, 0, 0.031), mat=ST, bevel=0.0008)
    picatinny("Rail_Top", 0.338, (-0.098, 0, 0.056), G)
    text("Mark_Upper", "VX-45  VIPER", 0.0062, (-0.055, -WR / 2 - 0.0001, 0.0395), mat=M['engrave'])

    # ---------------- lower receiver + magwell
    lo_cut = cutters("lo_cut", [('box', (0.044, 0.026, 0.040), (0.065, 0, -0.050), (0, 0, 0))])
    lower = fillet([(-0.105, 0.0085, 0.002), (0.150, 0.0085, 0.002), (0.150, -0.004, 0.003), (0.096, -0.006, 0.004), (0.094, -0.052, 0.003),
                    (0.036, -0.052, 0.003), (0.034, -0.016, 0.003), (-0.030, -0.016, 0.004), (-0.105, -0.010, 0.004)], 0.003, 3)
    prism("Lower_Receiver", lower, 0.036, mat=P, bevel=0.0012, segs=3, cut=lo_cut)
    pipe("Trigger_Guard", [(0.034, 0, -0.018), (0.032, 0, -0.040), (0.020, 0, -0.047), (-0.008, 0, -0.047), (-0.018, 0, -0.041), (-0.022, 0, -0.022)],
         0.0032, mat=P, bres=2)
    prism("Trigger", fillet([(0.006, -0.012), (0.012, -0.012), (0.011, -0.020), (0.008, -0.028), (0.002, -0.034), (0.0, -0.032), (0.004, -0.026), (0.005, -0.020)], 0.001, 2),
          0.0055, mat=M['brushed'], bevel=0.0004)
    gp = fillet([(0.012, 0.004, 0.002), (0.015, -0.015, 0.006), (0.0105, -0.030, 0.005), (0.0145, -0.045, 0.006), (0.0105, -0.060, 0.005), (0.0145, -0.075, 0.006),
                 (0.012, -0.095, 0.006), (0.008, -0.103, 0.004), (-0.024, -0.103, 0.004), (-0.028, -0.095, 0.006), (-0.026, -0.040, 0.01), (-0.030, -0.012, 0.006),
                 (-0.037, 0.000, 0.003), (-0.034, 0.004, 0.002)], 0.004, 4)
    prism("Pistol_Grip", gp, 0.031, loc=(-0.045, 0, -0.012), rot=(0, 16, 0), mat=R, bevel=0.0055, segs=4, angle=30)
    cyl("Selector_Hub", 0.0052, 0.0016, (-0.028, 0.0180, -0.004), axis='Y', segs=20, mat=G, bevel=0.0003)
    prism("Selector_Lever", fillet([(0.0, 0.0022), (0.0, -0.0022), (-0.016, -0.0026), (-0.0195, 0.0), (-0.016, 0.0026)], 0.0008, 2), 0.0022,
          loc=(-0.028, 0.0205, -0.004), rot=(0, -25, 0), mat=G, bevel=0.0003)
    lathe("Mag_Release", [(0, 0.0045), (-0.0024, 0.0045), (-0.0028, 0.0038), (-0.0028, 0.0001)], (0.033, -0.0180, -0.022), axis='Y', segs=20, mat=ST, bevel=0.0002)
    for x in (-0.085, 0.125):
        cyl("Pin_%d" % int((x + 1) * 1000), 0.0032, 0.0376, (x, -0.0188, 0.002), axis='Y', segs=18, mat=ST, bevel=0.0003)
    text("Mark_Lower", "JAKING ARMORY\nCAL .45 ACP\nSN VX45-26104", 0.0034, (-0.075, -0.0181, -0.004), align='LEFT', mat=M['engrave'])
    for i, s in enumerate(("S", "1", "F")):
        ang = radians(150 - i * 60)
        text("Mark_Sel_" + s, s, 0.0028, (-0.028 + 0.0105 * cos(ang), 0.0181, -0.004 + 0.0105 * sin(ang)), rot=(90, 0, 180), mat=M['engrave'])

    # ---------------- magazine (25 rd .45, straight double stack)
    group('mag')
    prism("Magazine_Body", fillet([(0.0435, -0.006), (0.0865, -0.006), (0.0885, -0.212), (0.0415, -0.212)], 0.003, 3), 0.0245, mat=P, bevel=0.0012,
          cut=cutters("mag_cut", [('cyl', 0.0022, 0.006, (0.051, -0.0122, -0.075 - i * 0.026), 'Y', 14) for i in range(5)]))
    prism("Magazine_Baseplate", fillet([(0.037, -0.2105), (0.093, -0.2105), (0.095, -0.222), (0.035, -0.222)], 0.002, 3), 0.029, mat=P, bevel=0.0012)
    for i in range(3):
        box("Mag_Rib_%d" % i, (0.050, 0.0262, 0.003), (0.065, 0, -0.180 - i * 0.008), mat=P, bevel=0.0006)
    text("Mark_Mag", "25 RD", 0.0042, (0.072, -0.01235, -0.150), mat=M['engrave'])
    group('body')

    # ---------------- handguard + barrel + suppressor
    Ro = 0.0232 / cos(radians(22.5)); Ri = 0.0205 / cos(radians(22.5)); a = 0.0232
    items = []
    for x in (0.172, 0.212):
        items.append(('box', (0.026, 0.006, 0.0072), (x, a, BZ), (0, 0, 0)))
        items.append(('box', (0.026, 0.006, 0.0072), (x, -a, BZ), (0, 0, 0)))
        items.append(('box', (0.026, 0.0072, 0.006), (x, 0, BZ - a), (0, 0, 0)))
    lathe("Handguard", [(0.150, Ri), (0.150, Ro), (0.238, Ro), (0.240, Ro - 0.0015), (0.240, Ri)], (0, 0, BZ), segs=8, phase=22.5, closed=True,
          mat=G, bevel=0.0009, cut=cutters("hg_cut", items), sharp=30)
    lathe("Barrel", [(0.150, 0.0036), (0.150, 0.0080), (0.250, 0.0080), (0.252, 0.0064), (0.268, 0.0064), (0.268, 0.0036)], (0, 0, BZ), segs=28, closed=True, mat=ST, bevel=0.0003)
    grooves = []
    for x in (0.280, 0.288, 0.296, 0.384, 0.392, 0.400):
        grooves.append(lathe("sup_groove_%d" % int(x * 1000), [(x, 0.0172), (x, 0.025), (x + 0.0024, 0.025), (x + 0.0024, 0.0172)], (0, 0, BZ), segs=40, closed=True, cutter=True))
    grooves.append(cutters("sup_flats", [('box', (0.010, 0.006, 0.06), (0.263, s * 0.0192, BZ), (0, 0, 0)) for s in (1, -1)]))
    lathe("Suppressor", [(0.256, 0.0066), (0.256, 0.0150), (0.260, 0.0178), (0.266, 0.0190), (0.412, 0.0190), (0.417, 0.0176), (0.421, 0.0130),
                         (0.421, 0.0060), (0.4185, 0.0060)], (0, 0, BZ), segs=40, closed=True, mat=sup_m, bevel=0.0006, cut=grooves)
    text("Mark_Suppressor", "JK-ARMS  VX-SUP  .45", 0.0040, (0.340, -0.0191, BZ), mat=M['engrave'])

    # ---------------- sights + mini reflex optic
    rail_top = 0.0655
    box("RearSight_Base", (0.024, 0.0245, 0.005), (-0.080, 0, rail_top + 0.0025), mat=G, bevel=0.0006)
    prism("RearSight_Tower", fillet([(-0.010, 0), (0.010, 0), (0.010, 0.012), (0.006, 0.016), (-0.006, 0.016), (-0.010, 0.012)], 0.0012, 2), 0.006,
          loc=(-0.080, 0, rail_top + 0.005), plane='YZ', mat=G, bevel=0.0005,
          cut=cutters("rs_cut", [('cyl', 0.0016, 0.02, (-0.080, 0, rail_top + 0.0155), 'X', 16)]))
    box("FrontSight_Base", (0.020, 0.0245, 0.005), (0.226, 0, rail_top + 0.0025), mat=G, bevel=0.0006)
    prism("FrontSight_Tower", fillet([(-0.010, 0), (0.010, 0), (0.010, 0.014), (0.006, 0.018), (-0.006, 0.018), (-0.010, 0.014)], 0.0012, 2), 0.007,
          loc=(0.226, 0, rail_top + 0.005), plane='YZ', mat=G, bevel=0.0005,
          cut=cutters("fs_cut", [('box', (0.02, 0.012, 0.010), (0.226, 0, rail_top + 0.014), (0, 0, 0))]))
    box("FrontSight_Post", (0.002, 0.0016, 0.010), (0.226, 0, rail_top + 0.010), mat=M['dark'], bevel=0.0002)
    # reflex sight
    box("Optic_Mount", (0.044, 0.024, 0.008), (0.018, 0, rail_top + 0.004), mat=G, bevel=0.0008)
    oz = rail_top + 0.008
    win = cutters("optic_win", [('box', (0.030, 0.0185, 0.0150), (0.034, 0, oz + 0.0125), (0, 0, 0))])
    prism("Optic_Hood", fillet([(-0.0135, 0), (0.0135, 0), (0.0135, 0.019), (0.0095, 0.025), (-0.0095, 0.025), (-0.0135, 0.019)], 0.003, 3), 0.012,
          loc=(0.034, 0, oz), plane='YZ', mat=G, bevel=0.0008, cut=win)
    box("Optic_Body", (0.024, 0.027, 0.014), (0.012, 0, oz + 0.007), mat=G, bevel=0.0015, segs=3)
    box("Optic_Lens", (0.0012, 0.0185, 0.0150), (0.036, 0, oz + 0.0125), mat=glass_mat('M_Reflex_Glass', (1.0, 0.85, 0.55)), bevel=0, wn=False)
    cyl("Optic_Dot", 0.0006, 0.0004, (0.0352, 0, oz + 0.0128), segs=10, mat=emit_mat('M_Reticle_Red', (1.0, 0.05, 0.03), 40.0), bevel=0, wn=False)
    for s in (1, -1):
        cyl("Optic_Button_%d" % (s + 1), 0.0026, 0.0014, (0.010, s * 0.0135, oz + 0.008), axis='Y', segs=16, mat=R, rot=(0, 0, 0 if s > 0 else 180), bevel=0.0003)
    text("Mark_Optic", "JK-RDS", 0.0030, (0.012, -0.0137, oz + 0.0085), mat=M['engrave'])

    # ---------------- collapsing rod stock
    for y in (0.0105, -0.0105):
        cyl("Stock_Rod_%s" % ("L" if y > 0 else "R"), 0.0045, 0.240, (-0.345, y, 0.020), segs=20, mat=M['chrome'], bevel=0.0004)
    box("Stock_Block", (0.028, 0.036, 0.024), (-0.120, 0, 0.020), mat=P, bevel=0.002, segs=3)
    lathe("Stock_Release", [(0, 0.0001), (0, 0.004), (-0.004, 0.004), (-0.0045, 0.0032), (-0.0045, 0.0001)], (-0.120, -0.018, 0.020), axis='Y', segs=16, mat=ST, bevel=0.0002)
    prism("Stock_Cheek", fillet([(-0.310, 0.012), (-0.235, 0.012), (-0.225, 0.020), (-0.235, 0.040), (-0.310, 0.044)], 0.004, 3), 0.034, mat=P, bevel=0.003, segs=3)
    prism("Butt_Plate", fillet([(-0.345, 0.050), (-0.330, 0.050), (-0.326, 0.010), (-0.330, -0.040), (-0.345, -0.046)], 0.006, 3), 0.044, mat=P, bevel=0.003, segs=3)
    prism("Butt_Pad", fillet([(-0.357, 0.052), (-0.344, 0.052), (-0.344, -0.047), (-0.357, -0.049)], 0.005, 3), 0.046, mat=R, bevel=0.004, segs=4)
    tube("Sling_QD", 0.0068, 0.0036, 0.0032, (-0.116, -0.018, 0.006), axis='Y', segs=24, rot=(0, 0, 180), mat=ST, bevel=0.0003)
    return root

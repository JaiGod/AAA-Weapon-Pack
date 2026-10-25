
# SG-12 "Breacher" pump-action combat shotgun - Jaking Armory
from wlib import *

def shell12(name, loc, axis='Z', hull=None, brass=None, flip=False, rot=(0, 0, 0)):
    s = -1 if flip else 1
    head = [(0, 0.0001), (0, 0.0113), (s * 0.0012, 0.0113), (s * 0.0014, 0.0106), (s * 0.012, 0.0106), (s * 0.012, 0.0001)]
    a = lathe(name + "_head", head, loc, axis, 20, mat=brass, bevel=0, wn=False, rot=rot)
    h = lathe(name + "_hull", [(s * 0.0115, 0.0001), (s * 0.0115, 0.0103), (s * 0.067, 0.0103), (s * 0.0695, 0.0085), (s * 0.0702, 0.004), (s * 0.070, 0.0001)], loc, axis, 20, mat=hull, bevel=0, wn=False, rot=rot)
    return a, h

def build(M):
    root = begin_weapon("SG12_Breacher")
    BZ = 0.033; TZ = 0.0065
    G = M['gunmetal']; P = M['polymer']; R = M['rubber']
    rec_m = pbr('M_SG12_Cerakote', (0.075, 0.078, 0.082), 0.25, 0.5, wear=0.55, bare=(0.58, 0.58, 0.6), bare_metal=1.0, scratch=0.4, seed=31)
    barrel_m = pbr('M_SG12_Barrel', (0.03, 0.032, 0.036), 0.95, 0.32, wear=0.3, heat=('X', 0.45, 0.67), brushed=0.05, aniso=0.4, seed=32)
    hull_m = pbr('M_Shell_Hull_Red', (0.33, 0.018, 0.014), 0.0, 0.42, wear=0.15, bare=(0.45, 0.08, 0.06), bare_metal=0.0, bare_rough=0.35, scratch=0.1, seed=33)
    brass = M['brass']
    fiber = emit_mat('M_FiberOptic_Green', (0.15, 1.0, 0.25), 18.0)

    # ---------------- receiver
    rc = cutters("rec_cut", [('box', (0.066, 0.012, 0.022), (0.064, -0.0155, 0.035), (0, 0, 0)),
                             ('box', (0.078, 0.022, 0.014), (0.072, 0, -0.012), (0, 0, 0)),
                             ('box', (0.090, 0.003, 0.016), (0.040, -0.0165, 0.006), (0, 0, 0))])
    prism("Receiver", fillet([(-0.075, -0.012, 0.002), (0.150, -0.012, 0.002), (0.150, 0.044, 0.003), (0.144, 0.0505, 0.003), (-0.058, 0.0505, 0.004), (-0.075, 0.040, 0.004)], 0.003, 3),
          0.031, mat=rec_m, bevel=0.0012, cut=rc)
    box("Bolt_Face", (0.03, 0.006, 0.019), (0.045, -0.0098, 0.035), mat=M['chrome'], bevel=0.0006)
    box("Extractor", (0.010, 0.0015, 0.005), (0.058, -0.0128, 0.040), mat=M['dark'], bevel=0.0003)
    shell12("Port_Shell", (0.034, 0, -0.004), axis='X', hull=hull_m, brass=brass)
    picatinny("Rail_Receiver", 0.175, (-0.048, 0, 0.0505), G)
    text("Mark_Rec_R", "JAKING ARMORY   SG-12 BREACHER\n12 GA  3\" CHAMBER   SN JK12-04571", 0.0038, (0.040, -0.0151, 0.0065), mat=M['engrave'])
    text("Mark_Rec_L", "JAKING CO. ARMORY DIVISION - NJ USA", 0.0032, (0.050, 0.0157, 0.004), rot=(90, 0, 180), mat=M['engrave'])
    for x in (-0.062, 0.135):
        cyl("Rec_Pin_%d" % int(abs(x) * 1000), 0.0032, 0.0322, (x, -0.0161, 0.000), axis='Y', segs=18, mat=M['steel'], bevel=0.0003)

    # ---------------- trigger group
    prism("Trigger_Plate", fillet([(-0.078, -0.010), (0.010, -0.010), (0.010, -0.018), (-0.078, -0.018)], 0.002, 2), 0.026, mat=P, bevel=0.0008)
    pipe("Trigger_Guard", [(0.008, 0, -0.016), (0.006, 0, -0.030), (-0.006, 0, -0.040), (-0.050, 0, -0.040), (-0.066, 0, -0.030), (-0.072, 0, -0.018)], 0.0032, mat=P, bres=2)
    prism("Trigger", fillet([(-0.040, -0.016), (-0.033, -0.016), (-0.034, -0.023), (-0.037, -0.030), (-0.044, -0.035), (-0.046, -0.0335), (-0.0405, -0.027), (-0.039, -0.021)], 0.001, 2),
          0.0055, mat=M['brushed'], bevel=0.0004)
    lathe("Safety_Crossbolt", [(-0.0165, 0.0001), (-0.0165, 0.0035), (0.0165, 0.0035), (0.0165, 0.0001)], (-0.058, 0, -0.024), axis='Y', segs=18, mat=M['steel'], bevel=0.0003)
    cyl("Safety_Red_Ring", 0.0036, 0.0015, (-0.058, 0.0150, -0.024), axis='Y', segs=18, mat=emit_mat('M_Safety_Red', (1.0, 0.05, 0.02), 1.5), bevel=0, wn=False)
    prism("Action_Release", fillet([(-0.003, 0.0), (0.012, 0.0), (0.014, -0.004), (-0.002, -0.004)], 0.0008, 2), 0.004, loc=(-0.076, 0.0115, -0.018), rot=(0, -20, 0), mat=M['steel'], bevel=0.0003)

    # ---------------- stock with integrated pistol grip
    sk = fillet([(-0.075, 0.046, 0.003), (-0.15, 0.043, 0.02), (-0.38, 0.036, 0.02), (-0.405, 0.040, 0.006), (-0.408, -0.082, 0.006), (-0.375, -0.080, 0.01),
                 (-0.21, -0.040, 0.03), (-0.150, -0.030, 0.008), (-0.172, -0.112, 0.008), (-0.138, -0.118, 0.008), (-0.130, -0.092, 0.006), (-0.124, -0.077, 0.006),
                 (-0.121, -0.060, 0.006), (-0.112, -0.040, 0.006), (-0.098, -0.018, 0.006), (-0.075, -0.012, 0.003)], 0.006, 4)
    skc = cutters("stock_cut", [('box', (0.028, 0.08, 0.008), (-0.385, 0, -0.060), (0, 10, 0))])
    prism("Stock", sk, 0.036, mat=P, bevel=0.008, segs=5, angle=28, cut=skc)
    prism("Stock_Grip_Panel", fillet([(-0.152, -0.036), (-0.168, -0.104), (-0.142, -0.108), (-0.131, -0.088), (-0.124, -0.066), (-0.118, -0.046)], 0.005, 3), 0.0372, mat=R, bevel=0.002, segs=3)
    prism("Recoil_Pad", fillet([(-0.432, 0.042), (-0.407, 0.042), (-0.410, -0.084), (-0.432, -0.086)], 0.006, 3), 0.040, mat=R, bevel=0.005, segs=4)
    pc = cutters("pad_cut", [('box', (0.006, 0.05, 0.0035), (-0.428, 0, z), (0, 0, 0)) for z in (-0.06, -0.045, -0.03, -0.015, 0.0, 0.015, 0.03)])
    prism("Recoil_Pad_Grooves", fillet([(-0.436, 0.040), (-0.430, 0.040), (-0.432, -0.082), (-0.436, -0.083)], 0.003, 2), 0.036, mat=R, bevel=0.0015, cut=pc)
    tube("Stock_QD", 0.0068, 0.0036, 0.0032, (-0.39, -0.018, -0.068), axis='Y', segs=24, rot=(0, 0, 180), mat=M['steel'], bevel=0.0003)
    # buttstock shell carrier (right side)
    box("Stock_Carrier", (0.095, 0.005, 0.040), (-0.300, -0.0205, 0.006), mat=pbr('M_Nylon_Webbing', (0.03, 0.032, 0.03), 0.0, 0.8, wear=0.1, bare_metal=0.0, stipple=0.4, seed=34), bevel=0.0012)
    for i in range(5):
        x = -0.340 + i * 0.0195
        shell12("StockShell_%d" % i, (x, -0.0335, -0.032), axis='Z', hull=hull_m, brass=brass)
    # ---------------- side saddle (left side)
    ssc = cutters("ss_cut", [('cyl', 0.0108, 0.08, (0.000 + i * 0.0235, 0.0335, 0.01), 'Z', 20) for i in range(6)])
    box("SideSaddle_Plate", (0.150, 0.004, 0.044), (0.059, 0.0175, 0.018), mat=G, bevel=0.0008)
    box("SideSaddle_Holder", (0.150, 0.011, 0.030), (0.059, 0.0245, 0.022), mat=P, bevel=0.0015, cut=ssc)
    for x in (-0.008, 0.126):
        screw("SS_Screw_%d" % int(abs(x) * 1000), (x, 0.0196, 0.032), axis='Y', r=0.002, mat=M['dark'])
    for i in range(6):
        shell12("SaddleShell_%d" % i, (0.000 + i * 0.0235, 0.0335, 0.050), axis='Z', hull=hull_m, brass=brass, flip=True)

    # ---------------- barrel, magazine tube, clamp
    lathe("Barrel", [(0.148, 0.0093), (0.148, 0.0150), (0.165, 0.0150), (0.170, 0.0125), (0.620, 0.0125), (0.620, 0.0093)], (0, 0, BZ), segs=36, closed=True, mat=barrel_m, bevel=0.0005)
    lathe("Mag_Tube", [(0.148, 0.0001), (0.148, 0.0115), (0.560, 0.0115), (0.560, 0.0001)], (0, 0, TZ), segs=32, mat=M['steel'], bevel=0.0004)
    lathe("Mag_Cap", [(0.558, 0.0001), (0.558, 0.0122), (0.561, 0.0128), (0.585, 0.0128), (0.590, 0.0112), (0.592, 0.006), (0.592, 0.0001)], (0, 0, TZ), segs=24, mat=G, bevel=0.0005)
    for i in range(12):
        a = 360 * i / 12
        box("Cap_Rib_%d" % i, (0.020, 0.0022, 0.0016), (0.5735, 0.0130 * cos(radians(a)), TZ + 0.0130 * sin(radians(a))), rot=(a - 90, 0, 0), mat=G, bevel=0.0003)
    tube("Cap_Sling_Loop", 0.0065, 0.0042, 0.003, (0.578, 0.0, TZ - 0.0175), axis='Y', segs=20, mat=M['steel'], bevel=0.0003)
    clamp = arc_pts(0, BZ, 0.0162, -25, 205, 16) + arc_pts(0, TZ, 0.0148, 205, 335, 12)
    prism("Barrel_Clamp", clamp, 0.014, loc=(0.535, 0, 0), plane='YZ', mat=G, bevel=0.0008)
    screw("Clamp_Screw", (0.535, -0.0158, (BZ + TZ) / 2), axis='-Y', r=0.0024, mat=M['dark'])

    # ---------------- heat shield (perforated)
    items = []
    for i in range(10):
        x = 0.218 + i * 0.03
        for th in (25, 90, 155):
            items.append(('box', (0.018, 0.0062, 0.02), (x, 0.0172 * cos(radians(th)), BZ + 0.0172 * sin(radians(th))), (th - 90, 0, 0)))
    hs = cutters("hs_cut", items)
    lathe("Heat_Shield", [(0.200, 0.0160), (0.200, 0.0172), (0.515, 0.0172), (0.515, 0.0160)], (0, 0, BZ), segs=40, arc=(-35, 215), closed=True, mat=G, bevel=0.0004, cut=hs)
    for x in (0.196, 0.511):
        lathe("HS_Band_%d" % int(x * 1000), [(0, 0.0174), (0, 0.0186), (0.008, 0.0186), (0.008, 0.0174)], (x, 0, BZ), segs=40, arc=(-40, 220), closed=True, mat=G, bevel=0.0003)
        screw("HS_Screw_%d" % int(x * 1000), (x + 0.004, -0.0187 * cos(radians(30)), BZ - 0.0187 * sin(radians(30)) + 0.004), axis='-Y', r=0.0018, mat=M['dark'])

    # ---------------- pump forend + action bars
    group('pump')
    prof = [(0.262, 0.0118), (0.262, 0.0150), (0.270, 0.0178)]
    x = 0.272
    while x < 0.425:
        prof += [(x, 0.0185), (x + 0.006, 0.0185), (x + 0.0075, 0.0176), (x + 0.0095, 0.0176)]
        x += 0.011
    prof += [(0.430, 0.0180), (0.438, 0.0150), (0.438, 0.0118)]
    lathe("Pump_Forend", prof, (0, 0, TZ), segs=28, closed=True, mat=P, bevel=0.0004)
    for sy in (-1, 1):
        box("Action_Bar_%s" % ("R" if sy < 0 else "L"), (0.130, 0.0018, 0.0055), (0.205, sy * 0.0128, TZ + 0.006), mat=M['steel'], bevel=0.0003)
    group('body')

    # ---------------- muzzle breacher
    teeth = []
    for k in range(6):
        th = 360 * k / 6 + 30
        teeth.append(('box', (0.012, 0.0085, 0.02), (0.6685, 0.0165 * cos(radians(th)), BZ + 0.0165 * sin(radians(th))), (th - 90, 0, 0)))
    teeth += [('box', (0.0065, 0.05, 0.0075), (x, 0, BZ), (0, 0, 0)) for x in (0.636, 0.649)]
    teeth += [('box', (0.0065, 0.0075, 0.05), (x, 0, BZ), (0, 0, 0)) for x in (0.6425,)]
    lathe("Breacher", [(0.616, 0.0095), (0.616, 0.0150), (0.620, 0.0168), (0.668, 0.0168), (0.672, 0.0152), (0.672, 0.0104)], (0, 0, BZ), segs=36, closed=True, mat=barrel_m, bevel=0.0005, cut=cutters("br_cut", teeth))

    # ---------------- sights
    rt = 0.0505 + 0.0095
    box("GhostRing_Base", (0.026, 0.024, 0.006), (-0.030, 0, rt + 0.003), mat=G, bevel=0.0007)
    prism("GhostRing_Ears", fillet([(-0.012, 0), (0.012, 0), (0.012, 0.024), (0.009, 0.026), (0.0075, 0.012), (-0.0075, 0.012), (-0.009, 0.026), (-0.012, 0.024)], 0.0012, 2),
          0.007, loc=(-0.030, 0, rt + 0.006), plane='YZ', mat=G, bevel=0.0005)
    tube("GhostRing", 0.0068, 0.0036, 0.004, (-0.032, 0, rt + 0.018), segs=28, mat=G, bevel=0.0004)
    box("GhostRing_Stem", (0.004, 0.003, 0.008), (-0.030, 0, rt + 0.0105), mat=G, bevel=0.0003)
    lathe("FrontSight_Band", [(0, 0.0125), (0, 0.0142), (0.016, 0.0142), (0.016, 0.0125)], (0.585, 0, BZ), segs=32, closed=True, mat=G, bevel=0.0004)
    prism("FrontSight_Blade", fillet([(0.584, BZ + 0.012), (0.603, BZ + 0.012), (0.601, BZ + 0.026), (0.594, BZ + 0.0285), (0.588, BZ + 0.0285)], 0.0015, 2), 0.004, mat=G, bevel=0.0004)
    cyl("Fiber_Optic", 0.0011, 0.012, (0.589, 0, BZ + 0.0268), segs=12, mat=fiber, bevel=0, wn=False)
    return root

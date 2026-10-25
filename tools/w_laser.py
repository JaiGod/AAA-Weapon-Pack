
# LR-9 "Helios" directed-energy laser rifle - Jaking Armory
from wlib import *

def build(M):
    root = begin_weapon("LR9_Helios")
    BZ = 0.045
    G = M['gunmetal']; D = M['dark']; R = M['rubber']; C = M['carbon']; CU = M['copper']; P = M['polymer']
    W = pbr('M_LR9_WhitePaint', (0.60, 0.61, 0.62), 0.0, 0.36, wear=0.45, bare=(0.55, 0.56, 0.58), bare_metal=1.0, bare_rough=0.3, scratch=0.3, dirt=0.55, seed=51)
    cyan = emit_mat('M_Energy_Cyan', (0.05, 0.72, 1.0), 22.0)
    cyan_core = emit_mat('M_Energy_Core', (0.35, 0.9, 1.0), 45.0, pulse=0.35)
    heat = emit_mat('M_Heat_Glow', (1.0, 0.32, 0.04), 9.0, pulse=0.4)
    glass = glass_mat('M_Chamber_Glass', (0.85, 0.95, 1.0), 0.03)
    warn = pbr('M_Warning_Yellow', (0.75, 0.55, 0.02), 0.0, 0.5, wear=0.3, bare_metal=0.0, bare=(0.6, 0.6, 0.6), seed=52)

    # ---------------- spine + side shells
    prism("Spine_Frame", fillet([(-0.30, 0.010), (0.255, 0.010), (0.255, 0.066), (-0.30, 0.066)], 0.003, 2), 0.030, mat=G, bevel=0.0012)
    shell = fillet([(-0.27, 0.004, 0.004), (0.10, 0.004, 0.01), (0.13, -0.006, 0.006), (0.235, -0.006, 0.006), (0.256, 0.012, 0.006), (0.256, 0.070, 0.006),
                    (0.226, 0.082, 0.008), (0.020, 0.082, 0.01), (-0.040, 0.0735, 0.01), (-0.27, 0.0705, 0.006)], 0.004, 3)
    for sy, side in ((-1, "R"), (1, "L")):
        items = [('box', (0.30, 0.004, 0.0062), (-0.04, sy * 0.021, 0.034), (0, 0, 0))]
        items += [('box', (0.0009, 0.0016, 0.09), (x, sy * 0.021, 0.04), (0, 0, 0)) for x in (-0.16, 0.035, 0.115)]
        items += [('box', (0.072, 0.012, 0.024), (0.165, sy * 0.020, 0.054), (0, 0, 0))]
        prism("Shell_" + side, shell, 0.0062, loc=(0, sy * 0.0179, 0), mat=W, bevel=0.0012, cut=cutters("shell_cut_" + side, items))
        box("Conduit_Strip_" + side, (0.296, 0.0015, 0.0038), (-0.04, sy * 0.0196, 0.034), mat=cyan, bevel=0, wn=False)
        box("Vent_Glow_" + side, (0.07, 0.001, 0.022), (0.165, sy * 0.0152, 0.054), mat=heat, bevel=0, wn=False)
        for i in range(9):
            box("Vent_Fin_%s_%d" % (side, i), (0.0022, 0.006, 0.026), (0.133 + i * 0.0078, sy * 0.0182, 0.054), rot=(0, 28, 0), mat=D, bevel=0.0003)
    box("Top_Cover_F", (0.226, 0.040, 0.004), (0.114, 0, 0.0800), mat=W, bevel=0.001)
    box("Top_Cover_R", (0.23, 0.040, 0.004), (-0.155, 0, 0.0685), mat=W, bevel=0.001)
    picatinny("Rail_Top", 0.200, (0.008, 0, 0.082), G)
    for i in range(5):
        box("Charge_Seg_%d" % i, (0.008, 0.012, 0.0012), (-0.20 + i * 0.011, 0, 0.0708), mat=cyan if i < 4 else D, bevel=0, wn=False)
    text("Mark_Name_R", "LR-9 HELIOS", 0.0105, (-0.12, -0.0211, 0.055), mat=M['engrave'])
    text("Mark_Div_R", "JAKING ARMORY // DIRECTED ENERGY DIV.   SN LR9-000117", 0.0034, (-0.12, -0.0211, 0.0175), mat=M['engrave'])
    text("Mark_Name_L", "LR-9 HELIOS", 0.0105, (-0.12, 0.0211, 0.055), rot=(90, 0, 180), mat=M['engrave'])
    text("Warn_Label", "CLASS IV LASER - AVOID EYE EXPOSURE", 0.0032, (0.183, -0.0211, 0.004), mat=warn)

    # ---------------- containment chamber
    lathe("Chamber_EndCap_R", [(0.254, 0.0001), (0.254, 0.026), (0.258, 0.028), (0.268, 0.028), (0.270, 0.024), (0.270, 0.0001)], (0, 0, BZ), segs=40, mat=G, bevel=0.0006)
    lathe("Chamber_EndCap_F", [(0.330, 0.0001), (0.330, 0.024), (0.332, 0.028), (0.342, 0.028), (0.346, 0.026), (0.346, 0.0001)], (0, 0, BZ), segs=40, mat=G, bevel=0.0006)
    tube("Chamber_Glass", 0.0205, 0.0190, 0.060, (0.270, 0, BZ), segs=40, mat=glass, bevel=0, wn=False)
    cyl("Chamber_Core", 0.0065, 0.060, (0.270, 0, BZ), segs=24, mat=cyan_core, bevel=0, wn=False)
    pipe("Chamber_Coil", [(x, y, z + BZ) for (x, y, z) in helix(0.0115, 0.0055, 0.056, 20, 0.272)], 0.0011, mat=CU, smooth=False, bres=1)
    for k in range(4):
        a = radians(45 + 90 * k)
        cyl("Tie_Rod_%d" % k, 0.0024, 0.076, (0.262, 0.0245 * cos(a), BZ + 0.0245 * sin(a)), segs=12, mat=M['chrome'], bevel=0.0002)
    for sy in (-1, 1):
        pipe("Conduit_%d" % sy, [(-0.058, sy * 0.0235, -0.012), (-0.03, sy * 0.0245, 0.000), (0.10, sy * 0.0245, 0.000), (0.20, sy * 0.0245, 0.000), (0.25, sy * 0.022, 0.016), (0.262, sy * 0.016, 0.026)],
             0.0022, mat=cyan, bres=2)
        for x in (0.0, 0.08, 0.16):
            box("Conduit_Clamp_%d_%d" % (sy, int(x * 1000)), (0.006, 0.006, 0.007), (x, sy * 0.0245, 0.0), mat=G, bevel=0.0006)

    # ---------------- barrel assembly
    lathe("Inner_Barrel", [(0.344, 0.0001), (0.344, 0.0105), (0.470, 0.0105), (0.470, 0.0001)], (0, 0, BZ), segs=32, mat=M['steel'], bevel=0.0004)
    for i in range(6):
        x = 0.350 + i * 0.0058
        lathe("HeatSink_Fin_%d" % i, [(x, 0.010), (x, 0.0215), (x + 0.0019, 0.0215), (x + 0.0019, 0.010)], (0, 0, BZ), segs=40, closed=True, mat=G, bevel=0.0003)
    for x in (0.3855, 0.4545):
        lathe("Coil_Collar_%d" % int(x * 1000), [(0, 0.0102), (0, 0.0165), (0.0045, 0.0165), (0.0045, 0.0102)], (x - 0.00225, 0, BZ), segs=36, closed=True, mat=G, bevel=0.0004)
    pipe("Induction_Coil", [(x, y, z + BZ) for (x, y, z) in helix(0.0128, 0.0058, 0.064, 22, 0.3885)], 0.0019, mat=CU, smooth=False, bres=2)
    sl = cutters("emit_cut", [('box', (0.016, 0.004, 0.05), (0.474, 0, BZ), (a, 0, 0)) for a in (0, 45, 90, 135)])
    lathe("Emitter_Head", [(0.457, 0.0001), (0.457, 0.0168), (0.461, 0.0192), (0.490, 0.0192), (0.499, 0.0168), (0.505, 0.0168), (0.505, 0.0125), (0.4975, 0.0108), (0.4975, 0.0001)],
          (0, 0, BZ), segs=40, mat=G, bevel=0.0006, cut=sl)
    cyl("Emitter_Inner", 0.0175, 0.028, (0.462, 0, BZ), segs=32, mat=heat, bevel=0, wn=False)
    cyl("Emitter_Lens", 0.0106, 0.0015, (0.4968, 0, BZ), segs=32, mat=glass, bevel=0, wn=False)
    tube("Emitter_Ring_Glow", 0.0124, 0.0110, 0.0012, (0.5032, 0, BZ), segs=32, mat=cyan, bevel=0, wn=False)
    # cage
    for z in (BZ + 0.0275, BZ - 0.0275):
        box("Cage_Bar_%s" % ("T" if z > BZ else "B"), (0.196, 0.012, 0.006), (0.400, 0, z), mat=W, bevel=0.001)
    for x in (0.378, 0.427, 0.462):
        tube("Cage_Ring_%d" % int(x * 1000), 0.0305, 0.0262, 0.005, (x - 0.0025, 0, BZ), segs=40, mat=W, bevel=0.0006)

    # ---------------- foregrip
    box("Foregrip_Mount", (0.030, 0.014, 0.008), (0.405, 0, BZ - 0.0345), mat=G, bevel=0.0008)
    lathe("Foregrip", [(0, 0.0001), (0, 0.011), (-0.004, 0.0125), (-0.060, 0.0135), (-0.066, 0.011), (-0.068, 0.0001)], (0.405, 0, BZ - 0.0385), axis='Z', segs=24, mat=R, bevel=0.0008)
    for z in (-0.015, -0.03, -0.045):
        lathe("FG_Ring_%d" % int(-z * 1000), [(0, 0.0134), (0, 0.0142), (0.003, 0.0142), (0.003, 0.0134)], (0.405, 0, BZ - 0.0385 + z), axis='Z', segs=24, closed=True, mat=G, bevel=0.0002)

    # ---------------- holographic optic
    OX, OZ = 0.115, 0.0915
    box("Optic_Base", (0.060, 0.030, 0.008), (OX, 0, OZ + 0.004), mat=G, bevel=0.0012)
    hood = fillet([(-0.019, 0), (0.019, 0), (0.019, 0.030), (0.014, 0.036), (-0.014, 0.036), (-0.019, 0.030)], 0.004, 3)
    prism("Optic_Hood", hood, 0.042, loc=(OX + 0.006, 0, OZ + 0.008), plane='YZ', mat=W, bevel=0.0012,
          cut=cutters("hood_cut", [('box', (0.06, 0.030, 0.0235), (OX + 0.006, 0, OZ + 0.0255), (0, 0, 0))]))
    box("Optic_Glass", (0.0015, 0.030, 0.024), (OX + 0.024, 0, OZ + 0.0255), mat=glass_mat('M_Optic_Glass', (0.75, 0.95, 0.9), 0.02), bevel=0, wn=False)
    tube("Optic_Reticle", 0.0032, 0.0026, 0.0004, (OX + 0.0228, 0, OZ + 0.0255), segs=24, mat=emit_mat('M_Reticle_Red', (1.0, 0.1, 0.05), 30), bevel=0, wn=False)
    cyl("Optic_Dot", 0.0006, 0.0004, (OX + 0.0228, 0, OZ + 0.0255), segs=8, mat=emit_mat('M_Reticle_Red', (1.0, 0.1, 0.05), 30), bevel=0, wn=False)
    box("Optic_Housing", (0.024, 0.032, 0.012), (OX - 0.020, 0, OZ + 0.014), mat=G, bevel=0.0015)
    cyl("Optic_Battery_Cap", 0.0055, 0.004, (OX - 0.020, -0.016, OZ + 0.014), axis='Y', segs=20, rot=(0, 0, 180), mat=G, bevel=0.0005)
    for i in range(2):
        box("Optic_Btn_%d" % i, (0.006, 0.006, 0.002), (OX - 0.026 + i * 0.012, 0, OZ + 0.0205), mat=R, bevel=0.0006)

    # ---------------- pistol grip + trigger
    gp = fillet([(0.012, 0.004, 0.002), (0.015, -0.020, 0.006), (0.011, -0.035, 0.005), (0.0145, -0.052, 0.006), (0.011, -0.068, 0.005), (0.014, -0.085, 0.006),
                 (0.010, -0.100, 0.004), (-0.024, -0.100, 0.004), (-0.028, -0.090, 0.006), (-0.026, -0.040, 0.01), (-0.031, -0.010, 0.006), (-0.036, 0.004, 0.003)], 0.004, 4)
    prism("Pistol_Grip", gp, 0.030, loc=(0.040, 0, 0.002), rot=(0, 14, 0), mat=P, bevel=0.005, segs=4, angle=30)
    prism("Grip_Panel", fillet([(0.008, -0.022), (0.011, -0.085), (-0.020, -0.090), (-0.022, -0.030)], 0.005, 3), 0.0312, loc=(0.040, 0, 0.002), rot=(0, 14, 0), mat=R, bevel=0.002, segs=3)
    pipe("Trigger_Guard", [(0.120, 0, -0.004), (0.115, 0, -0.024), (0.100, 0, -0.033), (0.068, 0, -0.033), (0.055, 0, -0.022), (0.052, 0, -0.005)], 0.0032, mat=W, bres=2)
    prism("Trigger", fillet([(0.077, 0.004), (0.084, 0.004), (0.083, -0.004), (0.080, -0.012), (0.073, -0.018), (0.071, -0.0165), (0.0765, -0.009), (0.078, -0.002)], 0.001, 2),
          0.0055, mat=M['brushed'], bevel=0.0004)
    lathe("Fire_Selector", [(0, 0.005), (0.0025, 0.005), (0.0028, 0.0042), (0.0028, 0.0001)], (0.035, -0.0211, 0.020), axis='Y', segs=20, rot=(0, 0, 180), mat=G, bevel=0.0002)

    # ---------------- power cell bay
    for sy in (-1, 1):
        prism("Bay_Plate_%d" % sy, fillet([(-0.205, 0.006), (-0.055, 0.006), (-0.055, -0.036), (-0.205, -0.036)], 0.004, 2), 0.003, loc=(0, sy * 0.0225, 0), mat=C, bevel=0.0006,
              cut=cutters("bay_cut_%d" % sy, [('box', (0.10, 0.01, 0.022), (-0.13, sy * 0.0225, -0.015), (0, 0, 0))]))
    group('cell')
    lathe("Power_Cell", [(-0.198, 0.0001), (-0.198, 0.0175), (-0.194, 0.0195), (-0.068, 0.0195), (-0.064, 0.0175), (-0.064, 0.0001)], (0, 0, -0.015), segs=6, phase=30, mat=D, bevel=0.0008,
          cut=cutters("cell_cut", [('box', (0.024, 0.006, 0.05), (-0.165 + i * 0.033, 0, -0.015), (0, 0, 0)) for i in range(4)]))
    cyl("Cell_Core", 0.0145, 0.128, (-0.195, 0, -0.015), segs=24, mat=cyan, bevel=0, wn=False)
    cyl("Cell_Contact", 0.008, 0.006, (-0.064, 0, -0.015), segs=16, mat=M['chrome'], bevel=0.0004)
    box("Cell_Pull_Tab", (0.010, 0.020, 0.006), (-0.203, 0, -0.015), mat=R, bevel=0.0015)
    text("Mark_Cell", "Li-X 9.6 MJ", 0.0034, (-0.102, -0.0170, -0.004), mat=M['engrave'])
    group('body')

    # ---------------- stock
    stc = cutters("stock_cut", [('box', (0.046, 0.06, 0.036), (-0.318, 0, 0.016), (0, 12, 0))])
    prism("Stock", fillet([(-0.27, 0.0705, 0.004), (-0.345, 0.066, 0.006), (-0.360, 0.058, 0.004), (-0.360, -0.050, 0.004), (-0.340, -0.056, 0.006), (-0.300, -0.036, 0.01), (-0.27, 0.004, 0.004)], 0.005, 3),
          0.036, mat=W, bevel=0.003, segs=3, cut=stc)
    prism("Stock_Cheek", fillet([(-0.345, 0.076), (-0.28, 0.078), (-0.275, 0.070), (-0.345, 0.066)], 0.003, 2), 0.026, mat=C, bevel=0.0015)
    prism("Butt_Pad", fillet([(-0.374, 0.060), (-0.359, 0.060), (-0.359, -0.052), (-0.374, -0.054)], 0.005, 3), 0.040, mat=R, bevel=0.004, segs=3)
    for sy in (-1, 1):
        box("Stock_Carbon_%d" % sy, (0.05, 0.002, 0.03), (-0.300, sy * 0.0185, 0.050), mat=C, bevel=0.0005)
        screw("Stock_Screw_%d" % sy, (-0.285, sy * 0.0182, 0.010), axis=('Y' if sy > 0 else '-Y'), r=0.0022, mat=M['dark'])
    return root

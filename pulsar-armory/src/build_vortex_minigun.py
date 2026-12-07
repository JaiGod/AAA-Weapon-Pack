"""VORTEX M-6 rotary plasma minigun - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="vortex-m6", name="Vortex_M6", file="VORTEX_M6_RotaryMinigun",
           title="VORTEX M-6", ammo="840", reserve="", sub="ROTARY PLASMA  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
ZA = 0.060; FY = 0.075 * cos(pi / 8); RC = (0.0, ZA)
# rotating barrel cluster (spins about the bore axis)
bc = cyl((0.380, 0, ZA), 0.010, 0.500, "X", 16)
gl = bmesh.new()
for k in range(6):
    a = 2 * pi * k / 6
    y, z = 0.030 * cos(a), ZA + 0.030 * sin(a)
    cyl((0.385, y, z), 0.0088, 0.510, "X", 16, bm=bc)
    ring((0.640, y, z), 0.0112, 0.0060, 0.012, "X", 16, bm=bc)
    cyl((0.6465, y, z), 0.0058, 0.002, "X", 12, bm=gl)
for xx in (0.200, 0.400, 0.600):
    cyl((xx, 0, ZA), 0.0460, 0.012, "X", 12, bm=bc)
b1 = mk("Barrel_Cluster", bc, "04", "graphite", bevel=0.0008, seg=1); recenter(b1, (0.380, 0, ZA)); b1["spin"] = 3.0; b1["spin_axis"] = 0
b2 = mk("Barrel_BoreGlow", gl, "05", "core", bevel=0); recenter(b2, (0.380, 0, ZA)); b2["spin"] = 3.0; b2["spin_axis"] = 0
mk("Barrel_MuzzleGlowRing", ring((0.6075, 0, ZA), 0.0500, 0.0465, 0.004, "X", 48), "05", "cyan", bevel=0)
mk("Barrel_BearingShroud", ring((0.130, 0, ZA), 0.062, 0.047, 0.060, "X", 8), "02", "ceramic", bevel=0.0022, seg=3)
# housing with reactor windows
mk("Housing_Drum", cyl((0.0, 0, ZA), 0.075, 0.200, "X", 8), "02", "ceramic", bevel=0.003, seg=3,
   cutters=[cyl((RC[0], 0, RC[1]), 0.0235, 0.2, "Y", 48)] + [box((0.0, 0, ZA + sz * FY), (0.090, 0.030, 0.012)) for sz in (1, -1)])
for i, xx in enumerate((-0.106, 0.106)):
    mk("Housing_Collar_%d" % i, cyl((xx, 0, ZA), 0.069, 0.014, "X", 8), "01", "graphite", bevel=0.002)
    mk("Housing_CollarGlow_%d" % i, ring((xx * 0.925, 0, ZA), 0.0765, 0.070, 0.004, "X", 8), "05", "cyan", bevel=0)
mk("Housing_Liner", ring((RC[0], 0, RC[1]), 0.0235, 0.0225, 0.136, "Y", 48), "05", "graphite", bevel=0)
reactor(RC, 0.0235, 0.058, FY)
strip("Housing_TopGlow", (0.0, 0, ZA + FY - 0.004), (0.084, 0.024, 0.002), bevel=0)
# motor + cooling
mk("Motor_Housing", cyl((-0.190, 0, ZA), 0.054, 0.160, "X", 24), "01", "graphite", bevel=0.002)
ff = bmesh.new()
for i in range(8):
    ring((-0.132 - i * 0.016, 0, ZA), 0.066, 0.053, 0.004, "X", 40, bm=ff)
mk("CoolingFins_Motor", ff, "07", "alu", bevel=0.0005, seg=1)
mk("Motor_EndCap", cyl((-0.276, 0, ZA), 0.046, 0.014, "X", 24), "01", "alu", bevel=0.002)
mk("Motor_EndGlow", ring((-0.2835, 0, ZA), 0.036, 0.028, 0.002, "X", 40), "05", "cyan", bevel=0)
# spade grips + paddle trigger
for s, sn in SIDES:
    for j, zz in enumerate((ZA + 0.052, ZA - 0.052)):
        mk("SpadeGrip_Arm_%s_%d" % (sn, j), box((-0.312, s * 0.050, zz), (0.090, 0.014, 0.012)), "03", "graphite", bevel=0.002)
    mk("SpadeGrip_Handle_%s" % sn, cyl((-0.350, s * 0.050, ZA), 0.0135, 0.110, "Z", 20), "03", "rubber", bevel=0.002)
tp = mk("Trigger_Paddle", box((-0.338, 0, ZA), (0.007, 0.070, 0.034)), "01", "alu", bevel=0.0015); recenter(tp, (-0.338, 0, ZA))
mk("Trigger_Post", cyl((-0.310, 0, ZA), 0.008, 0.060, "X", 16), "01", "graphite", bevel=0.001)
# carry handle
for i, xx in enumerate((-0.065, 0.065)):
    mk("CarryHandle_Upright_%d" % i, prism([(xx - 0.012, ZA + FY - 0.004), (xx + 0.012, ZA + FY - 0.004), (xx + 0.007, ZA + 0.128), (xx - 0.007, ZA + 0.128)], -0.014, 0.014), "03", "graphite", bevel=0.002)
mk("CarryHandle_Bar", cyl((0.0, 0, ZA + 0.124), 0.0125, 0.170, "X", 20), "03", "rubber", bevel=0.002)
# energy drum + feed chute (right side)
mk("EnergyDrum_Body", cyl((-0.020, -0.128, 0.030), 0.056, 0.110, "X", 32), "02", "ceramic", bevel=0.003, seg=3)
for i, xx in enumerate((-0.080, 0.040)):
    mk("EnergyDrum_Cap_%d" % i, cyl((xx, -0.128, 0.030), 0.050, 0.012, "X", 32), "01", "graphite", bevel=0.002)
mk("EnergyDrum_Glow", ring((-0.020, -0.128, 0.030), 0.0572, 0.054, 0.010, "X", 48), "05", "cyan", bevel=0.0004)
mk("EnergyDrum_Hub", cyl((0.049, -0.128, 0.030), 0.016, 0.008, "X", 6), "09", "alu", bevel=0.001)
mk("Feed_Chute", prism([(-0.040, ZA - 0.022), (0.040, ZA - 0.022), (0.040, ZA + 0.020), (-0.040, ZA + 0.020)], -0.098, -0.064), "01", "graphite", bevel=0.002)
# pintle mount
mk("Mount_Saddle", prism([(-0.050, ZA - FY + 0.004), (0.050, ZA - FY + 0.004), (0.036, -0.032), (-0.036, -0.032)], -0.028, 0.028), "03", "graphite", bevel=0.002)
mk("Mount_Pintle", cyl((0.0, 0, -0.052), 0.017, 0.044, "Z", 24), "03", "alu", bevel=0.0015)
# branding on the left housing flat
brand("L", 1, FY, [("Vortex_Text", "VORTEX M-6", 0.0100, -0.066, ZA - 0.004), ("JaKingStudios_Text", "JaKing Studios", 0.0066, 0.066, ZA - 0.008)])
crown("L", 1, FY, 0.066, ZA + 0.010, sc=0.0052)
holo_display((0.020, 0.090, ZA + 0.165), w=0.090, h=0.056)
muzzle_fx(0.650, ZA, r=0.038, count=420)
finalize()

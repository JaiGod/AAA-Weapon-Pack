"""TITAN RL-4 plasma rocket launcher - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="titan-rl4", name="Titan_RL4", file="TITAN_RL4_RocketLauncher",
           title="TITAN RL-4", ammo="01", reserve="/04", sub="PLASMA WARHEAD  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
ZT = 0.070; FY = 0.062 * cos(pi / 8)    # tube axis height, sleeve side-flat Y
mk("Tube_Launch", ring((0.020, 0, ZT), 0.056, 0.048, 0.860, "X", 48), "01", "graphite", bevel=0.001)
for nm, xc, ln in (("Front", 0.240, 0.220), ("Mid", -0.050, 0.220), ("Rear", -0.290, 0.140)):
    cuts = None
    if nm == "Front":
        cuts = [box((0.170 + i * 0.024, sy * FY, ZT), (0.008, 0.012, 0.030), rot=Matrix.Rotation(rad(-22), 4, 'Y')) for i in range(4) for sy in (1, -1)]
    mk("Armor_Sleeve_%s" % nm, ring((xc, 0, ZT), 0.062, 0.0555, ln, "X", 8), "02", "ceramic", bevel=0.0022, seg=3, cutters=cuts)
for i, xx in enumerate((0.095, -0.190)):
    mk("Conduit_Ring_%d" % i, ring((xx, 0, ZT), 0.0590, 0.0555, 0.010, "X", 48), "05", "cyan", bevel=0.0005)
mk("Muzzle_Guard", ring((0.452, 0, ZT), 0.072, 0.050, 0.030, "X", 8), "04", "graphite", bevel=0.003, seg=3)
mk("Muzzle_GlowRing", ring((0.4685, 0, ZT), 0.058, 0.050, 0.003, "X", 48), "05", "cyan", bevel=0)
mk("Venturi_Bell", cyl((-0.470, 0, ZT), 0.088, 0.120, "X", 32, r2=0.054), "04", "graphite", bevel=0.002,
   cutters=[cyl((-0.480, 0, ZT), 0.080, 0.130, "X", 32, r2=0.040)])
mk("Venturi_Glow", cyl((-0.418, 0, ZT), 0.044, 0.003, "X", 32), "05", "core", bevel=0)
mk("Venturi_Collar", ring((-0.405, 0, ZT), 0.064, 0.055, 0.016, "X", 8), "04", "alu", bevel=0.0015)
ff = bmesh.new()
for i in range(5):
    ring((-0.366 - i * 0.0065, 0, ZT), 0.067, 0.056, 0.003, "X", 40, bm=ff)
mk("CoolingFins_Rear", ff, "07", "alu", bevel=0.0004, seg=1)
# loaded warhead
mk("Warhead_Body", cyl((0.440, 0, ZT), 0.040, 0.070, "X", 32), "04", "ceramic", bevel=0.0015)
mk("Warhead_Band", ring((0.470, 0, ZT), 0.0412, 0.036, 0.008, "X", 40), "05", "cyan", bevel=0.0005)
mk("Warhead_Nose", cyl((0.505, 0, ZT), 0.040, 0.060, "X", 32, r2=0.009), "04", "alu", bevel=0.0015)
mk("Warhead_Tip", cyl((0.538, 0, ZT), 0.009, 0.006, "X", 16, r2=0.004), "05", "core", bevel=0)
# optics
picatinny("TopRail_Picatinny", -0.060, 0.250, ZT + 0.056)
SZ = ZT + 0.108
mk("Sight_Body", prism([(0.045, SZ - 0.026), (0.150, SZ - 0.026), (0.158, SZ + 0.012), (0.140, SZ + 0.026), (0.050, SZ + 0.026), (0.040, SZ + 0.008)], -0.022, 0.022), "06", "graphite", bevel=0.002,
   cutters=[box((0.150, 0, SZ), (0.030, 0.030, 0.028))])
mk("Sight_Lens", box((0.137, 0, SZ), (0.002, 0.030, 0.028)), "05", "core", bevel=0)
mk("Sight_Hood", prism([(0.060, SZ + 0.026), (0.150, SZ + 0.026), (0.165, SZ + 0.034), (0.066, SZ + 0.034)], -0.024, 0.024), "02", "ceramic", bevel=0.0015)
mk("Sight_Rangefinder", cyl((0.095, -0.031, SZ), 0.011, 0.070, "X", 20), "06", "alu", bevel=0.001)
mk("Sight_RangefinderLens", cyl((0.1305, -0.031, SZ), 0.008, 0.002, "X", 20), "05", "cyan", bevel=0)
# fire control, grips, shoulder rest
mk("Trigger_Housing", prism([(-0.035, 0.016), (0.115, 0.016), (0.115, -0.014), (0.095, -0.024), (-0.030, -0.024)], -0.020, 0.020), "01", "graphite", bevel=0.002)
trigger(0.045, -0.024, [(0.100, -0.024), (0.088, -0.062), (-0.024, -0.068)])
grip("Frame_Grip", (0.000, -0.018), (-0.032, -0.128), 0.036, 0.028)
grip("Frame_ForeGrip", (0.250, 0.012), (0.262, -0.105), 0.032, 0.028, grooves=6)
mk("ForeGrip_Clamp", ring((0.250, 0, ZT), 0.066, 0.061, 0.030, "X", 8), "03", "graphite", bevel=0.0015)
mk("Shoulder_Rest", prism([(-0.200, 0.014), (-0.345, 0.014), (-0.372, -0.050), (-0.340, -0.064), (-0.225, -0.022)], -0.030, 0.030), "03", "rubber", bevel=0.004, seg=3)
mk("Shoulder_Bracket", prism([(-0.195, 0.020), (-0.350, 0.020), (-0.350, 0.008), (-0.195, 0.008)], -0.034, 0.034), "03", "graphite", bevel=0.0015)
# capacitor pod (right) + control panel (left)
mk("Capacitor_Pod", cyl((-0.050, -0.092, ZT), 0.024, 0.200, "X", 24), "02", "ceramic", bevel=0.002, seg=3)
for i, xx in enumerate((-0.155, 0.055)):
    mk("Capacitor_Cap_%d" % i, cyl((xx, -0.092, ZT), 0.0205, 0.012, "X", 24), "04", "alu", bevel=0.0015)
mk("Capacitor_Glow", ring((-0.050, -0.092, ZT), 0.0250, 0.022, 0.012, "X", 32), "05", "cyan", bevel=0.0004)
for i, xx in enumerate((-0.115, 0.015)):
    mk("Capacitor_Bracket_%d" % i, box((xx, -0.068, ZT), (0.018, 0.024, 0.026)), "03", "graphite", bevel=0.0015)
mk("Control_Panel", box((-0.050, FY + 0.004, ZT + 0.004), (0.070, 0.008, 0.030)), "01", "graphite", bevel=0.0015)
for i in range(4):
    strip("Control_LED_%d" % i, (-0.074 + i * 0.016, FY + 0.0085, ZT + 0.010), (0.010, 0.001, 0.006), bevel=0)
for s, sn in SIDES:
    strip("Conduit_Sleeve_%s" % sn, (0.240, s * (FY + 0.0004), ZT + 0.0195), (0.190, 0.0014, 0.003))
    strip("Vent_Glow_%s" % sn, (0.206, s * (FY - 0.005), ZT), (0.100, 0.001, 0.028), bevel=0)
    brand(sn, s, FY, [("Titan_Text", "TITAN RL-4", 0.0150, -0.050, ZT - 0.013), ("JaKingStudios_Text", "JaKing Studios", 0.0100, 0.262, ZT - 0.012),
                      ("Model_Text", "PROTOTYPE 2150", 0.0060, -0.290, ZT + 0.008)])
    crown(sn, s, FY, -0.290, ZT - 0.008, sc=0.0065)
holo_display((0.060, 0.070, SZ + 0.075), w=0.090, h=0.056)
muzzle_fx(0.545, ZT, r=0.02, count=220)
finalize()

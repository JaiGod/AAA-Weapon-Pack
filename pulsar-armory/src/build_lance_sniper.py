"""LANCE R-12 long-range rail rifle - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="lance-r12", name="Lance_R12", file="LANCE_R12_RailSniper",
           title="LANCE R-12", ammo="05", reserve="/20", sub="RAIL SLUG  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
YC = 0.020; P0, P1 = 0.0195, 0.0290; RC = (-0.035, 0.070); ZB = 0.048
RY = Matrix.Rotation
SLOTS = [(-0.190 - i * 0.012, -0.135 - i * 0.004, 0.060 + i * 0.009) for i in range(3)]
cut0 = [cyl((RC[0], 0, RC[1]), 0.0150, 0.1, "Y", 40)]
for s, _ in SIDES:
    cut0.append(box((-0.172, s * 0.021, 0.069), (0.085, 0.020, 0.030)))
mk("Receiver_Chassis", prism([(0.262, 0.000), (0.262, 0.086), (0.220, 0.096), (-0.200, 0.096), (-0.272, 0.070), (-0.272, 0.010), (-0.220, -0.005), (0.100, -0.012)], -YC, YC), "01", "graphite", bevel=0.0018, cutters=cut0)
PL = {"A": [(0.252, 0.050), (0.252, 0.082), (0.215, 0.091), (0.060, 0.091), (0.045, 0.050)],
      "B": [(0.033, 0.050), (0.048, 0.091), (-0.100, 0.091), (-0.115, 0.050)],
      "C": [(-0.127, 0.050), (-0.112, 0.091), (-0.198, 0.091), (-0.262, 0.068), (-0.262, 0.050)],
      "D": [(0.252, 0.040), (0.252, 0.008), (0.102, -0.004), (0.087, 0.040)],
      "E": [(0.075, 0.040), (0.090, -0.004), (-0.212, 0.003), (-0.262, 0.016), (-0.262, 0.040)]}
for s, sn in SIDES:
    y0, y1 = sorted((s * P0, s * P1)); ym = s * (P0 + P1) / 2
    for k, pts in PL.items():
        cuts = None
        if k == "A":
            cuts = [box((0.100 + i * 0.022, ym, 0.070), (0.007, 0.03, 0.024), rot=RY(rad(-20), 4, 'Y')) for i in range(5)]
        if k == "B":
            cuts = [cyl((RC[0], ym, RC[1]), 0.0150, 0.03, "Y", 40)]
        if k == "C":
            cuts = slot_cutters(SLOTS, ym)
        mk("Armor_%s_%s" % (k, sn), prism(pts, y0, y1), "02", "ceramic", bevel=0.0015, seg=3, cutters=cuts)
    strip("Conduit_Main_%s" % sn, (-0.005, s * 0.0212, 0.045), (0.515, 0.003, 0.005))
    strip("Vent_Glow_%s" % sn, (0.144, s * 0.0180, 0.070), (0.110, 0.001, 0.022), bevel=0)
    brand(sn, s, P1, [("Lance_Text", "LANCE R-12", 0.0130, -0.070, 0.0200), ("JaKingStudios_Text", "JaKing Studios", 0.0080, 0.170, 0.0230),
                      ("Model_Text", "MK-II  PROTOTYPE 2150", 0.0045, -0.180, 0.0560 - 0.030)])
    crown(sn, s, P1, -0.212, 0.0270, sc=0.0060)
    hx = bmesh.new()
    for i in range(9):
        box((-0.205 + i * 0.0085, s * 0.0150, 0.069), (0.0022, 0.007, 0.026), bm=hx)
    mk("HeatExchanger_Fins_%s" % sn, hx, "08", "alu", bevel=0.0003, seg=1)
    strip("HeatExchanger_Glow_%s" % sn, (-0.172, s * 0.0116, 0.069), (0.080, 0.0012, 0.022), bevel=0)
plate_bolts("Fasteners_PlateBolts", PL.values(), P1)
louvres(SLOTS, 0.0255)
reactor(RC, 0.0150, 0.0165, P1)
# 04 accelerator rails
mk("Rail_Upper", prism([(0.262, 0.066), (0.262, 0.086), (0.860, 0.078), (0.905, 0.070), (0.905, 0.064), (0.860, 0.062)], -0.011, 0.011), "04", "graphite", bevel=0.0016)
mk("Rail_Lower", prism([(0.262, 0.030), (0.262, 0.010), (0.860, 0.018), (0.905, 0.026), (0.905, 0.032), (0.860, 0.034)], -0.011, 0.011), "04", "graphite", bevel=0.0016)
strip("Rail_BoreGlow", (0.580, 0, ZB), (0.640, 0.004, 0.007), key="core", bevel=0)
for s, sn in SIDES:
    sh = [(0.264, 0.008), (0.264, 0.088), (0.500, 0.084), (0.540, 0.066), (0.540, 0.030), (0.500, 0.012)]
    cuts = [box((0.320 + i * 0.036, s * 0.0145, ZB), (0.012, 0.02, 0.030), rot=RY(rad(-25), 4, 'Y')) for i in range(5)]
    mk("Rail_Shroud_%s" % sn, prism(sh, *sorted((s * 0.011, s * 0.0175))), "02", "ceramic", bevel=0.0014, seg=3, cutters=cuts)
    strip("Rail_SideGlow_%s" % sn, (0.700, s * 0.0112, 0.0725), (0.300, 0.001, 0.003), bevel=0)
for i in range(7):
    xx = 0.575 + i * 0.047
    mk("Rail_Capacitor_%d" % i, ring((xx, 0, ZB), 0.040, 0.030, 0.011, "X", 8), "04", "alu", bevel=0.0012)
    mk("Rail_CapacitorGlow_%d" % i, ring((xx + 0.007, 0, ZB), 0.034, 0.030, 0.002, "X", 8), "05", "cyan", bevel=0)
ff = bmesh.new()
for i in range(14):
    box((0.285 + i * 0.016, 0, 0.0925), (0.003, 0.030, 0.012), bm=ff)
mk("CoolingFins_Barrel", ff, "07", "alu", bevel=0.0004, seg=1)
# 06 optics
picatinny("TopRail_Picatinny", -0.170, 0.215, 0.096)
SZ = 0.150
mk("Scope_Tube", cyl((0.0, 0, SZ), 0.0185, 0.250, "X", 32), "06", "graphite", bevel=0.001)
mk("Scope_Objective", cyl((0.150, 0, SZ), 0.0200, 0.075, "X", 32, r2=0.0310), "06", "ceramic", bevel=0.0015)
mk("Scope_ObjectiveLens", cyl((0.1868, 0, SZ), 0.0270, 0.002, "X", 32), "05", "core", bevel=0)
mk("Scope_ObjectiveRing", ring((0.188, 0, SZ), 0.0320, 0.0270, 0.006, "X", 40), "06", "graphite", bevel=0.0008)
mk("Scope_Ocular", cyl((-0.145, 0, SZ), 0.0245, 0.055, "X", 32, r2=0.0190), "06", "graphite", bevel=0.0015)
mk("Scope_OcularLens", cyl((-0.1735, 0, SZ), 0.0200, 0.002, "X", 32), "05", "cyan", bevel=0)
mk("Scope_TurretTop", cyl((0.010, 0, SZ + 0.026), 0.0115, 0.018, "Z", 20), "06", "alu", bevel=0.001)
mk("Scope_TurretSide", cyl((0.010, -0.026, SZ), 0.0115, 0.018, "Y", 20), "06", "alu", bevel=0.001)
for i, xx in enumerate((-0.075, 0.075)):
    mk("Scope_Mount_%d" % i, prism([(xx - 0.013, 0.108), (xx + 0.013, 0.108), (xx + 0.010, SZ + 0.006), (xx - 0.010, SZ + 0.006)], -0.016, 0.016), "06", "graphite", bevel=0.0015,
       cutters=[cyl((xx, 0, SZ), 0.0180, 0.05, "X", 32)])
    mk("Scope_MountRing_%d" % i, ring((xx, 0, SZ), 0.0225, 0.0183, 0.018, "X", 32), "06", "alu", bevel=0.0008)
# 03 frame: grip, cell, stock, bipod
mk("Trigger_Housing", prism([(-0.050, -0.006), (0.055, -0.010), (0.055, -0.030), (-0.040, -0.030)], -0.0185, 0.0185), "01", "graphite", bevel=0.002)
trigger(0.000, -0.030, [(0.050, -0.030), (0.036, -0.068), (-0.078, -0.074)])
grip("Frame_Grip", (-0.062, -0.004), (-0.100, -0.122), 0.036, 0.028)
mk("EnergyCell_Body", prism([(0.072, -0.010), (0.165, -0.010), (0.170, -0.074), (0.156, -0.088), (0.086, -0.088)], -0.018, 0.018), "01", "graphite", bevel=0.002)
mk("EnergyCell_Cap", prism([(0.090, -0.088), (0.152, -0.088), (0.146, -0.097), (0.096, -0.097)], -0.015, 0.015), "01", "alu", bevel=0.0012)
for s, sn in SIDES:
    for i in range(3):
        strip("EnergyCell_ChargeLED_%s_%d" % (sn, i), (0.100 + i * 0.022, s * 0.0183, -0.050), (0.013, 0.0014, 0.022))
mk("Stock_Spine_Upper", beam((-0.268, 0.060), (-0.505, 0.050), 0.018, 0.024, ext=0.004), "03", "graphite", bevel=0.002,
   cutters=[beam((-0.31 - i * 0.05, 0.058 - i * 0.002), (-0.34 - i * 0.05, 0.057 - i * 0.002), 0.007, 0.05) for i in range(3)])
mk("Stock_Spine_Lower", beam((-0.250, 0.004), (-0.505, -0.040), 0.012, 0.016, ext=0.004), "03", "graphite", bevel=0.0015)
mk("Stock_Brace", beam((-0.400, 0.054), (-0.425, -0.026), 0.010, 0.012, ext=0.003), "03", "alu", bevel=0.001)
mk("Stock_ButtPad", prism([(-0.505, 0.078), (-0.528, 0.062), (-0.534, -0.040), (-0.518, -0.072), (-0.502, -0.072)], -0.022, 0.022), "03", "rubber", bevel=0.003, seg=3)
mk("Stock_CheekRest", prism([(-0.300, 0.072), (-0.445, 0.070), (-0.452, 0.096), (-0.312, 0.102)], -0.015, 0.015), "02", "ceramic", bevel=0.0025, seg=3)
mk("Bipod_Hub", box((0.420, 0, 0.004), (0.040, 0.044, 0.016)), "03", "graphite", bevel=0.002)
for s, sn in SIDES:
    r = Matrix.Rotation(rad(30 * s), 4, 'X')
    mk("Bipod_Leg_%s" % sn, box((0.420, s * 0.066, -0.086), (0.014, 0.011, 0.200), rot=r), "03", "alu", bevel=0.0015)
    mk("Bipod_Foot_%s" % sn, box((0.420, s * 0.117, -0.172), (0.034, 0.022, 0.008)), "03", "rubber", bevel=0.002)
holo_display((-0.045, 0.062, 0.222), w=0.090, h=0.056)
muzzle_fx(0.910, ZB, r=0.012, count=260)
finalize()

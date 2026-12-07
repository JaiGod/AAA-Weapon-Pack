"""STRIX S-9 compact energy SMG - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="strix-s9", name="Strix_S9", file="STRIX_S9_EnergySMG",
           title="STRIX S-9", ammo="48", reserve="/192", sub="PULSE CELL  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
YC = 0.018; P0, P1 = 0.0175, 0.0260; RC = (-0.075, 0.058); ZB = 0.050
RY = Matrix.Rotation
mk("Receiver_Chassis", prism([(0.200, 0.020), (0.200, 0.072), (0.170, 0.084), (-0.130, 0.084), (-0.165, 0.062), (-0.165, 0.010), (-0.120, 0.000), (0.110, 0.000)], -YC, YC), "01", "graphite", bevel=0.0016,
   cutters=[cyl((RC[0], 0, RC[1]), 0.0135, 0.1, "Y", 40)])
PL = {"A": [(0.192, 0.036), (0.192, 0.069), (0.166, 0.079), (0.020, 0.079), (0.006, 0.036)],
      "B": [(-0.006, 0.036), (0.008, 0.079), (-0.128, 0.079), (-0.157, 0.060), (-0.157, 0.036)],
      "C": [(0.192, 0.027), (0.192, 0.012), (0.110, 0.005), (-0.118, 0.005), (-0.157, 0.016), (-0.157, 0.027)]}
for s, sn in SIDES:
    y0, y1 = sorted((s * P0, s * P1)); ym = s * (P0 + P1) / 2
    ca = [box((0.060 + i * 0.020, ym, 0.058), (0.006, 0.03, 0.024), rot=RY(rad(-24), 4, 'Y')) for i in range(6)]
    mk("Armor_A_%s" % sn, prism(PL["A"], y0, y1), "02", "ceramic", bevel=0.0014, seg=3, cutters=ca)
    mk("Armor_B_%s" % sn, prism(PL["B"], y0, y1), "02", "ceramic", bevel=0.0014, seg=3, cutters=[cyl((RC[0], ym, RC[1]), 0.0135, 0.03, "Y", 40)])
    mk("Armor_C_%s" % sn, prism(PL["C"], y0, y1), "02", "ceramic", bevel=0.0014, seg=3)
    strip("Conduit_Main_%s" % sn, (0.017, s * 0.0190, 0.0315), (0.350, 0.003, 0.0045))
    strip("Vent_Glow_%s" % sn, (0.110, s * 0.0160, 0.058), (0.125, 0.001, 0.022), bevel=0)
    brand(sn, s, P1, [("Strix_Text", "STRIX S-9", 0.0090, 0.130, 0.0165), ("JaKingStudios_Text", "JaKing Studios", 0.0068, -0.020, 0.0160)])
    crown(sn, s, P1, -0.125, 0.0180, sc=0.0048)
plate_bolts("Fasteners_PlateBolts", PL.values(), P1, inset=0.0065, r=0.0019)
reactor(RC, 0.0135, 0.015, P1)
# emitter: short barrel in an octagonal ceramic shroud
mk("Emitter_Barrel", cyl((0.265, 0, ZB), 0.0095, 0.130, "X", 24), "04", "graphite", bevel=0.001)
mk("Emitter_Shroud", ring((0.250, 0, ZB), 0.030, 0.012, 0.085, "X", 8), "02", "ceramic", bevel=0.002, seg=3,
   cutters=[box((0.225 + i * 0.018, 0, ZB), (0.008, 0.1, 0.016)) for i in range(4)])
strip("Emitter_ShroudGlow", (0.250, 0, ZB), (0.074, 0.040, 0.012), key="core", bevel=0)
mk("Emitter_Collar", cyl((0.204, 0, ZB), 0.026, 0.010, "X", 8), "04", "graphite", bevel=0.0015)
mk("Emitter_LensRing", ring((0.2955, 0, ZB), 0.026, 0.014, 0.005, "X", 40), "04", "cyan", bevel=0.0005)
for i, xx in enumerate((0.308, 0.320)):
    mk("Emitter_FocusCoil_%d" % i, ring((xx, 0, ZB), 0.019 - i * 0.003, 0.0095, 0.006, "X", 32), "04", "alu", bevel=0.0008)
mk("Emitter_BoreGlow", cyl((0.3305, 0, ZB), 0.0070, 0.002, "X", 20), "05", "core", bevel=0)
# rail + reflex sight
picatinny("TopRail_Picatinny", -0.110, 0.160, 0.084, w=0.022)
mk("Sight_Base", box((0.020, 0, 0.1035), (0.050, 0.026, 0.010)), "06", "graphite", bevel=0.0012)
mk("Sight_Frame", prism([(0.030, 0.108), (0.044, 0.108), (0.040, 0.142), (0.030, 0.146)], -0.016, 0.016), "06", "graphite", bevel=0.0015,
   cutters=[box((0.036, 0, 0.127), (0.03, 0.024, 0.026))])
mk("Sight_Glass", box((0.036, 0, 0.127), (0.0012, 0.024, 0.026)), "05", "glass", bevel=0)
strip("Sight_Reticle", (0.0352, 0, 0.127), (0.0006, 0.004, 0.004), key="core", bevel=0)
strip("Sight_Emitter", (0.002, 0, 0.1095), (0.006, 0.008, 0.003))
# frame: grip, stick cell, vertical foregrip, wire stock
mk("Trigger_Housing", prism([(-0.070, 0.002), (0.030, 0.002), (0.030, -0.018), (-0.062, -0.018)], -0.016, 0.016), "01", "graphite", bevel=0.002)
trigger(-0.018, -0.018, [(0.026, -0.018), (0.016, -0.052), (-0.082, -0.058)])
grip("Frame_Grip", (-0.075, 0.004), (-0.108, -0.105), 0.034, 0.026)
mk("EnergyCell_Stick", prism([(0.048, 0.004), (0.090, 0.004), (0.104, -0.130), (0.064, -0.134)], -0.013, 0.013), "01", "graphite", bevel=0.002)
mk("EnergyCell_Cap", prism([(0.062, -0.134), (0.106, -0.130), (0.104, -0.141), (0.066, -0.145)], -0.015, 0.015), "01", "alu", bevel=0.0012)
for s, sn in SIDES:
    strip("EnergyCell_Gauge_%s" % sn, (0.079, s * 0.0133, -0.070), (0.006, 0.0014, 0.090), rot=RY(rad(-6.5), 4, 'Y'))
mk("ForeGrip_Mount", box((0.150, 0, -0.004), (0.036, 0.024, 0.010)), "03", "graphite", bevel=0.0015)
mk("ForeGrip", cyl((0.150, 0, -0.050), 0.0135, 0.085, "Z", 20), "03", "rubber", bevel=0.002)
mk("Stock_Wire_Upper", beam((-0.160, 0.066), (-0.330, 0.060), 0.008, 0.030, ext=0.003), "03", "alu", bevel=0.0015,
   cutters=[box((-0.245, 0, 0.063), (0.150, 0.016, 0.03))])
mk("Stock_Wire_Lower", beam((-0.160, 0.014), (-0.330, -0.020), 0.007, 0.012, ext=0.003), "03", "graphite", bevel=0.0012)
mk("Stock_ButtPlate", prism([(-0.328, 0.074), (-0.344, 0.064), (-0.348, -0.018), (-0.338, -0.036), (-0.326, -0.034)], -0.018, 0.018), "03", "rubber", bevel=0.0025, seg=3)
fb = bmesh.new()
for i in range(7):
    box((-0.118 - i * 0.006, 0, 0.0865 - i * 0.0035), (0.0024, 0.030, 0.010), bm=fb)
mk("CoolingFins_Rear", fb, "07", "alu", bevel=0.0004, seg=1)
holo_display((-0.050, 0.004, 0.168), w=0.075, h=0.047, projector=(-0.060, 0, 0.1008))
muzzle_fx(0.334, ZB, r=0.009, count=220)
finalize()

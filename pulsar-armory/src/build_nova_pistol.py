"""NOVA P-7 energy sidearm - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="nova-p7", name="Nova_P7", file="NOVA_P7_EnergyPistol",
           title="NOVA P-7", ammo="12", reserve="/48", sub="ION CELL  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
YS = 0.013; ZB = 0.044; RC = (-0.066, 0.044)
RY = Matrix.Rotation
# 01 upper chassis + lower frame
mk("Upper_Chassis", prism([(0.118, 0.018), (0.118, 0.058), (0.100, 0.068), (-0.098, 0.068), (-0.120, 0.050), (-0.114, 0.018)], -YS, YS), "01", "graphite", bevel=0.0015,
   cutters=[cyl((RC[0], 0, RC[1]), 0.0118, 0.1, "Y", 40)])
mk("Lower_Frame", prism([(0.116, 0.019), (0.116, 0.004), (0.052, -0.006), (0.026, 0.000), (-0.108, 0.000), (-0.126, 0.012), (-0.114, 0.019)], -0.012, 0.012), "01", "graphite", bevel=0.0015)
rb = bmesh.new()
for i in range(5):
    box((0.066 + i * 0.0105, 0, 0.0015 - i * 0.0006), (0.006, 0.027, 0.006), bm=rb)
mk("Accessory_Rail", rb, "06", "alu", bevel=0.0006, seg=1)
trigger(0.010, 0.000, [(0.052, -0.006), (0.044, -0.042), (-0.072, -0.050)])
mk("Slide_Release", box((-0.015, 0.0125, 0.012), (0.022, 0.003, 0.005)), "01", "alu", bevel=0.0008)
mk("Charge_Knob", cyl((-0.1215, 0, 0.046), 0.0075, 0.007, "X", 20), "01", "alu", bevel=0.001)
# 02 armour
PL = {"A_Front": [(0.112, 0.027), (0.112, 0.056), (0.097, 0.0645), (0.012, 0.0645), (0.002, 0.027)],
      "B_Rear": [(-0.008, 0.027), (0.002, 0.0645), (-0.096, 0.0645), (-0.114, 0.049), (-0.109, 0.027)]}
for s, sn in SIDES:
    y0, y1 = sorted((s * (YS - 0.0005), s * (YS + 0.0050))); ym = s * (YS + 0.002)
    ca = [box((0.074 + i * 0.012, ym, 0.046), (0.005, 0.03, 0.022), rot=RY(rad(-22), 4, 'Y')) for i in range(3)]
    mk("Armor_A_Front_%s" % sn, prism(PL["A_Front"], y0, y1), "02", "ceramic", bevel=0.0012, seg=3, cutters=ca)
    mk("Armor_B_Rear_%s" % sn, prism(PL["B_Rear"], y0, y1), "02", "ceramic", bevel=0.0012, seg=3, cutters=[cyl((RC[0], ym, RC[1]), 0.0118, 0.03, "Y", 40)])
    strip("Conduit_Main_%s" % sn, (0.0, s * (YS + 0.0008), 0.0228), (0.224, 0.0022, 0.0034))
    strip("Conduit_Dash_%s" % sn, (-0.020, s * (YS + 0.0050), 0.058), (0.030, 0.0012, 0.0026))
    strip("Vent_Glow_%s" % sn, (0.086, s * (YS - 0.002), 0.046), (0.040, 0.001, 0.020), bevel=0)
    brand(sn, s, YS + 0.005, [("Nova_Text", "NOVA P-7", 0.0085, 0.036, 0.0415)])
    brand(sn, s, 0.012, [("JaKingStudios_Text", "JaKing Studios", 0.0056, -0.050, 0.0095)])
    crown(sn, s, 0.012, 0.004, 0.0100, sc=0.0042)
plate_bolts("Fasteners_PlateBolts", PL.values(), YS + 0.005, inset=0.006, r=0.0017)
# 05 reactor
reactor(RC, 0.0118, 0.0105, YS + 0.005)
# 04 emitter
mk("Emitter_Barrel", cyl((0.131, 0, ZB), 0.0080, 0.030, "X", 24), "04", "graphite", bevel=0.0008)
mk("Emitter_LensRing", ring((0.1195, 0, ZB), 0.0165, 0.0105, 0.004, "X", 40), "04", "cyan", bevel=0.0005)
for i, xx in enumerate((0.129, 0.138)):
    mk("Emitter_FocusCoil_%d" % i, ring((xx, 0, ZB), 0.0140 - i * 0.002, 0.0080, 0.005, "X", 32), "04", "alu", bevel=0.0008)
mk("Emitter_BoreGlow", cyl((0.1462, 0, ZB), 0.0058, 0.002, "X", 20), "05", "core", bevel=0)
mk("Emitter_Compensator", prism([(0.116, 0.004), (0.116, 0.026), (0.142, 0.024), (0.146, 0.012), (0.136, 0.004)], -0.010, 0.010), "04", "graphite", bevel=0.0015)
strip("Emitter_CompGlow", (0.1455, 0, 0.016), (0.0015, 0.012, 0.004))
# 06 sights + rail
picatinny("TopRail_Picatinny", -0.030, 0.086, 0.068, w=0.016)
mk("Sight_Rear", box((-0.086, 0, 0.0735), (0.014, 0.022, 0.011)), "06", "graphite", bevel=0.001, cutters=[box((-0.086, 0, 0.077), (0.03, 0.006, 0.008))])
for s, sn in SIDES:
    strip("Sight_RearDot_%s" % sn, (-0.0932, s * 0.0065, 0.0755), (0.001, 0.003, 0.003), bevel=0)
mk("Sight_Front", prism([(0.092, 0.068), (0.108, 0.068), (0.103, 0.081), (0.097, 0.081)], -0.003, 0.003), "06", "ceramic", bevel=0.0008)
strip("Sight_FrontDot", (0.0965, 0, 0.0765), (0.001, 0.003, 0.003), bevel=0)
# 07 cooling
fb = bmesh.new()
for i in range(6):
    box((-0.044 - i * 0.0052, 0, 0.0715), (0.0022, 0.022, 0.007), bm=fb)
mk("CoolingFins_Dorsal", fb, "07", "alu", bevel=0.0003, seg=1)
# 03 grip + cell
GT, GB = (-0.060, 0.010), (-0.090, -0.098)
grip("Frame_Grip", GT, GB, 0.040, 0.025)
q = (Vector((GB[0], 0, GB[1])) - Vector((GT[0], 0, GT[1]))).normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
mk("EnergyCell_Base", box((GB[0] - 0.0015, 0, GB[1] - 0.006), (0.010, 0.030, 0.048), rot=q), "01", "alu", bevel=0.0015)
strip("EnergyCell_Glow", (GB[0] - 0.003, 0, GB[1] - 0.012), (0.002, 0.020, 0.030), rot=q)
# 10 hologram + 12 fx
holo_display((-0.020, 0.004, 0.128), w=0.062, h=0.039, projector=(0.020, 0, 0.0848))
muzzle_fx(0.149, ZB, r=0.007, count=160)
finalize()

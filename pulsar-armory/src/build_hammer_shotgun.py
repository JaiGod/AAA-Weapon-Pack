"""HAMMER SG-8 triple-emitter scatter shotgun - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="hammer-sg8", name="Hammer_SG8", file="HAMMER_SG8_ScatterShotgun",
           title="HAMMER SG-8", ammo="08", reserve="/32", sub="SCATTER SHELL  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
YC = 0.022; P0, P1 = 0.0215, 0.0310; RC = (-0.060, 0.052); ZB = 0.058
RY = Matrix.Rotation
mk("Receiver_Chassis", prism([(0.180, 0.004), (0.180, 0.092), (0.150, 0.100), (-0.150, 0.100), (-0.215, 0.070), (-0.215, 0.012), (-0.170, 0.000), (0.120, -0.004)], -YC, YC), "01", "graphite", bevel=0.0018,
   cutters=[cyl((RC[0], 0, RC[1]), 0.0185, 0.1, "Y", 44)])
PL = {"A": [(0.172, 0.010), (0.172, 0.088), (0.146, 0.095), (0.030, 0.095), (0.010, 0.050), (0.030, 0.004)],
      "B": [(-0.004, 0.050), (0.016, 0.095), (-0.148, 0.095), (-0.206, 0.068), (-0.206, 0.018), (-0.168, 0.006), (0.016, 0.004)]}
for s, sn in SIDES:
    y0, y1 = sorted((s * P0, s * P1)); ym = s * (P0 + P1) / 2
    ca = [box((0.100, ym, 0.026 + i * 0.016), (0.110 - i * 0.012, 0.03, 0.006)) for i in range(4)]
    mk("Armor_A_%s" % sn, prism(PL["A"], y0, y1), "02", "ceramic", bevel=0.0016, seg=3, cutters=ca)
    mk("Armor_B_%s" % sn, prism(PL["B"], y0, y1), "02", "ceramic", bevel=0.0016, seg=3, cutters=[cyl((RC[0], ym, RC[1]), 0.0185, 0.03, "Y", 44)])
    strip("Vent_Glow_%s" % sn, (0.100, s * 0.0200, 0.050), (0.112, 0.001, 0.062), bevel=0)
    strip("Conduit_Dash_%s" % sn, (-0.110, s * (P1 + 0.0002), 0.0835), (0.080, 0.0014, 0.0034))
    brand(sn, s, P1, [("Hammer_Text", "HAMMER SG-8", 0.0115, -0.130, 0.0260), ("JaKingStudios_Text", "JaKing Studios", 0.0072, -0.105, 0.0660)])
    crown(sn, s, P1, -0.180, 0.0450, sc=0.0055)
plate_bolts("Fasteners_PlateBolts", PL.values(), P1)
reactor(RC, 0.0185, 0.019, P1)
# triple emitter cluster
bc = None
for k in range(3):
    a = pi / 2 + 2 * pi * k / 3
    y, z = 0.019 * cos(a), ZB + 0.019 * sin(a)
    bc = cyl((0.380, y, z), 0.0130, 0.400, "X", 24, bm=bc)
    mk("Emitter_BoreGlow_%d" % k, cyl((0.5805, y, z), 0.0095, 0.002, "X", 20), "05", "core", bevel=0)
    mk("Emitter_MuzzleRing_%d" % k, ring((0.5760, y, z), 0.0165, 0.0100, 0.010, "X", 24), "04", "alu", bevel=0.001)
mk("Emitter_Barrels", bc, "04", "graphite", bevel=0.001)
for i, xx in enumerate((0.215, 0.520)):
    mk("Emitter_Band_%d" % i, ring((xx, 0, ZB), 0.044, 0.010, 0.022, "X", 6), "04", "graphite", bevel=0.002)
mk("Emitter_HeatShield", prism([(0.190, 0.098), (0.500, 0.092), (0.500, 0.100), (0.190, 0.108)], -0.024, 0.024), "02", "ceramic", bevel=0.0018, seg=3,
   cutters=[box((0.240 + i * 0.034, 0, 0.100), (0.016, 0.030, 0.03)) for i in range(7)])
strip("Emitter_HeatGlow", (0.345, 0, 0.0930), (0.290, 0.026, 0.002), bevel=0)
# pump fore-end (animated stroke) on a guide tube
mk("Pump_GuideTube", cyl((0.345, 0, 0.012), 0.0090, 0.330, "X", 20), "03", "alu", bevel=0.001)
pm = mk("Pump_ForeEnd", prism([(0.300, 0.030), (0.300, -0.012), (0.320, -0.022), (0.440, -0.022), (0.460, -0.012), (0.460, 0.030)], -0.026, 0.026), "03", "rubber", bevel=0.003, seg=3,
        cutters=[box((0.325 + i * 0.022, sy * 0.027, 0.004), (0.008, 0.006, 0.05)) for i in range(6) for sy in (1, -1)])
pm["stroke"] = 0.055
picatinny("TopRail_Picatinny", -0.130, 0.150, 0.100)
mk("Sight_Rear", box((-0.105, 0, 0.1205), (0.016, 0.026, 0.012)), "06", "graphite", bevel=0.001, cutters=[box((-0.105, 0, 0.125), (0.03, 0.007, 0.010))])
mk("Sight_Front", prism([(0.490, 0.100), (0.512, 0.100), (0.506, 0.120), (0.496, 0.120)], -0.004, 0.004), "06", "ceramic", bevel=0.001)
strip("Sight_FrontDot", (0.4955, 0, 0.114), (0.001, 0.004, 0.004), bevel=0)
# fire control, grip, shell rack, stock
mk("Trigger_Housing", prism([(-0.070, 0.002), (0.040, -0.002), (0.040, -0.022), (-0.062, -0.022)], -0.0185, 0.0185), "01", "graphite", bevel=0.002)
trigger(-0.012, -0.022, [(0.036, -0.022), (0.024, -0.058), (-0.090, -0.064)])
grip("Frame_Grip", (-0.085, 0.002), (-0.122, -0.115), 0.038, 0.030)
for s, sn in SIDES:
    for i in range(4):
        mk("ShellRack_Cell_%s_%d" % (sn, i), cyl((0.060 + i * 0.026, s * 0.0345, -0.004), 0.0105, 0.050, "Z", 16), "01", "alu", bevel=0.001)
        strip("ShellRack_Glow_%s_%d" % (sn, i), (0.060 + i * 0.026, s * 0.0455, -0.004), (0.006, 0.001, 0.034))
    mk("ShellRack_Carrier_%s" % sn, box((0.099, s * 0.0340, -0.004), (0.112, 0.008, 0.022)), "03", "graphite", bevel=0.0012)
mk("Stock_Body", prism([(-0.212, 0.074), (-0.440, 0.058), (-0.446, -0.040), (-0.400, -0.044), (-0.300, 0.004), (-0.212, 0.014)], -0.019, 0.019), "02", "ceramic", bevel=0.003, seg=3,
   cutters=[prism([(-0.300, 0.046), (-0.400, 0.040), (-0.404, -0.012), (-0.330, 0.014)], -0.03, 0.03)])
mk("Stock_ButtPad", prism([(-0.440, 0.064), (-0.462, 0.050), (-0.466, -0.034), (-0.452, -0.048), (-0.440, -0.046)], -0.023, 0.023), "03", "rubber", bevel=0.003, seg=3)
strip("Stock_Glow", (-0.352, 0, 0.0545), (0.090, 0.040, 0.002), bevel=0)
holo_display((-0.020, 0.004, 0.196), w=0.090, h=0.056, projector=(-0.030, 0, 0.1168))
muzzle_fx(0.585, ZB, r=0.030, count=380)
finalize()

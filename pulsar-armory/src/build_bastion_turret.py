"""BASTION T-3 triple-barrel defence turret - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="bastion-t3", name="Bastion_T3", file="BASTION_T3_DefenceTurret",
           title="BASTION T-3", ammo="900", reserve="", sub="TRI-LANCE  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
ZB = 0.480; HY = 0.150; PY = 0.166; RC = (-0.060, 0.490)
# platform
mk("Base_Platform", cyl((0, 0, 0.030), 0.460, 0.060, "Z", 8), "03", "graphite", bevel=0.006, seg=3)
mk("Base_Deck", ring((0, 0, 0.066), 0.410, 0.250, 0.012, "Z", 8), "02", "ceramic", bevel=0.004, seg=3)
mk("Base_DeckGlow", ring((0, 0, 0.064), 0.250, 0.225, 0.012, "Z", 48), "05", "cyan", bevel=0)
ft = bmesh.new()
for k in range(4):
    a = pi / 4 + pi / 2 * k
    box((0.470 * cos(a), 0.470 * sin(a), 0.020), (0.160, 0.090, 0.040), rot=Matrix.Rotation(a, 4, 'Z'), bm=ft)
mk("Base_Outriggers", ft, "03", "alu", bevel=0.004)
mk("Pedestal", cyl((0, 0, 0.195), 0.170, 0.260, "Z", 8, r2=0.120), "02", "ceramic", bevel=0.005, seg=3)
mk("Pedestal_SlewRing", ring((0, 0, 0.338), 0.175, 0.100, 0.030, "Z", 40), "03", "alu", bevel=0.003)
mk("Pedestal_SlewGlow", ring((0, 0, 0.322), 0.180, 0.150, 0.004, "Z", 40), "05", "cyan", bevel=0)
# head
HP = [(-0.300, 0.355), (-0.345, 0.500), (-0.225, 0.625), (0.200, 0.625), (0.345, 0.530), (0.345, 0.400), (0.200, 0.355)]
mk("Head_Chassis", prism(HP, -HY, HY), "01", "graphite", bevel=0.005, cutters=[cyl((RC[0], 0, RC[1]), 0.052, 0.6, "Y", 48)])
PLT = [(-0.275, 0.375), (-0.315, 0.498), (-0.215, 0.602), (0.190, 0.602), (0.320, 0.518), (0.320, 0.412), (0.190, 0.375)]
for s, sn in SIDES:
    cuts = [cyl((RC[0], s * 0.158, RC[1]), 0.052, 0.05, "Y", 48)] + [box((0.150 + i * 0.040, s * 0.158, 0.500), (0.014, 0.05, 0.120), rot=Matrix.Rotation(rad(-22), 4, 'Y')) for i in range(4)]
    mk("Head_Armor_%s" % sn, prism(PLT, *sorted((s * HY, s * PY))), "02", "ceramic", bevel=0.004, seg=3, cutters=cuts)
    strip("Head_VentGlow_%s" % sn, (0.205, s * (HY - 0.004), 0.500), (0.180, 0.002, 0.120), bevel=0)
    strip("Head_Conduit_%s" % sn, (-0.010, s * (PY + 0.0005), 0.3925), (0.420, 0.003, 0.008))
    brand(sn, s, PY, [("Bastion_Text", "BASTION T-3", 0.0300, -0.070, 0.5750), ("JaKingStudios_Text", "JaKing Studios", 0.0180, -0.110, 0.4130)])
    crown(sn, s, PY, -0.255, 0.4900, sc=0.016)
plate_bolts("Fasteners_PlateBolts", [PLT], PY, inset=0.022, r=0.006)
mk("Head_Liner", ring((RC[0], 0, RC[1]), 0.052, 0.050, 0.300, "Y", 48), "05", "graphite", bevel=0)
reactor(RC, 0.052, 0.130, PY)
# triple barrels
ff = bmesh.new()
for j, yy in enumerate((-0.095, 0.0, 0.095)):
    mk("Barrel_Tube_%d" % j, cyl((0.690, yy, ZB), 0.028, 0.700, "X", 24), "04", "graphite", bevel=0.002)
    mk("Barrel_Shroud_%d" % j, ring((0.540, yy, ZB), 0.046, 0.029, 0.360, "X", 8), "02", "ceramic", bevel=0.003, seg=3,
       cutters=[box((0.420 + i * 0.060, yy, ZB + 0.040), (0.034, 0.030, 0.040)) for i in range(5)])
    strip("Barrel_Glow_%d" % j, (0.540, yy, ZB + 0.031), (0.300, 0.020, 0.004), key="core", bevel=0)
    for i in range(3):
        mk("Barrel_Coil_%d_%d" % (j, i), ring((0.790 + i * 0.080, yy, ZB), 0.040, 0.029, 0.022, "X", 8), "04", "alu", bevel=0.002)
        mk("Barrel_CoilGlow_%d_%d" % (j, i), ring((0.804 + i * 0.080, yy, ZB), 0.034, 0.029, 0.004, "X", 32), "05", "cyan", bevel=0)
    mk("Barrel_Muzzle_%d" % j, ring((1.040, yy, ZB), 0.042, 0.020, 0.030, "X", 8), "04", "graphite", bevel=0.003)
    mk("Barrel_BoreGlow_%d" % j, cyl((1.050, yy, ZB), 0.019, 0.004, "X", 24), "05", "core", bevel=0)
    for i in range(6):
        box((0.362 + i * 0.012, yy, ZB - 0.052), (0.005, 0.070, 0.022), bm=ff)
mk("Barrel_CoolingFins", ff, "07", "alu", bevel=0.0008, seg=1)
mk("Barrel_Mantlet", prism([(0.330, 0.405), (0.330, 0.560), (0.375, 0.545), (0.375, 0.420)], -0.155, 0.155), "01", "graphite", bevel=0.004)
# sensors
mk("Sensor_Pod", prism([(-0.060, 0.625), (0.110, 0.625), (0.125, 0.690), (0.090, 0.715), (-0.050, 0.715)], -0.060, 0.060), "06", "graphite", bevel=0.004,
   cutters=[box((0.125, 0, 0.672), (0.040, 0.080, 0.050))])
mk("Sensor_Lens", box((0.106, 0, 0.672), (0.004, 0.080, 0.050)), "05", "core", bevel=0)
mk("Sensor_Hood", prism([(-0.040, 0.715), (0.095, 0.715), (0.130, 0.730), (-0.030, 0.730)], -0.066, 0.066), "02", "ceramic", bevel=0.003)
mk("Sensor_Antenna", cyl((-0.200, 0.090, 0.720), 0.006, 0.200, "Z", 8), "06", "alu", bevel=0.001)
strip("Sensor_AntennaTip", (-0.200, 0.090, 0.826), (0.012, 0.012, 0.012))
fb = bmesh.new()
for i in range(8):
    box((-0.150 - i * 0.022, 0, 0.640), (0.007, 0.220, 0.036), bm=fb)
mk("CoolingFins_Head", fb, "07", "alu", bevel=0.001, seg=1)
holo_display((0.030, 0.200, 0.840), w=0.260, h=0.162)
muzzle_fx(1.060, ZB, r=0.110, count=520)
finalize()

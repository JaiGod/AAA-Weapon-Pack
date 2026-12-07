"""ZENITH OC-1 orbital strike cannon satellite - JaKing Studios Pulsar line."""
import os
CFG = dict(here=os.path.dirname(os.path.abspath(__file__)), slug="zenith-oc1", name="Zenith_OC1", file="ZENITH_OC1_OrbitalCannon",
           title="ZENITH OC-1", ammo="03", reserve="/03", sub="ORBITAL LANCE  //  JAKING STUDIOS")
exec(open(os.path.join(CFG["here"], "jk_kit.py")).read())
R = 0.16; FY = R * cos(pi / 8); RC = (0.0, 0.0)
mk("Bus_Drum", cyl((0, 0, 0), R, 0.300, "X", 8), "02", "ceramic", bevel=0.005, seg=3, cutters=[cyl((0, 0, 0), 0.052, 0.5, "Y", 48)])
for i, xx in enumerate((-0.160, 0.160)):
    mk("Bus_Collar_%d" % i, cyl((xx, 0, 0), R * 0.90, 0.024, "X", 8), "01", "graphite", bevel=0.004)
    mk("Bus_CollarGlow_%d" % i, ring((xx * 0.935, 0, 0), R * 1.012, R * 0.93, 0.006, "X", 8), "05", "cyan", bevel=0)
mk("Bus_Liner", ring((0, 0, 0), 0.052, 0.050, 0.292, "Y", 48), "05", "graphite", bevel=0)
reactor(RC, 0.052, 0.125, FY)
# cannon
mk("Cannon_Barrel", cyl((0.560, 0, 0), 0.045, 0.790, "X", 32), "04", "graphite", bevel=0.003)
mk("Cannon_Breech", cyl((0.215, 0, 0), 0.110, 0.090, "X", 8, r2=0.070), "02", "ceramic", bevel=0.004, seg=3)
for i in range(6):
    xx = 0.330 + i * 0.100
    mk("Cannon_FocusRing_%d" % i, ring((xx, 0, 0), 0.078 - i * 0.004, 0.046, 0.022, "X", 8), "04", "alu", bevel=0.002)
    mk("Cannon_FocusGlow_%d" % i, ring((xx + 0.014, 0, 0), 0.066 - i * 0.004, 0.046, 0.004, "X", 32), "05", "cyan", bevel=0)
for k in range(3):
    a = pi / 2 + 2 * pi * k / 3
    rot = Matrix.Rotation(a - pi / 2, 4, 'X')
    mk("Cannon_Rail_%d" % k, box((0.620, -0.092 * sin(a - pi / 2), 0.092 * cos(a - pi / 2)), (0.720, 0.022, 0.030), rot=rot), "04", "graphite", bevel=0.003)
    mk("Cannon_RailGlow_%d" % k, box((0.620, -0.074 * sin(a - pi / 2), 0.074 * cos(a - pi / 2)), (0.660, 0.008, 0.004), rot=rot), "05", "cyan", bevel=0)
mk("Cannon_MuzzleRing", ring((0.975, 0, 0), 0.110, 0.050, 0.040, "X", 8), "02", "ceramic", bevel=0.004, seg=3)
mk("Cannon_MuzzleLens", ring((0.998, 0, 0), 0.090, 0.050, 0.004, "X", 48), "05", "cyan", bevel=0)
mk("Cannon_BoreGlow", cyl((0.958, 0, 0), 0.044, 0.004, "X", 32), "05", "core", bevel=0)
# propulsion + comms
mk("Thruster_Bell", cyl((-0.250, 0, 0), 0.120, 0.150, "X", 32, r2=0.060), "04", "graphite", bevel=0.003, cutters=[cyl((-0.262, 0, 0), 0.108, 0.150, "X", 32, r2=0.044)])
mk("Thruster_Glow", cyl((-0.200, 0, 0), 0.050, 0.004, "X", 32), "05", "core", bevel=0)
mk("Comms_Mast", cyl((-0.060, 0.0, 0.205), 0.010, 0.120, "Z", 12), "06", "alu", bevel=0.001)
mk("Comms_Dish", cyl((-0.060, 0.0, 0.285), 0.020, 0.050, "Z", 32, r2=0.085), "06", "ceramic", bevel=0.002, cutters=[cyl((-0.060, 0.0, 0.297), 0.012, 0.050, "Z", 32, r2=0.080)])
mk("Comms_Feed", cyl((-0.060, 0.0, 0.318), 0.005, 0.040, "Z", 8), "05", "cyan", bevel=0)
rc = bmesh.new()
for sx in (-0.110, 0.110):
    for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
        box((sx, FY * 1.02 * cos(a) * 1.06, FY * 1.02 * sin(a) * 1.06), (0.040, 0.036, 0.036), rot=Matrix.Rotation(a, 4, 'X'), bm=rc)
mk("RCS_Thrusters", rc, "09", "alu", bevel=0.002)
# four solar wings
for k, (ay, az) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
    d = Vector((0, ay, az)); rot = Matrix.Rotation(pi / 2 if az else 0, 4, 'X')
    mk("Solar_Boom_%d" % k, box(d * 0.215, (0.030, 0.150, 0.030) if ay else (0.030, 0.030, 0.150)), "03", "alu", bevel=0.003)
    pn = mk("Solar_Panel_%d" % k, box(d * 0.570, (0.360, 0.560, 0.014), rot=rot), "03", "graphite", bevel=0.003)
    fr = mk("Solar_Frame_%d" % k, box(d * 0.570, (0.380, 0.580, 0.008), rot=rot), "02", "ceramic", bevel=0.002)
    gb = bmesh.new()
    for i in range(5):
        box(d * (0.570 - 0.224 + i * 0.112), (0.340, 0.006, 0.0165), rot=rot, bm=gb)
    for j in range(3):
        box(d * 0.570 + Vector((-0.110 + j * 0.110, 0, 0)), (0.006, 0.540, 0.0165), rot=rot, bm=gb)
    mk("Solar_CellGrid_%d" % k, gb, "05", "cyan", bevel=0)
brand("L", 1, FY, [("Zenith_Text", "ZENITH OC-1", 0.0260, 0.0, -0.092), ("JaKingStudios_Text", "JaKing Studios", 0.0170, 0.0, 0.094)])
crown("L", 1, FY, 0.115, 0.0, sc=0.014)
holo_display((0.330, 0.150, 0.270), w=0.220, h=0.138)
muzzle_fx(1.005, 0.0, r=0.045, count=420)
finalize()


# JK-M6 "Tempest" six-barrel rotary minigun - Jaking Armory
from wlib import *

def flower(nb, Rb, rl, hub, phase=90, n=192):
    pts = []
    for i in range(n):
        th = 2 * pi * i / n
        r = hub
        for k in range(nb):
            d = th - (2 * pi * k / nb + radians(phase))
            s = Rb * sin(d)
            if abs(s) <= rl and cos(d) > 0:
                r = max(r, Rb * cos(d) + math.sqrt(rl * rl - s * s))
        pts.append((r * cos(th), r * sin(th)))
    return pts

def catmull(P, n=200):
    P = [Vector(p) for p in P]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n // (len(P) - 3)):
            t = k / (n // (len(P) - 3))
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out

def resample(pts, step):
    res = [pts[0]]; acc = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        while acc + seg >= step:
            t = (step - acc) / seg
            a = a + (b - a) * t
            res.append(a.copy()); seg = (b - a).length; acc = 0.0
        acc += seg
    return res

def build(M):
    root = begin_weapon("M6_Tempest")
    G = M['gunmetal']; D = M['dark']; R = M['rubber']; ST = M['steel']
    barrel_m = pbr('M_M6_Barrels', (0.045, 0.045, 0.048), 0.95, 0.36, wear=0.35, heat=('X', 0.52, 0.78), brushed=0.05, aniso=0.3, seed=41)
    od = pbr('M_OD_Paint', (0.045, 0.055, 0.025), 0.15, 0.55, wear=0.6, bare=(0.55, 0.55, 0.56), bare_metal=1.0, scratch=0.45, dirt=0.6, seed=42)
    led = emit_mat('M_LED_Green', (0.1, 1.0, 0.2), 25)
    red = emit_mat('M_Button_Red', (1.0, 0.04, 0.02), 3.0)
    Rb = 0.032

    # ---------------- rotor housing
    flutes = []
    for k in range(14):
        a = 360 * k / 14
        flutes.append(('box', (0.13, 0.0075, 0.010), (0.095, 0.0705 * cos(radians(a)), 0.0705 * sin(radians(a))), (a - 90, 0, 0)))
    for x in (0.012, 0.178):
        flutes.append(('cyl', 0.075, 0.004, (x, 0, 0), 'X', 48))
    lathe("Rotor_Housing", [(-0.032, 0.0001), (-0.032, 0.058), (-0.026, 0.066), (-0.018, 0.070), (0.185, 0.070), (0.200, 0.064), (0.212, 0.052), (0.215, 0.0001)],
          segs=48, mat=G, bevel=0.0012, cut=cutters("flute_cut", flutes))
    lathe("Rotor_Ring_Front", [(0.180, 0.0705), (0.180, 0.0722), (0.188, 0.0722), (0.188, 0.0705)], segs=48, closed=True, mat=D, bevel=0.0004)
    lathe("Rotor_Ring_Rear", [(0.005, 0.0705), (0.005, 0.0722), (0.019, 0.0722), (0.019, 0.0705)], segs=48, closed=True, mat=D, bevel=0.0004)
    text("Mark_Housing", "JK-M6 TEMPEST", 0.0085, (-0.06, -0.0505, 0.022), mat=M['engrave'])
    text("Mark_Housing2", "7.62x51mm  SN JK06-00134", 0.0045, (-0.06, -0.0505, 0.008), mat=M['engrave'])

    # ---------------- rotor drum + barrel cluster
    group('barrels')
    lathe("Bolt_Rotor", [(0.212, 0.0001), (0.212, 0.050), (0.216, 0.053), (0.250, 0.053), (0.256, 0.046), (0.262, 0.024), (0.262, 0.0001)], segs=36, mat=ST, bevel=0.0008)
    lathe("Spindle", [(0.255, 0.0001), (0.255, 0.012), (0.735, 0.012), (0.740, 0.009), (0.740, 0.0001)], segs=24, mat=D, bevel=0.0004)
    bprof = [(0.205, 0.0039), (0.205, 0.0115), (0.255, 0.0115), (0.262, 0.0090), (0.758, 0.0086), (0.760, 0.0095), (0.780, 0.0095), (0.782, 0.0086), (0.782, 0.0039)]
    for k in range(6):
        a = radians(90 + 60 * k)
        lathe("Barrel_%d" % (k + 1), bprof, (0, Rb * cos(a), Rb * sin(a)), segs=24, closed=True, mat=barrel_m, bevel=0.0004)
    for x, th in ((0.420, 0.014), (0.690, 0.014), (0.745, 0.008)):
        prism("Barrel_Clamp_%d" % int(x * 1000), flower(6, Rb, 0.0145, 0.026), th, loc=(x, 0, 0), plane='YZ', mat=D, bevel=0.0009)
        for k in range(6):
            a = radians(60 * k)
            screw("Clamp_Bolt_%d_%d" % (int(x * 1000), k), (x + th / 2 + 0.0001, 0.019 * cos(a), 0.019 * sin(a)), axis='X', r=0.0022, mat=ST)
    group('body')

    # ---------------- top heat shield (perforated)
    items = []
    for i in range(9):
        x = 0.455 + i * 0.026
        for th in (65, 90, 115):
            items.append(('box', (0.017, 0.007, 0.02), (x, 0.052 * cos(radians(th)), 0.052 * sin(radians(th))), (th - 90, 0, 0)))
    lathe("Heat_Shield", [(0.435, 0.0505), (0.435, 0.0525), (0.680, 0.0525), (0.680, 0.0505)], arc=(35, 145), segs=24, closed=True, mat=G, bevel=0.0004, cut=cutters("hs_cut", items))
    for x in (0.440, 0.675):
        for th in (45, 135):
            cyl("HS_Standoff_%d_%d" % (int(x * 1000), th), 0.003, 0.012, (x, 0.040 * cos(radians(th)), 0.040 * sin(radians(th))), axis='Z', segs=12,
                rot=(th - 90, 0, 0), mat=ST, bevel=0.0002)

    # ---------------- rear receiver + spade grips
    prism("Rear_Receiver", fillet([(-0.135, -0.048, 0.008), (-0.030, -0.058, 0.004), (-0.030, 0.058, 0.004), (-0.100, 0.058, 0.01), (-0.135, 0.040, 0.008)], 0.006, 3),
          0.100, mat=G, bevel=0.002, segs=3)
    prism("Rear_Cover", fillet([(-0.142, -0.042), (-0.133, -0.044), (-0.133, 0.038), (-0.142, 0.034)], 0.004, 2), 0.086, mat=D, bevel=0.0015)
    for sy in (-1, 1):
        for sz in (-1, 1):
            screw("RC_Screw_%d_%d" % (sy, sz), (-0.1425, sy * 0.034, sz * 0.030 - 0.003), axis='-X', r=0.0026, mat=ST)
        pipe("Grip_Arm_Top_%d" % sy, [(-0.120, sy * 0.040, 0.040), (-0.165, sy * 0.060, 0.052), (-0.205, sy * 0.078, 0.058)], 0.0085, mat=G, bres=3)
        pipe("Grip_Arm_Bot_%d" % sy, [(-0.120, sy * 0.040, -0.036), (-0.165, sy * 0.060, -0.048), (-0.205, sy * 0.078, -0.056)], 0.0085, mat=G, bres=3)
        lathe("Spade_Grip_%d" % sy, [(-0.068, 0.0001), (-0.068, 0.0125), (-0.062, 0.0165), (0.062, 0.0165), (0.068, 0.0125), (0.068, 0.0001)],
              (-0.205, sy * 0.078, 0.001), axis='Z', segs=24, mat=R, bevel=0.001)
        for zz in (-0.04, -0.02, 0.0, 0.02, 0.04):
            lathe("Grip_Ring_%d_%d" % (sy, int(zz * 1000)), [(0, 0.0166), (0, 0.0174), (0.004, 0.0174), (0.004, 0.0166)], (-0.205, sy * 0.078, zz), axis='Z', segs=24, closed=True, mat=R, bevel=0.0003)
        cyl("Grip_Cap_T_%d" % sy, 0.0135, 0.008, (-0.205, sy * 0.078, 0.069), axis='Z', segs=24, mat=G, bevel=0.0012)
        cyl("Grip_Cap_B_%d" % sy, 0.0135, 0.008, (-0.205, sy * 0.078, -0.075), axis='Z', segs=24, mat=G, bevel=0.0012)
        lathe("Fire_Button_%d" % sy, [(0, 0.0065), (0.006, 0.0065), (0.0075, 0.0055), (0.0075, 0.0001)], (-0.205, sy * 0.0615, 0.052), axis='Y', segs=20,
              rot=(0, 0, 180 if sy > 0 else 0), mat=red, bevel=0, wn=False)
    box("Switch_Box", (0.040, 0.060, 0.034), (-0.160, 0, 0.010), mat=G, bevel=0.002)
    lathe("Arm_Switch", [(0, 0.004), (0.010, 0.0025), (0.016, 0.003), (0.0165, 0.0001)], (-0.165, -0.012, 0.027), axis='Z', segs=12, rot=(0, -25, 0), mat=M['chrome'], bevel=0, wn=False)
    cyl("Status_LED", 0.0028, 0.002, (-0.1815, 0.012, 0.016), axis='X', segs=16, rot=(0, 0, 180), mat=led, bevel=0, wn=False)
    cyl("Status_LED2", 0.0028, 0.002, (-0.1815, 0.0, 0.016), axis='X', segs=16, rot=(0, 0, 180), mat=red, bevel=0, wn=False)
    text("Mark_Switch", "ARM   SAFE", 0.0045, (-0.1805, 0.0, 0.002), rot=(90, 0, -90), mat=M['engrave'])

    # ---------------- drive motor (right side)
    MY, MZ = -0.074, 0.038
    lathe("Motor", [(-0.115, 0.0001), (-0.115, 0.024), (-0.110, 0.030), (0.050, 0.030), (0.055, 0.026), (0.060, 0.0001)], (0, MY, MZ), segs=36, mat=od, bevel=0.0008)
    for i in range(16):
        x = -0.098 + i * 0.0085
        lathe("Motor_Fin_%02d" % i, [(x, 0.029), (x, 0.0375), (x + 0.0028, 0.0375), (x + 0.0028, 0.029)], (0, MY, MZ), segs=36, closed=True, mat=od, bevel=0.0003)
    lathe("Motor_EndCap", [(-0.128, 0.0001), (-0.128, 0.018), (-0.115, 0.022), (-0.115, 0.0001)], (0, MY, MZ), segs=32, mat=G, bevel=0.0006)
    lathe("Motor_Connector", [(-0.145, 0.0001), (-0.145, 0.009), (-0.128, 0.009), (-0.128, 0.0001)], (0, MY, MZ + 0.002), segs=20, mat=ST, bevel=0.0005)
    box("Gearbox", (0.060, 0.034, 0.050), (0.075, -0.058, 0.035), mat=G, bevel=0.002)
    for i in range(4):
        screw("GB_Screw_%d" % i, (0.055 + (i % 2) * 0.04, -0.0752, 0.018 + (i // 2) * 0.034), axis='-Y', r=0.0024, mat=ST)
    pipe("Power_Cable", [(-0.145, MY, MZ + 0.002), (-0.165, MY - 0.004, 0.030), (-0.172, -0.035, 0.020), (-0.162, -0.030, 0.010)], 0.0055, mat=R, bres=3)
    pipe("Power_Cable2", [(-0.165, 0.030, 0.000), (-0.150, 0.045, -0.040), (-0.090, 0.065, -0.075), (-0.040, 0.120, -0.120)], 0.005, mat=R, bres=3)

    # ---------------- feeder / delinker (left side)
    box("Feeder_Body", (0.150, 0.042, 0.070), (0.045, 0.072, 0.000), mat=G, bevel=0.0025)
    box("Feeder_Cover", (0.130, 0.006, 0.058), (0.045, 0.0955, 0.004), mat=D, bevel=0.0015)
    for i in range(6):
        screw("FC_Screw_%d" % i, (-0.012 + (i % 3) * 0.057, 0.0988, -0.020 + (i // 3) * 0.048), axis='Y', r=0.0022, mat=ST)
    lathe("Feed_Sprocket", [(0, 0.0001), (0, 0.020), (0.005, 0.020), (0.005, 0.0001)], (0.095, 0.0985, 0.008), axis='Y', segs=12, phase=15, mat=ST, bevel=0.0005)
    lathe("Feed_Sprocket_Hub", [(0, 0.0001), (0, 0.008), (0.009, 0.008), (0.009, 0.0001)], (0.095, 0.0985, 0.008), axis='Y', segs=20, mat=M['chrome'], bevel=0.0004)
    prism("Chute_Adapter", fillet([(-0.04, 0.0), (0.04, 0.0), (0.03, -0.035), (-0.03, -0.035)], 0.004, 2), 0.040, loc=(0.035, 0.088, -0.035), mat=G, bevel=0.0015)
    text("Mark_Feeder", "FEED  >>>  7.62 LINKED", 0.0045, (0.040, 0.0989, 0.026), rot=(90, 0, 180), mat=M['engrave'])

    # ---------------- belt of 7.62x51 linked rounds
    group('belt')
    path = catmull([(0.035, 0.088, -0.068), (0.036, 0.095, -0.10), (0.034, 0.112, -0.138), (0.030, 0.140, -0.150), (0.022, 0.168, -0.138), (0.012, 0.185, -0.118), (0.006, 0.190, -0.150)], 400)
    pts = resample(path, 0.0128)
    for i, p in enumerate(pts[:-1]):
        cartridge("Round_%02d" % i, (p.x - 0.036, p.y, p.z), axis='X', case_r=0.0059, case_l=0.051, bullet_l=0.020, neck_r=0.0039,
                  mat_brass=M['brass'], mat_tip=M['bullet'], segs=14)
        tube("Link_%02d" % i, 0.0072, 0.0060, 0.011, (p.x - 0.022, p.y, p.z), segs=14, mat=D, bevel=0, wn=False)
    group('body')

    # ---------------- ammo can (olive drab)
    AX, AY, AZ = 0.00, 0.205, -0.215
    box("Ammo_Can", (0.17, 0.10, 0.15), (AX, AY, AZ), mat=od, bevel=0.003, segs=3)
    lid_cut = cutters("lid_cut", [('box', (0.06, 0.06, 0.03), (AX + 0.012, AY - 0.012, AZ + 0.08), (0, 0, 0))])
    box("Ammo_Can_Lid", (0.176, 0.106, 0.018), (AX, AY, AZ + 0.082), mat=od, bevel=0.003, segs=3, cut=lid_cut)
    for i in range(3):
        box("Can_Rib_%d" % i, (0.006, 0.002, 0.11), (AX - 0.05 + i * 0.05, AY - 0.051, AZ - 0.01), mat=od, bevel=0.0008)
    pipe("Can_Handle", [(AX - 0.04, AY + 0.04, AZ + 0.092), (AX - 0.02, AY + 0.04, AZ + 0.103), (AX + 0.02, AY + 0.04, AZ + 0.103), (AX + 0.04, AY + 0.04, AZ + 0.092)], 0.004, mat=D, bres=2)
    box("Can_Latch", (0.030, 0.012, 0.050), (AX + 0.088, AY, AZ + 0.06), mat=od, bevel=0.0015)
    text("Stencil_Can", "CTG 7.62MM  M80 BALL\n1600 RDS LINKED  M13\nLOT JKA-26-0451", 0.0095, (AX, AY - 0.0505, AZ + 0.025), mat=pbr('M_Stencil_Yellow', (0.55, 0.42, 0.06), 0.0, 0.6, wear=0.4, bare_metal=0.0, bare=(0.04, 0.05, 0.02), seed=43))
    pipe("Can_Bracket", [(AX - 0.06, AY - 0.045, AZ + 0.06), (AX - 0.06, 0.12, AZ + 0.12), (AX - 0.06, 0.085, -0.035)], 0.006, mat=G, bres=2)
    pipe("Can_Bracket2", [(AX + 0.06, AY - 0.045, AZ + 0.06), (AX + 0.075, 0.12, AZ + 0.12), (AX + 0.08, 0.085, -0.035)], 0.006, mat=G, bres=2)

    # ---------------- pintle mount + top rail + carry handle
    prism("Mount_Cradle", fillet([(-0.06, -0.055), (0.12, -0.055), (0.10, -0.085), (-0.04, -0.085)], 0.006, 3), 0.070, mat=G, bevel=0.002)
    lathe("Pintle", [(-0.085, 0.0001), (-0.085, 0.016), (-0.095, 0.018), (-0.105, 0.018), (-0.105, 0.012), (-0.175, 0.012), (-0.18, 0.009), (-0.18, 0.0001)],
          (0.030, 0, 0), axis='Z', segs=32, mat=ST, bevel=0.0006)
    cyl("Pintle_Pin", 0.0045, 0.08, (0.030, -0.04, -0.15), axis='Y', segs=16, mat=M['chrome'], bevel=0.0004)
    picatinny("Rail_Top", 0.200, (-0.040, 0, 0.0695), G)
    pipe("Carry_Handle", [(-0.02, 0, 0.078), (0.01, 0, 0.115), (0.12, 0, 0.115), (0.15, 0, 0.078)], 0.008, mat=G, bres=3, smooth=True)
    lathe("Carry_Grip", [(0.02, 0.0001), (0.02, 0.0115), (0.11, 0.0115), (0.11, 0.0001)], (0, 0, 0.1155), segs=24, mat=R, bevel=0.001)
    return root

# t_sentry.py - "S-7 SENTINEL" Engineer sentry gun (Outbreak Zero TD)
# Real-world M2-style heavy MG on a tripod in a sandbagged pad, with a Genesis sci-fi sensor/power package.
from math import atan2, degrees
from wlib import *
from t_common import *

THEME = "cool"


def tower_mats(M):
    M['od'] = pbr('M_Paint_OliveDrab', (0.055, 0.062, 0.035), 0.0, 0.55, wear=0.55, bare=(0.35, 0.35, 0.36), bare_metal=1.0, bare_rough=0.35, scratch=0.45, dirt=0.6, micro=0.4, seed=21)
    M['white'] = pbr('M_Genesis_White', (0.62, 0.63, 0.64), 0.0, 0.32, wear=0.2, bare=(0.3, 0.3, 0.32), scratch=0.2, dirt=0.35, coat=0.4, seed=23)
    M['cyan'] = pbr('M_Glow_Cyan', (0.02, 0.2, 0.25), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(0.1, 0.85, 1.0), estr=18.0, seed=24)
    M['red'] = pbr('M_Glow_Red', (0.2, 0.01, 0.01), 0.0, 0.25, wear=0.0, scratch=0.0, dirt=0.0, emission=(1.0, 0.08, 0.05), estr=14.0, seed=25)
    M['amber'] = pbr('M_Glow_Amber', (0.25, 0.12, 0.02), 0.0, 0.25, wear=0.0, scratch=0.0, dirt=0.0, emission=(1.0, 0.55, 0.12), estr=12.0, seed=26)
    M['lens'] = glass_mat('M_Lens_Coated', (0.25, 0.6, 0.7), 0.03, 1.6)
    M['cable'] = pbr('M_Cable_Rubber', (0.015, 0.015, 0.016), 0.0, 0.6, wear=0.05, bare=(0.05, 0.05, 0.05), bare_metal=0.0, scratch=0.05, dirt=0.3, seed=27)
    env_mats(M)
    return M


def build(M):
    tower_mats(M)
    begin_weapon("sentry")
    B = 0.004
    pad(M)
    sandbags(M, r=1.22, a0=-80, a1=80, layers=3, n=9)
    brass(M, n=40, center=(0.05, 0.5), spread=0.3)

    # ---------------- tripod
    group("tripod")
    cyl("HubLower", 0.075, 0.22, (0, 0, 0.42), axis='Z', segs=40, mat=M['gunmetal'], bevel=B)
    lathe("HubCollar", [(0, 0.09), (0.03, 0.095), (0.06, 0.09)], (0, 0, 0.62), axis='Z', segs=48, mat=M['brushed'], bevel=0.002)
    for i in range(3):
        a = radians(90 + i * 120)
        foot = Vector((cos(a) * 0.78, sin(a) * 0.78, 0.03))
        top = Vector((cos(a) * 0.09, sin(a) * 0.09, 0.56))
        mid = top.lerp(foot, 0.55)
        pipe("Leg%d" % i, [top, mid], 0.03, smooth=False, mat=M['od'])
        pipe("LegLow%d" % i, [mid, foot], 0.022, smooth=False, mat=M['steel'])
        cyl("LegClamp%d" % i, 0.038, 0.06, (mid.x, mid.y, mid.z - 0.03), axis='Z', segs=24, mat=M['gunmetal'], bevel=0.002)
        cyl("ClampLever%d" % i, 0.008, 0.07, (mid.x, mid.y, mid.z), axis='X', segs=12, rot=(0, 0, degrees(a) + 90), mat=M['steel'])
        cyl("Foot%d" % i, 0.07, 0.03, (foot.x, foot.y, 0.0), axis='Z', segs=28, mat=M['rubber'], bevel=0.003)
        cyl("Knob%d" % i, 0.022, 0.05, (top.x * 1.6, top.y * 1.6, 0.46), axis='Z', segs=16, mat=M['rubber'], bevel=0.002)
    tube("TraverseArc", 0.36, 0.34, 0.012, (0, 0, 0.5), axis='Z', segs=64, mat=M['steel'], bevel=0.001)
    for i in range(36):
        a = radians(i * 10)
        box("ArcTick%d" % i, (0.012, 0.002, 0.004), (cos(a) * 0.35, sin(a) * 0.35, 0.514), rot=(0, 0, i * 10), mat=M['engrave'], bevel=0)

    # ---------------- ammo can + belt
    group("ammo")
    box("AmmoCan", (0.30, 0.16, 0.20), (-0.02, -0.30, 0.58), rot=(0, 0, 8), mat=M['od'], bevel=B)
    box("AmmoLid", (0.31, 0.17, 0.03), (-0.02, -0.30, 0.69), rot=(0, 0, 8), mat=M['od'], bevel=0.003)
    box("AmmoLatch", (0.06, 0.02, 0.06), (-0.02, -0.39, 0.66), rot=(0, 0, 8), mat=M['steel'], bevel=0.002)
    text("AmmoStencil", "CTG 7.62MM  LINKED  M13", 0.018, (-0.02, -0.386, 0.57), rot=(90, 0, 8), mat=M['engrave'])
    text("AmmoStencil2", "LOT OZ-1027", 0.014, (-0.02, -0.386, 0.54), rot=(90, 0, 8), mat=M['engrave'])
    # belt arcs from the can over the yoke into the feed tray (quadratic bezier in YZ)
    P0, P1, P2 = Vector((-0.04, -0.27, 0.71)), Vector((-0.05, -0.30, 1.20)), Vector((-0.05, -0.095, 1.05))
    N = 22
    for k in range(N):
        t = k / (N - 1)
        p = P0 * (1 - t) ** 2 + P1 * 2 * t * (1 - t) + P2 * t * t
        d = (P1 - P0) * 2 * (1 - t) + (P2 - P1) * 2 * t
        tilt = degrees(atan2(d.z, d.y))
        lathe("Round%02d" % k, [(0, 0.0001), (0, 0.006), (0.051, 0.0055), (0.051, 0.0043), (0.066, 0.004), (0.073, 0.0004), (0.073, 0.0001)],
              (p.x - 0.036, p.y, p.z), axis='X', segs=12, mat=M['brass'], bevel=0, wn=False)
        box("Link%02d" % k, (0.03, 0.013, 0.004), (p.x, p.y, p.z - 0.006), rot=(tilt, 0, 0), mat=M['dark'], bevel=0)

    # ---------------- yaw bearing + yoke
    group("turret")
    tube("YawRing", 0.16, 0.10, 0.05, (0, 0, 0.66), axis='Z', segs=56, mat=M['brushed'], bevel=0.002)
    for i in range(12):
        a = radians(i * 30)
        screw("RingBolt%d" % i, (cos(a) * 0.135, sin(a) * 0.135, 0.712), axis='Z', r=0.006, mat=M['steel'])
    cyl("YawPlate", 0.17, 0.03, (0, 0, 0.71), axis='Z', segs=56, mat=M['gunmetal'], bevel=0.003)
    for sx in (-1, 1):
        s = "L" if sx < 0 else "R"
        prism("YokeArm" + s, [(-0.13, 0.0), (0.13, 0.0), (0.09, 0.26), (-0.09, 0.26)], 0.03,
              (0, sx * 0.16, 0.74), plane='XZ', mat=M['od'], bevel=0.003,
              cut=cutters("YokeHole" + s, [('cyl', 0.03, 0.06, (0, sx * 0.16, 0.85), 'Y', 28)]))
        cyl("Trunnion" + s, 0.045, 0.05, (0, sx * 0.14 - 0.025, 0.95), axis='Y', segs=32, mat=M['brushed'], bevel=0.002)
    cyl("ElevMotor", 0.06, 0.12, (-0.05, 0.19, 0.95), axis='Y', segs=32, mat=M['white'], bevel=0.003)
    tube("ElevMotorGlow", 0.062, 0.055, 0.008, (-0.05, 0.25, 0.95), axis='Y', segs=32, mat=M['cyan'], bevel=0)

    # ---------------- receiver, spade grips, armour shield
    group("gun")
    box("Receiver", (0.52, 0.17, 0.16), (0.02, 0, 0.98), mat=M['gunmetal'], bevel=B)
    for i in range(6):
        screw("RecvRivet%d" % i, (-0.2 + i * 0.08, -0.0855, 1.04), axis='-Y', r=0.0045, mat=M['steel'])
        screw("RecvRivetR%d" % i, (-0.2 + i * 0.08, 0.0855, 1.04), axis='Y', r=0.0045, mat=M['steel'])
    box("FeedCover", (0.26, 0.16, 0.05), (-0.05, 0, 1.085), mat=M['gunmetal'], bevel=0.003)
    box("FeedCoverLatch", (0.03, 0.06, 0.02), (-0.19, 0, 1.1), mat=M['steel'], bevel=0.002)
    box("FeedTray", (0.08, 0.04, 0.03), (-0.05, -0.1, 1.045), mat=M['steel'], bevel=0.002)
    box("Backplate", (0.04, 0.16, 0.15), (-0.27, 0, 0.98), mat=M['dark'], bevel=0.003)
    for sy in (-1, 1):
        pipe("SpadeArm%d" % sy, [(-0.28, sy * 0.05, 0.98), (-0.33, sy * 0.07, 0.98), (-0.36, sy * 0.09, 0.99)], 0.01, mat=M['dark'])
        cyl("Spade%d" % sy, 0.018, 0.1, (-0.36, sy * 0.09, 0.94), axis='Z', segs=16, mat=M['rubber'], bevel=0.003)
    box("Trigger", (0.02, 0.06, 0.03), (-0.31, 0, 0.98), mat=M['steel'], bevel=0.002)
    picatinny("TopRail", 0.26, (-0.15, 0, 1.11), M['dark'])
    box("HoloBody", (0.1, 0.06, 0.05), (-0.06, 0, 1.145), mat=M['white'], bevel=0.004)
    box("HoloHood", (0.012, 0.06, 0.07), (-0.015, 0, 1.165), mat=M['white'], bevel=0.003)
    box("HoloGlass", (0.004, 0.05, 0.05), (-0.015, 0, 1.17), mat=M['lens'], bevel=0)
    box("HoloLED", (0.002, 0.008, 0.008), (-0.0125, 0, 1.17), mat=M['red'], bevel=0)
    prism("Shield", [(-0.3, -0.12), (0.3, -0.12), (0.34, 0.18), (0.24, 0.26), (-0.24, 0.26), (-0.34, 0.18)], 0.018,
          (0.28, 0, 1.0), plane='YZ', rot=(0, -10, 0), mat=M['od'], bevel=0.003)
    for k, (y, z) in enumerate(((-0.26, 0.92), (0.26, 0.92), (-0.2, 1.2), (0.2, 1.2))):
        screw("ShieldBolt%d" % k, (0.292 + (z - 1.0) * 0.17, y, z), axis='X', r=0.009, mat=M['steel'])
    text("ShieldNo", "07", 0.06, (0.295, 0.2, 1.08), rot=(90, 0, 90), mat=M['engrave'])
    cyl("Barrel", 0.019, 0.82, (0.28, 0, 0.99), axis='X', segs=24, mat=M['steel'], bevel=0.001)
    tube("Jacket", 0.044, 0.036, 0.42, (0.29, 0, 0.99), axis='X', segs=40, mat=M['gunmetal'], bevel=0,
         cut=cutters("JacketVents", [('cyl', 0.011, 0.12, (0.33 + i * 0.05, 0, 0.99), 'Y', 14) for i in range(7)] +
                     [('cyl', 0.011, 0.12, (0.355 + i * 0.05, 0, 0.99), 'Z', 14) for i in range(6)]))
    tube("JacketCollar", 0.05, 0.03, 0.03, (0.29, 0, 0.99), axis='X', segs=40, mat=M['steel'], bevel=0.002)
    pipe("CarryHandle", [(0.4, 0, 1.03), (0.43, 0, 1.11), (0.55, 0, 1.11), (0.58, 0, 1.03)], 0.009, mat=M['dark'])
    tube("MuzzleBrake", 0.034, 0.012, 0.12, (1.04, 0, 0.99), axis='X', segs=32, mat=M['dark'], bevel=0,
         cut=cutters("BrakePorts", [('box', (0.022, 0.1, 0.044), (1.07 + i * 0.03, 0, 0.99)) for i in range(3)]))
    tube("BarrelHeat", 0.0205, 0.016, 0.04, (0.99, 0, 0.99), axis='X', segs=20, mat=M['amber'], bevel=0)

    # ---------------- Genesis sensor head (sci-fi)
    group("sensor")
    lathe("SensorPod", [(0, 0.0), (0.005, 0.055), (0.12, 0.065), (0.17, 0.05), (0.18, 0.0)], (-0.05, 0.13, 1.2), axis='X', segs=40, mat=M['white'], bevel=0.002)
    cyl("SensorLens", 0.034, 0.012, (0.125, 0.13, 1.2), axis='X', segs=32, mat=M['lens'], bevel=0)
    tube("SensorRing", 0.042, 0.035, 0.008, (0.122, 0.13, 1.2), axis='X', segs=32, mat=M['cyan'], bevel=0)
    for k in range(5):
        box("PodLED%d" % k, (0.012, 0.004, 0.006), (-0.02 + k * 0.022, 0.13 + 0.064, 1.2), mat=M['cyan'], bevel=0)
    box("Lidar", (0.06, 0.09, 0.03), (0.0, 0.13, 1.275), mat=M['dark'], bevel=0.002)
    box("LidarStrip", (0.004, 0.07, 0.008), (0.031, 0.13, 1.275), mat=M['red'], bevel=0)
    box("SensorMount", (0.05, 0.13, 0.04), (0.0, 0.07, 1.14), mat=M['gunmetal'], bevel=0.002)
    pipe("Antenna", [(-0.2, 0.06, 1.12), (-0.21, 0.07, 1.45)], 0.004, mat=M['dark'])
    cyl("AntennaBase", 0.014, 0.03, (-0.2, 0.06, 1.1), axis='Z', segs=16, mat=M['rubber'], bevel=0.002)
    cyl("AntennaTip", 0.008, 0.012, (-0.21, 0.07, 1.45), axis='Z', segs=12, mat=M['red'], bevel=0)
    box("PowerCell", (0.14, 0.10, 0.22), (-0.30, 0.24, 0.58), rot=(0, 0, -15), mat=M['white'], bevel=B)
    box("CellCap", (0.15, 0.11, 0.03), (-0.30, 0.24, 0.705), rot=(0, 0, -15), mat=M['gunmetal'], bevel=0.003)
    box("CellWindow", (0.004, 0.05, 0.13), (-0.229, 0.26, 0.58), rot=(0, 0, -15), mat=M['dark'], bevel=0)
    for k in range(5):
        box("CellBar%d" % k, (0.005, 0.036, 0.016), (-0.226, 0.26, 0.53 + k * 0.024), rot=(0, 0, -15),
            mat=M['cyan'] if k < 4 else M['dark'], bevel=0)
    text("CellLabel", "GENESIS  S-7", 0.016, (-0.33, 0.185, 0.66), rot=(90, 0, -15), mat=M['engrave'])
    pipe("CableA", [(-0.26, 0.17, 0.72), (-0.2, 0.1, 0.78), (-0.12, 0.06, 0.88), (-0.1, 0.12, 1.1), (-0.04, 0.13, 1.18)], 0.009, mat=M['cable'])
    pipe("CableB", [(-0.33, 0.2, 0.72), (-0.18, 0.2, 0.75), (-0.06, 0.2, 0.9)], 0.007, mat=M['cable'])
    text("Serial", "S-7 SENTINEL  //  OZ ENGINEERING", 0.016, (0.02, -0.0856, 0.96), rot=(90, 0, 0), mat=M['engrave'])
    leds(M, "RecvLED", (-0.2, -0.087, 1.0), 3, 0.025, axis='X', size=0.007)

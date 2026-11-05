# t_common.py - shared field-emplacement dressing for Outbreak Zero towers
# Concrete pad, sandbag walls, spent brass, hazard paint, status LEDs.
import random
from wlib import *
from math import degrees


def env_mats(M):
    if 'concrete' in M:
        return M
    M['concrete'] = pbr('M_Concrete_Cast', (0.085, 0.083, 0.078), 0.0, 0.92, wear=0.35, bare=(0.13, 0.125, 0.12),
                        bare_metal=0.0, bare_rough=0.95, scratch=0.15, dirt=0.85, micro=0.9, macro=0.35, seed=31)
    M['bag'] = pbr('M_Sandbag_Burlap', (0.13, 0.1, 0.06), 0.0, 0.97, wear=0.2, bare=(0.17, 0.13, 0.08), bare_metal=0.0,
                   bare_rough=0.97, scratch=0.0, dirt=0.9, micro=1.0, macro=0.4, stipple=0.6, seed=32)
    M['hazard'] = pbr('M_Paint_Hazard', (0.55, 0.38, 0.02), 0.0, 0.55, wear=0.6, bare=(0.3, 0.3, 0.31), scratch=0.5,
                      dirt=0.7, seed=33)
    M['led_g'] = pbr('M_LED_Green', (0.01, 0.1, 0.02), 0.0, 0.3, wear=0.0, scratch=0.0, dirt=0.0,
                     emission=(0.2, 1.0, 0.35), estr=10.0, seed=34)
    M['casing'] = pbr('M_Brass_Spent', (0.62, 0.43, 0.17), 1.0, 0.38, wear=0.2, bare=(0.4, 0.3, 0.15), scratch=0.2,
                      dirt=0.6, seed=35)
    return M


def pad(M, r=1.1, h=0.07, segs=8):
    group("pad")
    cyl("Pad", r, h, (0, 0, -h), axis='Z', segs=segs, phase=22.5, mat=M['concrete'], bevel=0.012)
    # hazard edge stripes on the rim
    for i in range(segs):
        a = radians(22.5 + i * 360 / segs + 180 / segs)
        rr = r * cos(radians(180 / segs)) + 0.001
        box("Hazard%d" % i, (0.004, 0.18, 0.04), (cos(a) * rr, sin(a) * rr, -h / 2), rot=(0, 0, degrees(a)),
            mat=M['hazard'], bevel=0.001)


def sandbags(M, r=1.25, a0=-75, a1=75, layers=3, n=6, seed=7):
    group("sandbags")
    rnd = random.Random(seed)
    for L in range(layers):
        off = 0.5 if L % 2 else 0.0
        cnt = n - (L % 2)
        for i in range(cnt):
            t = (i + off + 0.5) / n
            a = radians(a0 + (a1 - a0) * t)
            sx = 2 * r * sin(radians((a1 - a0) / n / 2)) * 1.02
            z = 0.05 + L * 0.085
            box("Bag%d_%d" % (L, i), (sx * rnd.uniform(0.9, 0.98), 0.26 - L * 0.02, 0.11 * rnd.uniform(0.85, 1.05)),
                (cos(a) * r, sin(a) * r, z), rot=(rnd.uniform(-5, 5), rnd.uniform(-4, 4), degrees(a) + 90 + rnd.uniform(-6, 6)),
                mat=M['bag'], bevel=0.045, segs=4, angle=60, harden=False)
            # tie seam
            box("Seam%d_%d" % (L, i), (0.012, 0.25 - L * 0.02, 0.115), (cos(a) * r, sin(a) * r, z), rot=(0, 0, degrees(a) + 90 + 90),
                mat=M['bag'], bevel=0.004)


def brass(M, n=30, center=(0.1, 0.55), spread=0.35, seed=3, case_r=0.0059, case_l=0.051):
    group("brass")
    rnd = random.Random(seed)
    for i in range(n):
        x = center[0] + rnd.gauss(0, spread * 0.6)
        y = center[1] + rnd.gauss(0, spread * 0.5)
        if x * x + y * y > 1.0:
            continue
        lathe("Case%02d" % i, [(0, 0.0001), (0, case_r * 1.02), (0.0014, case_r * 1.02), (0.0016, case_r * 0.85),
                               (0.0026, case_r * 0.85), (0.003, case_r), (case_l * 0.78, case_r * 0.94),
                               (case_l * 0.86, case_r * 0.73), (case_l, case_r * 0.73)],
              (x, y, case_r), axis='X', segs=14, rot=(0, 0, rnd.uniform(0, 360)), mat=M['casing'], bevel=0, wn=False)


def leds(M, name, origin, n, step, axis='Y', size=0.008, mat=None):
    for i in range(n):
        o = list(origin)
        o['XYZ'.index(axis)] += i * step
        box("%s%d" % (name, i), (size, size, size), tuple(o), mat=mat or M['led_g'], bevel=0)


def tmats(M):
    """Shared tower palette: military paints, Genesis white, glows, glass, cable, copper, ceramic, wood, rust."""
    if 'od' in M and 'ceramic' in M:
        return M
    M['od'] = pbr('M_Paint_OliveDrab', (0.055, 0.062, 0.035), 0.0, 0.55, wear=0.55, bare=(0.35, 0.35, 0.36), bare_metal=1.0, bare_rough=0.35, scratch=0.45, dirt=0.6, micro=0.4, seed=21)
    M['tan'] = pbr('M_Paint_Desert', (0.24, 0.19, 0.12), 0.0, 0.6, wear=0.5, bare=(0.35, 0.35, 0.36), scratch=0.4, dirt=0.65, seed=22)
    M['white'] = pbr('M_Genesis_White', (0.62, 0.63, 0.64), 0.0, 0.32, wear=0.2, bare=(0.3, 0.3, 0.32), scratch=0.2, dirt=0.35, coat=0.4, seed=23)
    M['cyan'] = pbr('M_Glow_Cyan', (0.02, 0.2, 0.25), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(0.1, 0.85, 1.0), estr=18.0, seed=24)
    M['red'] = pbr('M_Glow_Red', (0.2, 0.01, 0.01), 0.0, 0.25, wear=0.0, scratch=0.0, dirt=0.0, emission=(1.0, 0.08, 0.05), estr=14.0, seed=25)
    M['amber'] = pbr('M_Glow_Amber', (0.25, 0.12, 0.02), 0.0, 0.25, wear=0.0, scratch=0.0, dirt=0.0, emission=(1.0, 0.55, 0.12), estr=12.0, seed=26)
    M['violet'] = pbr('M_Glow_Violet', (0.12, 0.02, 0.25), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(0.6, 0.2, 1.0), estr=22.0, seed=28)
    M['plasma'] = plasma_mat('M_Plasma')
    M['lens'] = glass_mat('M_Lens_Coated', (0.25, 0.6, 0.7), 0.03, 1.6)
    M['glass'] = glass_mat('M_Glass_Clear', (0.85, 0.92, 0.95), 0.02, 1.5)
    M['cable'] = pbr('M_Cable_Rubber', (0.015, 0.015, 0.016), 0.0, 0.6, wear=0.05, bare=(0.05, 0.05, 0.05), bare_metal=0.0, scratch=0.05, dirt=0.3, seed=27)
    M['ceramic'] = pbr('M_Ceramic_Insulator', (0.32, 0.12, 0.06), 0.0, 0.18, wear=0.05, scratch=0.05, dirt=0.4, coat=1.0, seed=29)
    M['wood'] = pbr('M_Wood_Weathered', (0.17, 0.11, 0.06), 0.0, 0.8, wear=0.3, bare=(0.24, 0.17, 0.1), bare_metal=0.0, bare_rough=0.85, scratch=0.3, dirt=0.7, micro=0.9, macro=0.5, seed=36)
    M['rust'] = pbr('M_Steel_Rusted', (0.16, 0.07, 0.03), 0.3, 0.85, wear=0.6, bare=(0.35, 0.33, 0.32), scratch=0.5, dirt=0.8, micro=0.8, macro=0.5, seed=37)
    M['stone'] = pbr('M_Stone_Temple', (0.2, 0.19, 0.16), 0.0, 0.9, wear=0.4, bare=(0.28, 0.27, 0.24), bare_metal=0.0, bare_rough=0.9, scratch=0.2, dirt=0.9, micro=1.0, macro=0.6, seed=38)
    M['glowgreen'] = pbr('M_Glow_Toxic', (0.05, 0.25, 0.02), 0.0, 0.2, wear=0.0, scratch=0.0, dirt=0.0, emission=(0.35, 1.0, 0.1), estr=16.0, seed=39)
    env_mats(M)
    return M


def sub(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Begin a rigid sub-assembly: parts created until end_sub() are built in this empty's local space
    (no boolean cutters inside - cutters live in world space)."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.2
    S["col"].objects.link(e)
    e.parent = S["root"]
    e.location = loc
    e.rotation_euler = [radians(a) for a in rot]
    prev = S["root"]
    S["root"] = e
    return prev


def end_sub(prev):
    S["root"] = prev


def parabola(r, depth, n=16):
    """dish profile (t along axis, radius): z = depth * (x/r)^2"""
    return [(depth * (i / n) ** 2, r * i / n) for i in range(n + 1)]


def beam(name, a, b, w, h, mat, bevel=0.01):
    """rectangular beam from point a to point b (w across, h up)"""
    import math
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    yaw = math.degrees(math.atan2(d.y, d.x))
    pitch = -math.degrees(math.atan2(d.z, (d.x * d.x + d.y * d.y) ** 0.5))
    return box(name, (L, w, h), (a + b) / 2, rot=(0, pitch, yaw), mat=mat, bevel=bevel)


def rock(name, r, loc, mat, seed=0, segs=20):
    """lumpy boulder: sphere lathe with seeded radial noise"""
    rnd = random.Random(seed)
    n = 12
    prof = []
    for i in range(n + 1):
        t = -r + 2 * r * i / n
        rr = max(0.0, r * r - t * t) ** 0.5
        if 0 < i < n:
            rr *= rnd.uniform(0.85, 1.12)
        prof.append((t, rr))
    return lathe(name, prof, loc, axis='Z', segs=segs, rot=(rnd.uniform(0, 40), rnd.uniform(0, 40), rnd.uniform(0, 360)), mat=mat, bevel=0)


# OX-1 "Zenith" orbital strike satellite - directed-energy laser cannon platform - Jaking Orbital
from wlib import *
from wlib import _node, _math, _maprange, _noise, _mixc, _mixf

def foil_mat():
    name = 'M_OX1_MLI_Gold_Foil'
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputMaterial', 900, 0)
    bs = _node(nt, 'ShaderNodeBsdfPrincipled', 600, 0)
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    tc = _node(nt, 'ShaderNodeTexCoord', -900, 0)
    n1 = _noise(nt, tc.outputs['Object'], 9.0, 6, 0.62, -700, 100, dist=0.8)
    vo = _node(nt, 'ShaderNodeTexVoronoi', -700, -150, feature='DISTANCE_TO_EDGE')
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector']); vo.inputs['Scale'].default_value = 7.0
    crease = _maprange(nt, vo.outputs['Distance'], 0.0, 0.06, 0.0, 1.0, -500, -150)
    h = _math(nt, 'ADD', _math(nt, 'MULTIPLY', n1.outputs['Fac'], 0.7, -350, 100), _math(nt, 'MULTIPLY', crease, 0.3, -350, -150), -200, 0)
    col = _mixc(nt, n1.outputs['Fac'], (0.62, 0.36, 0.08), (0.95, 0.70, 0.28), 'MIX', 200, 250)
    nt.links.new(col, bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value = 1.0
    nt.links.new(_maprange(nt, n1.outputs['Fac'], 0.3, 0.7, 0.12, 0.32, 200, 50), bs.inputs['Roughness'])
    bump = _node(nt, 'ShaderNodeBump', 300, -250)
    bump.inputs['Strength'].default_value = 0.7; bump.inputs['Distance'].default_value = 0.004
    nt.links.new(h, bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    return m

def solar_mat():
    name = 'M_OX1_Solar_Cells'
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputMaterial', 900, 0)
    bs = _node(nt, 'ShaderNodeBsdfPrincipled', 600, 0)
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    tc = _node(nt, 'ShaderNodeTexCoord', -900, 0)
    br = _node(nt, 'ShaderNodeTexBrick', -600, 0, offset=0.0, squash=1.0)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    br.inputs['Color1'].default_value = (0.010, 0.022, 0.075, 1)
    br.inputs['Color2'].default_value = (0.014, 0.030, 0.090, 1)
    br.inputs['Mortar'].default_value = (0.55, 0.56, 0.58, 1)
    br.inputs['Scale'].default_value = 11.0
    br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Brick Width'].default_value = 0.70
    br.inputs['Row Height'].default_value = 0.46
    nt.links.new(br.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(_maprange(nt, br.outputs['Fac'], 0.0, 1.0, 0.12, 0.35, 200, -150), bs.inputs['Roughness'])
    nt.links.new(_maprange(nt, br.outputs['Fac'], 0.0, 1.0, 0.25, 1.0, 200, -300), bs.inputs['Metallic'])
    bs.inputs['Coat Weight'].default_value = 0.6
    bs.inputs['Coat Roughness'].default_value = 0.04
    return m

def build(M):
    root = begin_weapon("OX1_Zenith")
    G = M['gunmetal']; ST = M['steel']
    WH = pbr('M_OX1_White_Paint', (0.78, 0.78, 0.76), 0.0, 0.42, wear=0.25, bare=(0.55, 0.56, 0.58), bare_metal=1.0, scratch=0.25, micro=0.3, seed=91)
    noz = pbr('M_OX1_Nozzle', (0.05, 0.048, 0.046), 0.9, 0.5, wear=0.2, heat=('X', -0.82, -0.90), dirt=0.7, seed=92)
    deco = pbr('M_OX1_Decal', (0.02, 0.02, 0.025), 0.0, 0.5, wear=0.1, seed=93)
    red = pbr('M_Stencil_Red', (0.45, 0.02, 0.015), 0.0, 0.55, wear=0.2, seed=45)
    beam = emit_mat('M_OX1_Laser_Core', (1.0, 0.42, 0.10), 22.0, pulse=0.15)
    glow = emit_mat('M_OX1_Energy', (1.0, 0.50, 0.12), 10.0)
    foil = foil_mat()

    # ---------------- spacecraft bus (hexagonal, MLI-wrapped)
    R = 0.26
    lathe("Bus", [(-0.450, 0.0001), (-0.450, R), (0.150, R), (0.150, 0.0001)], segs=6, mat=foil, bevel=0.004, sharp=40)
    for k in range(6):
        a = 60 * k
        box("Longeron_%d" % k, (0.600, 0.026, 0.026), (-0.150, R * cos(radians(a)), R * sin(radians(a))), rot=(a, 0, 0), mat=G, bevel=0.002)
    lathe("Bus_Plate_Front", [(0.150, 0.0001), (0.150, R + 0.012), (0.170, R + 0.012), (0.170, 0.0001)], segs=6, mat=WH, bevel=0.003, sharp=40)
    lathe("Bus_Plate_Rear", [(-0.470, 0.0001), (-0.470, R + 0.012), (-0.450, R + 0.012), (-0.450, 0.0001)], segs=6, mat=WH, bevel=0.003, sharp=40)
    for i, (x, a) in enumerate(((-0.400, 60), (-0.400, 240), (0.100, 120), (0.100, 300))):
        y, z = (R + 0.02) * cos(radians(a)), (R + 0.02) * sin(radians(a))
        box("RCS_Block_%d" % i, (0.050, 0.045, 0.045), (x, y, z), rot=(a, 0, 0), mat=G, bevel=0.003)
        cyl("RCS_Nozzle_F_%d" % i, 0.0055, 0.022, (x + 0.025, y, z), segs=16, r2=0.011, mat=noz, bevel=0)
        cyl("RCS_Nozzle_B_%d" % i, 0.011, 0.022, (x - 0.047, y, z), segs=16, r2=0.0055, mat=noz, bevel=0)

    # ---------------- laser cannon
    lathe("Cannon_Collar", [(0.170, 0.0001), (0.170, 0.210), (0.230, 0.210), (0.280, 0.165), (0.280, 0.0001)], segs=64, mat=WH, bevel=0.003)
    lathe("Cannon_Barrel", [(0.280, 0.0001), (0.280, 0.150), (0.620, 0.150), (0.640, 0.128), (1.060, 0.118), (1.090, 0.135), (1.200, 0.158), (1.220, 0.158),
                            (1.220, 0.128), (1.170, 0.100), (1.120, 0.070), (1.120, 0.0001)], segs=64, mat=G, bevel=0.002)
    fins = [(0.296, 0.149)]
    for i in range(13):
        x = 0.300 + i * 0.022
        fins += [(x, 0.149), (x, 0.215), (x + 0.008, 0.215), (x + 0.008, 0.149)]
    lathe("Cooling_Fins", fins, segs=64, closed=True, mat=M['brushed'], bevel=0.0008)
    for k, a in enumerate((45, 135, 225, 315)):
        ca, sa = cos(radians(a)), sin(radians(a))
        lathe("Capacitor_%d" % k, [(0.660, 0.0001), (0.660, 0.030), (0.665, 0.034), (0.995, 0.034), (1.000, 0.030), (1.000, 0.0001)], (0, 0.175 * ca, 0.175 * sa),
              segs=32, mat=WH, bevel=0.002)
        for j, x in enumerate((0.700, 0.820, 0.940)):
            lathe("Capacitor_Glow_%d_%d" % (k, j), [(x, 0.0336), (x, 0.0354), (x + 0.012, 0.0354), (x + 0.012, 0.0336)], (0, 0.175 * ca, 0.175 * sa), segs=32, closed=True,
                  mat=glow, bevel=0, wn=False)
        for x in (0.700, 0.960):
            box("Capacitor_Clamp_%d_%d" % (k, int(x * 1000)), (0.022, 0.050, 0.026), (x + 0.012, 0.140 * ca, 0.140 * sa), rot=(a, 0, 0), mat=G, bevel=0.002)
        pipe("Conduit_%d" % k, [(0.172, 0.190 * ca, 0.190 * sa), (0.240, 0.232 * ca, 0.232 * sa), (0.580, 0.232 * ca, 0.232 * sa), (0.630, 0.180 * ca, 0.180 * sa),
                                (0.664, 0.175 * ca, 0.175 * sa)], 0.011, mat=M['copper'], bres=3)
    for k, a in enumerate((0, 90, 180, 270)):
        box("Barrel_Strip_%d" % k, (0.380, 0.006, 0.012), (0.850, 0.123 * cos(radians(a)), 0.123 * sin(radians(a))), rot=(a, 0, 0), mat=glow, bevel=0)
    cyl("Emitter_Lens", 0.0715, 0.004, (1.117, 0, 0), segs=64, mat=beam, bevel=0, wn=False)
    lathe("Focus_Crystal", [(1.120, 0.0), (1.120, 0.068), (1.145, 0.060), (1.162, 0.034), (1.168, 0.0)], segs=48,
          mat=glass_mat('M_OX1_Crystal', (1.0, 0.72, 0.45), rough=0.0, ior=1.6), bevel=0, wn=False)
    lathe("Muzzle_Glow", [(1.214, 0.136), (1.214, 0.152), (1.222, 0.152), (1.222, 0.136)], segs=64, closed=True, mat=glow, bevel=0, wn=False)
    # targeting sensor ball under the barrel
    box("Sensor_Pylon", (0.070, 0.040, 0.080), (0.820, 0, -0.150), mat=WH, bevel=0.003)
    lathe("Sensor_Ball", [(-0.050 * cos(radians(b)), 0.050 * sin(radians(b))) for b in range(0, 181, 10)], (0.820, 0, -0.215), axis='Z', segs=32, mat=M['dark'], bevel=0)
    cyl("Sensor_Window", 0.022, 0.006, (0.864, 0, -0.215), segs=32, mat=glass_mat('M_OX1_Sensor_Glass', (1.0, 0.3, 0.2), rough=0.02), bevel=0, wn=False)

    # ---------------- power module, radiators, main engines
    lathe("Reactor", [(-0.470, 0.0001), (-0.470, 0.200), (-0.520, 0.200), (-0.540, 0.180), (-0.760, 0.180), (-0.790, 0.150), (-0.810, 0.090), (-0.810, 0.0001)],
          segs=48, mat=WH, bevel=0.003)
    for x in (-0.600, -0.700):
        lathe("Reactor_Glow_%d" % int(-x * 1000), [(x, 0.179), (x, 0.185), (x + 0.012, 0.185), (x + 0.012, 0.179)], segs=48, closed=True, mat=glow, bevel=0, wn=False)
    for s in (1, -1):
        sn = "Top" if s > 0 else "Bottom"
        box("Radiator_Strut_" + sn, (0.060, 0.030, 0.060), (-0.640, 0, s * 0.200), mat=G, bevel=0.002)
        box("Radiator_" + sn, (0.400, 0.016, 0.420), (-0.640, 0, s * 0.420), mat=WH, bevel=0.002)
        for i in range(7):
            box("Heat_Pipe_%s_%d" % (sn, i), (0.008, 0.022, 0.400), (-0.820 + i * 0.060, 0, s * 0.420), mat=M['brushed'], bevel=0.001)
    text("Mark_Name", "OX-1 ZENITH", 0.050, (-0.640, -0.0115, 0.470), mat=deco)
    text("Mark_Maker", "JAKING ORBITAL", 0.030, (-0.640, -0.0115, 0.400), mat=deco)
    text("Mark_Danger", "DANGER  HIGH-ENERGY LASER", 0.024, (-0.640, -0.0115, -0.440), mat=red)
    for i, (y, z) in enumerate(((0.10, 0.10), (-0.10, 0.10), (0.10, -0.10), (-0.10, -0.10))):
        lathe("Main_Engine_%d" % i, [(-0.808, 0.016), (-0.808, 0.026), (-0.830, 0.026), (-0.900, 0.055), (-0.903, 0.055), (-0.903, 0.050), (-0.832, 0.021), (-0.820, 0.016)],
              (0, y, z), segs=32, closed=True, mat=noz, bevel=0.001)

    # ---------------- star trackers
    for s in (1, -1):
        box("Star_Tracker_%d" % (s + 1), (0.050, 0.040, 0.040), (-0.380, s * 0.090, 0.245), mat=WH, bevel=0.003)
        cyl("Tracker_Hood_%d" % (s + 1), 0.016, 0.030, (-0.380, s * 0.090, 0.264), axis='Z', segs=24, r2=0.024, mat=M['dark'], bevel=0.001)
        cyl("Tracker_Lens_%d" % (s + 1), 0.0145, 0.002, (-0.380, s * 0.090, 0.266), axis='Z', segs=24, mat=glass_mat('M_Lens_Glass', (0.9, 0.95, 1.0)), bevel=0, wn=False)

    # ---------------- high-gain antenna
    group('dish')
    cyl("Antenna_Mast", 0.018, 0.200, (-0.280, 0, 0.225), axis='Z', segs=24, mat=G, bevel=0.001)
    box("Antenna_Gimbal", (0.050, 0.060, 0.040), (-0.280, 0, 0.440), mat=G, bevel=0.003)
    C = Vector((-0.280, 0, 0.470)); Rd = Euler((0, radians(30), 0)).to_matrix()
    A, RD, TH = 2.0, 0.200, 0.006
    prof = [(-TH, 0.0)] + [(A * (RD * i / 12) ** 2 - TH, RD * i / 12) for i in range(1, 13)] + [(A * RD * RD, RD)] + [(A * (RD * i / 12) ** 2, RD * i / 12) for i in range(11, 0, -1)] + [(0.0, 0.0)]
    lathe("Antenna_Dish", prof, tuple(C), axis='Z', segs=48, rot=(0, 30, 0), mat=WH, bevel=0)
    F = 1 / (4 * A)
    lathe("Antenna_Feed", [(0, 0.0), (0, 0.016), (0.030, 0.016), (0.040, 0.026), (0.040, 0.0)], tuple(C + Rd @ Vector((0, 0, F - 0.035))), axis='Z', segs=24,
          rot=(0, 30, 0), mat=G, bevel=0.001)
    for k in range(3):
        a = radians(90 + k * 120)
        p0 = C + Rd @ Vector((RD * 0.92 * cos(a), RD * 0.92 * sin(a), A * (RD * 0.92) ** 2 + 0.002))
        p1 = C + Rd @ Vector((0.012 * cos(a), 0.012 * sin(a), F - 0.030))
        pipe("Feed_Strut_%d" % k, [tuple(p0), tuple(p1)], 0.0045, mat=G, smooth=False, bres=2)
    group('body')

    # ---------------- solar array wings
    group('array')
    SA = solar_mat()
    for s in (1, -1):
        sd = "L" if s > 0 else "R"
        cyl("Array_Boom_" + sd, 0.022, 0.250, (-0.150, 0.250 if s > 0 else -0.500, 0.0), axis='Y', segs=24, mat=G, bevel=0.001)
        box("Array_Yoke_" + sd, (0.080, 0.040, 0.040), (-0.150, s * 0.510, 0.0), mat=G, bevel=0.003)
        for i in range(3):
            yc = s * (0.720 + i * 0.390)
            box("Array_Frame_%s_%d" % (sd, i), (0.560, 0.370, 0.016), (-0.150, yc, 0.0), mat=M['brushed'], bevel=0.002)
            box("Array_Cells_%s_%d" % (sd, i), (0.540, 0.350, 0.004), (-0.150, yc, 0.0085), mat=SA, bevel=0.0005)
            ye = s * (0.530 + i * 0.390)
            cyl("Array_Hinge_%s_%d" % (sd, i), 0.008, 0.500, (-0.400, ye, 0.0), segs=16, mat=ST, bevel=0.0005)
    group('body')
    return root

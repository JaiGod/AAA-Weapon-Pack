
# PX-3 "Nova" heavy plasma cannon - Jaking Armory
from wlib import *

def hazard_mat(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Rotation'].default_value = (radians(45), 0, 0)
    mp.inputs['Scale'].default_value = (60, 60, 60)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'
    wv.wave_profile = 'SAW'
    nt.links.new(mp.outputs[0], wv.inputs['Vector']); wv.inputs['Scale'].default_value = 1.0
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].color = (0.65, 0.42, 0.01, 1); cr.color_ramp.elements[1].position = 0.5; cr.color_ramp.elements[1].color = (0.01, 0.01, 0.01, 1)
    nt.links.new(wv.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.55
    return m

def build(M):
    root = begin_weapon("PX3_Nova")
    BZ = 0.055
    G = M['gunmetal']; D = M['dark']; R = M['rubber']; CU = M['copper']; CH = M['chrome']
    GR = pbr('M_PX3_Graphite', (0.026, 0.028, 0.032), 0.35, 0.42, wear=0.5, bare=(0.6, 0.6, 0.62), bare_metal=1.0, scratch=0.35, dirt=0.55, seed=61)
    OR = pbr('M_PX3_Orange', (0.62, 0.075, 0.003), 0.0, 0.4, wear=0.55, bare=(0.55, 0.55, 0.57), bare_metal=1.0, scratch=0.35, dirt=0.5, seed=62)
    plasma = plasma_mat('M_Plasma_Core', (0.35, 0.02, 1.0), (1.0, 0.1, 0.75), 12.0)
    glow = emit_mat('M_Plasma_Glow', (0.6, 0.06, 1.0), 10.0, pulse=0.3)
    heat = emit_mat('M_PX3_Heat', (1.0, 0.28, 0.03), 10.0, pulse=0.4)
    cool = emit_mat('M_Coolant', (0.12, 1.0, 0.55), 6.0, pulse=0.3)
    glass = glass_mat('M_Reactor_Glass', (0.92, 0.85, 1.0), 0.02)
    hz = hazard_mat('M_Hazard_Stripes')
    screen = emit_mat('M_Screen', (0.02, 0.10, 0.25), 2.0)
    txt_glow = emit_mat('M_Screen_Text', (0.3, 0.9, 1.0), 12.0)

    # ---------------- rear body
    vents = []
    for sy in (-1, 1):
        vents.append(('box', (0.075, 0.012, 0.022), (-0.155, sy * 0.036, 0.082), (0, 0, 0)))
    prism("Rear_Body", fillet([(-0.30, 0.0, 0.01), (-0.02, 0.0, 0.006), (-0.02, 0.100, 0.006), (-0.10, 0.106, 0.02), (-0.26, 0.100, 0.02), (-0.30, 0.070, 0.012)], 0.012, 4),
          0.072, mat=GR, bevel=0.002, segs=3, cut=cutters("rb_cut", vents))
    for sy, side in ((-1, "R"), (1, "L")):
        prism("Accent_Panel_" + side, fillet([(-0.255, 0.012), (-0.040, 0.012), (-0.040, 0.064), (-0.075, 0.068), (-0.24, 0.066)], 0.008, 3), 0.003, loc=(0, sy * 0.0365, 0), mat=OR, bevel=0.0008)
        box("Hazard_" + side, (0.06, 0.0012, 0.010), (0.165, sy * 0.0352, 0.021), mat=hz, bevel=0)
        box("Vent_Glow_" + side, (0.075, 0.001, 0.022), (-0.155, sy * 0.0305, 0.082), mat=heat, bevel=0, wn=False)
        for i in range(9):
            box("Vent_Fin_%s_%d" % (side, i), (0.0025, 0.008, 0.026), (-0.188 + i * 0.0083, sy * 0.0335, 0.082), rot=(0, -30, 0), mat=D, bevel=0.0003)
    text("Mark_Name", "PX-3 NOVA", 0.0125, (-0.150, -0.0383, 0.054), mat=pbr('M_Decal_Dark', (0.02, 0.02, 0.02), 0.0, 0.5, wear=0.2, bare_metal=0.0, seed=63))
    text("Mark_Div", "JAKING ARMORY  PLASMA SYSTEMS   SN PX3-000042", 0.0036, (-0.150, -0.0383, 0.0435), mat=pbr('M_Decal_Dark', (0.02, 0.02, 0.02)))
    text("Mark_Name_L", "PX-3 NOVA", 0.0125, (-0.150, 0.0383, 0.054), rot=(90, 0, 180), mat=pbr('M_Decal_Dark', (0.02, 0.02, 0.02)))
    # top heat sink
    fin = fillet([(-0.026, 0.0), (0.026, 0.0), (0.022, 0.018), (0.012, 0.026), (-0.012, 0.026), (-0.022, 0.018)], 0.004, 3)
    for i in range(12):
        x = -0.235 + i * 0.0115
        prism("HeatSink_Fin_%02d" % i, fin, 0.0028, loc=(x, 0, 0.099 + 0.004 * sin(pi * i / 11)), plane='YZ', mat=G, bevel=0.0004)
    box("HeatSink_Base", (0.140, 0.050, 0.006), (-0.172, 0, 0.102), mat=G, bevel=0.001)
    # charge display (right side, top)
    box("Display_Bezel", (0.064, 0.003, 0.020), (-0.090, -0.0365, 0.084), mat=D, bevel=0.0008)
    box("Display", (0.056, 0.001, 0.014), (-0.090, -0.0382, 0.084), mat=screen, bevel=0, wn=False)
    text("Display_Text", "CHARGE 87%  ||||||||  ", 0.0042, (-0.090, -0.0389, 0.084), depth=0.00005, mat=txt_glow)

    # ---------------- shoulder brace
    prism("Shoulder_Brace", fillet([(-0.29, 0.080), (-0.355, 0.086), (-0.368, 0.072), (-0.368, -0.008), (-0.352, -0.020), (-0.29, 0.004)], 0.008, 3), 0.050, mat=GR, bevel=0.003, segs=3,
          cut=cutters("brace_cut", [('box', (0.040, 0.06, 0.045), (-0.325, 0, 0.034), (0, 8, 0))]))
    prism("Brace_Pad", fillet([(-0.384, 0.088), (-0.367, 0.088), (-0.367, -0.020), (-0.384, -0.022)], 0.008, 3), 0.056, mat=R, bevel=0.005, segs=4)

    # ---------------- reactor chamber
    prism("Reactor_Cradle", fillet([(-0.03, 0.0), (0.135, 0.0), (0.135, 0.016), (-0.03, 0.016)], 0.004, 2), 0.062, mat=GR, bevel=0.0015)
    box("Reactor_Spine", (0.165, 0.030, 0.010), (0.052, 0, 0.101), mat=GR, bevel=0.0015)
    tube("Reactor_Glass", 0.0325, 0.0310, 0.135, (-0.016, 0, BZ), segs=48, mat=glass, bevel=0, wn=False)
    lathe("Plasma_Core", [(-0.012, 0.0001)] + [(-0.012 + 0.126 * t / 16, 0.004 + 0.018 * sin(pi * t / 16)) for t in range(1, 16)] + [(0.114, 0.0001)], (0, 0, BZ), segs=32, mat=plasma, bevel=0, wn=False)
    for i, x in enumerate((0.000, 0.033, 0.066, 0.099)):
        lathe("Containment_Ring_%d" % i, [(x - 0.0045, 0.0318), (x - 0.0045, 0.039), (x - 0.0025, 0.041), (x + 0.0025, 0.041), (x + 0.0045, 0.039), (x + 0.0045, 0.0318)], (0, 0, BZ), segs=48, closed=True, mat=CH, bevel=0.0004)
        pipe("Ring_Winding_%d" % i, [(px, py, pz + BZ) for (px, py, pz) in helix(0.0423, 0.0016, 0.0075, 48, x - 0.00375)], 0.0007, mat=CU, smooth=False, bres=1)
    for k in range(6):
        a = radians(30 + 60 * k)
        cyl("Reactor_TieRod_%d" % k, 0.0028, 0.150, (-0.020, 0.036 * cos(a), BZ + 0.036 * sin(a)), segs=12, mat=G, bevel=0.0002)
    lathe("Reactor_Flange_R", [(-0.022, 0.0001), (-0.022, 0.044), (-0.016, 0.046), (-0.016, 0.0001)], (0, 0, BZ), segs=48, mat=G, bevel=0.0006)
    lathe("Reactor_Flange_F", [(0.119, 0.0001), (0.119, 0.046), (0.125, 0.044), (0.125, 0.0001)], (0, 0, BZ), segs=48, mat=G, bevel=0.0006)
    text("Warn_Reactor", "DANGER - HIGH ENERGY PLASMA", 0.0034, (0.052, -0.0313, 0.008), mat=pbr('M_Warning_Yellow', (0.75, 0.55, 0.02), 0.0, 0.5, wear=0.3, bare_metal=0.0))

    # ---------------- front bulkhead
    prism("Front_Bulkhead", fillet([(0.124, 0.0, 0.006), (0.205, 0.012, 0.01), (0.205, 0.092, 0.01), (0.124, 0.104, 0.006)], 0.01, 3), 0.068, mat=GR, bevel=0.002, segs=3)
    for sy in (-1, 1):
        prism("Front_Accent_%d" % sy, fillet([(0.135, 0.030), (0.195, 0.034), (0.195, 0.070), (0.135, 0.074)], 0.004, 2), 0.003, loc=(0, sy * 0.0345, 0), mat=OR, bevel=0.0006)
        for zz in (0.022, 0.082):
            screw("FB_Screw_%d_%d" % (sy, int(zz * 1000)), (0.188, sy * 0.0342, zz), axis=('Y' if sy > 0 else '-Y'), r=0.0026, mat=CH)

    # ---------------- accelerator barrel
    tube("Accel_Glass", 0.0125, 0.0112, 0.300, (0.200, 0, BZ), segs=32, mat=glass, bevel=0, wn=False)
    cyl("Accel_Core", 0.0055, 0.300, (0.200, 0, BZ), segs=20, mat=glow, bevel=0, wn=False)
    for i, x in enumerate((0.225, 0.285, 0.345, 0.405, 0.465)):
        lathe("Accel_Ring_%d" % i, [(x - 0.009, 0.0123), (x - 0.009, 0.026), (x - 0.005, 0.031), (x + 0.005, 0.031), (x + 0.009, 0.026), (x + 0.009, 0.0123)], (0, 0, BZ), segs=40, closed=True, mat=G, bevel=0.0005)
        pipe("Accel_Winding_%d" % i, [(px, py, pz + BZ) for (px, py, pz) in helix(0.0322, 0.0019, 0.011, 40, x - 0.0055)], 0.00085, mat=CU, smooth=False, bres=1)
    box("Barrel_Rail_Bottom", (0.300, 0.016, 0.008), (0.350, 0, BZ - 0.033), mat=GR, bevel=0.0015)
    box("Barrel_Rail_Top", (0.290, 0.012, 0.006), (0.350, 0, BZ + 0.0335), mat=GR, bevel=0.0012)
    for sy in (-1, 1):
        cyl("Barrel_SideRod_%d" % sy, 0.0032, 0.300, (0.200, sy * 0.030, BZ), segs=14, mat=CH, bevel=0.0002)
    # muzzle emitter + prongs
    lathe("Emitter_Nozzle", [(0.495, 0.0112), (0.495, 0.0235), (0.512, 0.0215), (0.540, 0.0255), (0.548, 0.0255), (0.548, 0.0175), (0.528, 0.0125)], (0, 0, BZ), segs=40, closed=True, mat=G, bevel=0.0006)
    tube("Emitter_Glow_Ring", 0.0172, 0.0128, 0.002, (0.545, 0, BZ), segs=40, mat=glow, bevel=0, wn=False)
    claw = fillet([(0.500, 0.022), (0.530, 0.026), (0.565, 0.037), (0.600, 0.034), (0.612, 0.028), (0.598, 0.027), (0.566, 0.028), (0.535, 0.020), (0.500, 0.015)], 0.004, 3)
    for k, th in enumerate((90, 210, 330)):
        prism("Emitter_Prong_%d" % k, claw, 0.008, loc=(0, 0, BZ), plane='XZ', rot=(th - 90, 0, 0), mat=GR, bevel=0.0012)
        lathe("Prong_Tip_%d" % k, [(0, 0.0001)] + [(-0.0045 * cos(pi * t / 8), 0.0045 * sin(pi * t / 8)) for t in range(1, 8)] + [(0.0045, 0.0001)],
              (0.607, 0.0285 * cos(radians(th)), BZ + 0.0285 * sin(radians(th))), segs=16, mat=glow, bevel=0, wn=False)

    # ---------------- coolant tanks + piping
    for sy, side in ((-1, "R"), (1, "L")):
        TY, TZ = sy * 0.052, 0.021
        lathe("Coolant_Tank_" + side, [(-0.225, 0.0001), (-0.225, 0.010), (-0.220, 0.0155), (-0.212, 0.0165), (-0.188, 0.0165), (-0.188, 0.0001)], (0, TY, TZ), segs=32, mat=CH, bevel=0.0005)
        lathe("Coolant_TankF_" + side, [(-0.112, 0.0001), (-0.112, 0.0165), (-0.080, 0.0165), (-0.072, 0.0155), (-0.066, 0.010), (-0.066, 0.0001)], (0, TY, TZ), segs=32, mat=CH, bevel=0.0005)
        tube("Coolant_Window_" + side, 0.0162, 0.0150, 0.076, (-0.188, TY, TZ), segs=32, mat=glass, bevel=0, wn=False)
        cyl("Coolant_Fluid_" + side, 0.0145, 0.076, (-0.188, TY, TZ), segs=24, mat=cool, bevel=0, wn=False)
        for x in (-0.195, -0.105):
            lathe("Tank_Strap_%s_%d" % (side, int(-x * 1000)), [(0, 0.0166), (0, 0.0185), (0.006, 0.0185), (0.006, 0.0166)], (x - 0.003, TY, TZ), segs=32, closed=True, mat=D, bevel=0.0003)
            box("Tank_Bracket_%s_%d" % (side, int(-x * 1000)), (0.006, 0.020, 0.010), (x, sy * 0.040, TZ), mat=D, bevel=0.0008)
        pipe("Coolant_Line_" + side, [(-0.066, TY, TZ), (-0.045, TY, TZ + 0.002), (-0.030, sy * 0.046, 0.030), (-0.012, sy * 0.040, 0.030), (0.000, sy * 0.036, 0.034)], 0.0042, mat=R, bres=3)
        lathe("Line_Fitting_" + side, [(0, 0.0001), (0, 0.0062), (0.008, 0.0062), (0.008, 0.0001)], (-0.068, TY, TZ), segs=6, mat=CU, bevel=0.0004)
        pipe("Power_Cable_" + side, [(0.110, sy * 0.020, 0.100), (0.150, sy * 0.020, 0.104), (0.215, sy * 0.016, BZ + 0.036), (0.285, sy * 0.016, BZ + 0.036)], 0.0026, mat=CU, bres=2)

    # ---------------- grips + handle
    gp = fillet([(0.014, 0.004, 0.002), (0.017, -0.020, 0.006), (0.012, -0.036, 0.005), (0.016, -0.052, 0.006), (0.012, -0.068, 0.005), (0.015, -0.086, 0.006),
                 (0.011, -0.104, 0.004), (-0.026, -0.104, 0.004), (-0.030, -0.094, 0.006), (-0.028, -0.040, 0.01), (-0.034, -0.010, 0.006), (-0.040, 0.004, 0.003)], 0.004, 4)
    prism("Pistol_Grip", gp, 0.034, loc=(-0.105, 0, 0.002), rot=(0, 15, 0), mat=R, bevel=0.005, segs=4, angle=30)
    pipe("Trigger_Guard", [(-0.030, 0, 0.002), (-0.034, 0, -0.022), (-0.048, 0, -0.034), (-0.082, 0, -0.034), (-0.090, 0, -0.022), (-0.092, 0, -0.002)], 0.0038, mat=GR, bres=2)
    prism("Trigger", fillet([(-0.060, 0.002), (-0.052, 0.002), (-0.053, -0.006), (-0.056, -0.014), (-0.064, -0.020), (-0.066, -0.018), (-0.0605, -0.010), (-0.059, -0.003)], 0.001, 2),
          0.007, mat=CH, bevel=0.0005)
    box("Foregrip_Mount", (0.034, 0.016, 0.010), (0.335, 0, BZ - 0.042), mat=G, bevel=0.001)
    lathe("Foregrip", [(0, 0.0001), (0, 0.012), (-0.004, 0.0135), (-0.072, 0.0145), (-0.078, 0.012), (-0.080, 0.0001)], (0.335, 0, BZ - 0.047), axis='Z', segs=24, mat=R, bevel=0.0008)
    pipe("Carry_Handle", [(-0.045, 0, 0.104), (-0.03, 0, 0.140), (0.13, 0, 0.140), (0.145, 0, 0.104)], 0.0075, mat=GR, bres=3)
    lathe("Carry_Sleeve", [(-0.005, 0.0001), (-0.005, 0.0115), (0.095, 0.0115), (0.095, 0.0001)], (0, 0, 0.1405), segs=24, mat=R, bevel=0.001)
    return root

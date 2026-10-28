
# wlib.py - Jaking Armory hard-surface weapon toolkit for Blender 5.x
import bpy, bmesh, math, random
from math import pi, sin, cos, radians
from mathutils import Vector, Matrix, Euler

ROOT = r"C:\Users\jaine\OneDrive\AAA-Weapon-Pack"
S = {"col": None, "root": None, "cut": None, "grp": "body"}

# ---------------------------------------------------------------- scene / collections
def reset_scene():
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    return sc

def begin_weapon(name):
    sc = bpy.context.scene
    col = bpy.data.collections.new("WPN_" + name)
    sc.collection.children.link(col)
    cut = bpy.data.collections.get("_CUTTERS")
    if cut is None:
        cut = bpy.data.collections.new("_CUTTERS")
        sc.collection.children.link(cut)
        cut.hide_render = True
        cut.hide_viewport = True
    root = bpy.data.objects.new("WPN_" + name, None)
    root.empty_display_type = 'ARROWS'
    root.empty_display_size = 0.1
    col.objects.link(root)
    S["col"], S["root"], S["cut"] = col, root, cut
    S["grp"] = "body"
    return root

def group(g):
    S["grp"] = g

def _link(ob, cutter=False):
    if cutter:
        S["cut"].objects.link(ob)
        ob.hide_render = True
        ob.display_type = 'WIRE'
    else:
        S["col"].objects.link(ob)
        if S["root"] is not None:
            ob.parent = S["root"]
        ob["grp"] = S["grp"]
    return ob

# ---------------------------------------------------------------- mesh helpers
def _sharpen(bm, angle=32):
    lim = radians(angle)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            if e.calc_face_angle(0) > lim:
                e.smooth = False
        else:
            e.smooth = False

def _mk(name, bm, loc=(0, 0, 0), rot=(0, 0, 0), cutter=False, sharp=32):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _sharpen(bm, sharp)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = [radians(a) for a in rot]
    return _link(ob, cutter)

def _axmap(axis):
    if axis == 'X': return lambda t, a, b: (t, a, b)
    if axis == 'Y': return lambda t, a, b: (b, t, a)
    return lambda t, a, b: (a, b, t)

def lathe(name, prof, loc=(0, 0, 0), axis='X', segs=32, closed=False, cap=True,
          rot=(0, 0, 0), arc=None, phase=0.0, cutter=False, sharp=32, **fin):
    """Revolve profile [(t, r), ...] around axis."""
    bm = bmesh.new()
    f = _axmap(axis)
    full = arc is None
    a0, a1 = (0.0, 2 * pi) if full else (radians(arc[0]), radians(arc[1]))
    n = segs if full else segs + 1
    rings = []
    for (t, r) in prof:
        if r <= 1e-7:
            rings.append([bm.verts.new(f(t, 0.0, 0.0))])
        else:
            ring = []
            for i in range(n):
                th = a0 + (a1 - a0) * i / segs + radians(phase)
                ring.append(bm.verts.new(f(t, r * cos(th), r * sin(th))))
            rings.append(ring)
    def bridge(A, B):
        if len(A) == 1 and len(B) == 1:
            return
        cnt = (len(B) if len(A) == 1 else len(A))
        lim = cnt if full else cnt - 1
        for i in range(lim):
            j = (i + 1) % cnt
            try:
                if len(A) == 1:
                    bm.faces.new((A[0], B[i], B[j]))
                elif len(B) == 1:
                    bm.faces.new((A[j], A[i], B[0]))
                else:
                    bm.faces.new((A[i], A[j], B[j], B[i]))
            except ValueError:
                pass
    for k in range(len(rings) - 1):
        bridge(rings[k], rings[k + 1])
    if closed:
        bridge(rings[-1], rings[0])
        if not full:
            for idx in (0, -1):
                vs = [rg[idx] if len(rg) > 1 else rg[0] for rg in rings]
                try: bm.faces.new(vs)
                except ValueError: pass
    elif cap and full:
        if len(rings[0]) > 2: bm.faces.new(list(reversed(rings[0])))
        if len(rings[-1]) > 2: bm.faces.new(rings[-1])
    ob = _mk(name, bm, loc, rot, cutter, sharp)
    return finish(ob, **fin) if not cutter else ob

def tube(name, r_out, r_in, length, loc=(0, 0, 0), axis='X', segs=32, **kw):
    prof = [(0, r_in), (0, r_out), (length, r_out), (length, r_in)]
    return lathe(name, prof, loc, axis, segs, closed=True, **kw)

def cyl(name, r, length, loc=(0, 0, 0), axis='X', segs=32, r2=None, **kw):
    r2 = r if r2 is None else r2
    return lathe(name, [(0, r), (length, r2)], loc, axis, segs, **kw)

def _P(plane, u, v, w):
    if plane == 'XZ': return (u, w, v)
    if plane == 'YZ': return (w, u, v)
    return (u, v, w)  # XY

def prism(name, pts, depth, loc=(0, 0, 0), plane='XZ', rot=(0, 0, 0), center=True,
          taper=1.0, cutter=False, sharp=32, **fin):
    """Extrude 2D polygon pts [(u,v),...] by depth along the plane normal."""
    bm = bmesh.new()
    d0, d1 = (-depth / 2, depth / 2) if center else (0.0, depth)
    cu = sum(p[0] for p in pts) / len(pts)
    cv = sum(p[1] for p in pts) / len(pts)
    A = [bm.verts.new(_P(plane, u, v, d0)) for (u, v) in pts]
    B = [bm.verts.new(_P(plane, cu + (u - cu) * taper, cv + (v - cv) * taper, d1)) for (u, v) in pts]
    bm.faces.new(A)
    bm.faces.new(B)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], A[j], B[j], B[i]))
    ob = _mk(name, bm, loc, rot, cutter, sharp)
    return finish(ob, **fin) if not cutter else ob

def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), cutter=False, **fin):
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    ob = _mk(name, bm, loc, rot, cutter)
    return finish(ob, **fin) if not cutter else ob

def cutters(name, items):
    """items: list of ('box', size, loc, rot) or ('cyl', r, length, loc, axis, segs) -> one cutter object"""
    bm = bmesh.new()
    for it in items:
        if it[0] == 'box':
            _, size, loc, rot = (it + ((0, 0, 0),))[:4] if len(it) == 3 else it
            tmp = bmesh.new(); bmesh.ops.create_cube(tmp, size=1.0)
            m = Matrix.Translation(loc) @ Euler([radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
            bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
        else:
            _, r, ln, loc, axis, segs = it
            tmp = bmesh.new()
            bmesh.ops.create_cone(tmp, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=ln)
            rotm = {'X': Matrix.Rotation(pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(pi / 2, 4, 'X'), 'Z': Matrix.Identity(4)}[axis]
            bmesh.ops.transform(tmp, matrix=Matrix.Translation(loc) @ rotm, verts=tmp.verts)
        me = bpy.data.meshes.new("tmp"); tmp.to_mesh(me); tmp.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    return _mk(name, bm, cutter=True)

def finish(ob, mat=None, bevel=0.0008, segs=2, angle=35, cut=None, wn=True, harden=True):
    if mat is not None:
        ob.data.materials.append(mat)
    for c in (cut if isinstance(cut, (list, tuple)) else ([cut] if cut else [])):
        m = ob.modifiers.new("Cut", 'BOOLEAN')
        m.operation = 'DIFFERENCE'
        m.solver = 'MANIFOLD'
        m.object = c
    if bevel and bevel > 0:
        m = ob.modifiers.new("Bevel", 'BEVEL')
        m.width = bevel
        m.segments = segs
        m.limit_method = 'ANGLE'
        m.angle_limit = radians(angle)
        m.harden_normals = harden
        m.use_clamp_overlap = True
        m.miter_outer = 'MITER_ARC'
    if wn:
        m = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
        m.keep_sharp = True
    ob["bevel"] = float(bevel or 0)
    return ob

def dup(ob, name=None, loc=None, rot=None, scale=None):
    n = ob.copy()
    n.name = name or ob.name
    if loc is not None: n.location = loc
    if rot is not None: n.rotation_euler = [radians(a) for a in rot]
    if scale is not None: n.scale = scale
    S["col"].objects.link(n)
    n.parent = ob.parent
    return n

def _curve_to_mesh(cob, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(cob.evaluated_get(dg))
    cu = cob.data
    bpy.data.objects.remove(cob)
    try: bpy.data.curves.remove(cu)
    except Exception: pass
    ob = bpy.data.objects.new(name, me)
    for p in me.polygons: p.use_smooth = True
    return ob

def pipe(name, pts, r, loc=(0, 0, 0), smooth=True, res=10, bres=3, rot=(0, 0, 0), **fin):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = bres
    cu.use_fill_caps = True
    cu.resolution_u = res
    if smooth:
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for pp, p in zip(sp.points, pts):
            pp.co = (*p, 1)
    cob = bpy.data.objects.new(name + "_crv", cu)
    bpy.context.scene.collection.objects.link(cob)
    ob = _curve_to_mesh(cob, name)
    ob.location = loc
    ob.rotation_euler = [radians(a) for a in rot]
    _link(ob)
    fin.setdefault("bevel", 0)
    return finish(ob, **fin)

def loft(name, rings, loc=(0, 0, 0), rot=(0, 0, 0), cap_start=True, cap_end=True, cutter=False, sharp=32, **fin):
    """Skin a list of closed cross-section rings [(x,y,z),...]; a 1-point ring makes a tip."""
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in ring] for ring in rings]
    for A, B in zip(R[:-1], R[1:]):
        if len(A) == 1 and len(B) == 1:
            continue
        n = len(B) if len(A) == 1 else len(A)
        for i in range(n):
            j = (i + 1) % n
            try:
                if len(A) == 1: bm.faces.new((A[0], B[i], B[j]))
                elif len(B) == 1: bm.faces.new((A[i], A[j], B[0]))
                else: bm.faces.new((A[i], A[j], B[j], B[i]))
            except ValueError:
                pass
    if cap_start and len(R[0]) > 2: bm.faces.new(list(reversed(R[0])))
    if cap_end and len(R[-1]) > 2: bm.faces.new(R[-1])
    ob = _mk(name, bm, loc, rot, cutter, sharp)
    return finish(ob, **fin) if not cutter else ob

def interp(table, x):
    """piecewise-linear lookup in [(x, v), ...]"""
    if x <= table[0][0]: return table[0][1]
    for (x0, v0), (x1, v1) in zip(table[:-1], table[1:]):
        if x <= x1:
            t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
            return v0 + (v1 - v0) * t
    return table[-1][1]

def helix(r, pitch, length, n_per_turn=24, start=0.0):
    turns = length / pitch
    N = int(turns * n_per_turn) + 1
    return [(start + length * i / (N - 1), r * cos(2 * pi * turns * i / (N - 1)), r * sin(2 * pi * turns * i / (N - 1))) for i in range(N)]

def text(name, body, size, loc, rot=(90, 0, 0), depth=0.00015, align='CENTER', mat=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = depth
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.space_character = 1.05
    cob = bpy.data.objects.new(name + "_crv", cu)
    bpy.context.scene.collection.objects.link(cob)
    ob = _curve_to_mesh(cob, name)
    for p in ob.data.polygons: p.use_smooth = False
    ob.location = loc
    ob.rotation_euler = [radians(a) for a in rot]
    _link(ob)
    ob["decal"] = True
    if mat: ob.data.materials.append(mat)
    return ob

# ---------------------------------------------------------------- 2D profile helpers
def arc_pts(cx, cy, r, a0, a1, n=12):
    return [(cx + r * cos(radians(a0 + (a1 - a0) * i / n)), cy + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def fillet(pts, r=0.004, n=4):
    """Round polygon corners. pts entries (u,v) or (u,v,radius)."""
    P = [Vector((p[0], p[1])) for p in pts]
    R = [(p[2] if len(p) > 2 else r) for p in pts]
    out = []
    N = len(P)
    for i in range(N):
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]
        rr = R[i]
        if rr <= 0:
            out.append((b.x, b.y)); continue
        d1 = (a - b); d2 = (c - b)
        l1, l2 = d1.length, d2.length
        if l1 < 1e-9 or l2 < 1e-9:
            out.append((b.x, b.y)); continue
        d = min(rr, l1 * 0.45, l2 * 0.45)
        p0 = b + d1.normalized() * d
        p2 = b + d2.normalized() * d
        for k in range(n + 1):
            t = k / n
            q = p0 * (1 - t) ** 2 + b * 2 * (1 - t) * t + p2 * t * t
            out.append((q.x, q.y))
    return out

def polygon_ring(n, r, phase=0.0):
    return [(r * cos(2 * pi * i / n + radians(phase)), r * sin(2 * pi * i / n + radians(phase))) for i in range(n)]

# ---------------------------------------------------------------- common detail parts
def screw(name, loc, axis='-Y', r=0.0022, mat=None):
    ax = axis[-1]; sgn = -1 if axis.startswith('-') else 1
    h = r * 0.55
    prof = [(0, 0.0001), (0, r), (h * 0.5, r), (h, r * 0.75), (h, r * 0.45), (h * 0.35, r * 0.45), (h * 0.35, 0.0001)]
    if sgn < 0:
        prof = [(-t, rr) for (t, rr) in prof]
    return lathe(name, prof, loc, ax, 14, mat=mat, bevel=0, wn=False)

def picatinny(name, length, loc, mat, slots=True, width=0.0212):
    """Picatinny rail along X starting at loc (x0), sits on z=loc.z"""
    w = width; h = 0.0095
    prof = [(-0.0078, 0), (0.0078, 0), (0.0078, 0.0025), (w / 2, 0.0045), (w / 2, 0.0062), (0.0075, h), (-0.0075, h), (-w / 2, 0.0062), (-w / 2, 0.0045), (-0.0078, 0.0025)]
    cut = None
    if slots:
        n = int((length - 0.006) / 0.01)
        items = [('box', (0.0053, w + 0.01, 0.0042), (0.005 + 0.0027 + i * 0.01, 0, h - 0.0016), (0, 0, 0)) for i in range(n)]
        cut = cutters(name + "_cut", items)
        cut.location = loc
    return prism(name, prof, length, loc=loc, plane='YZ', center=False, mat=mat, bevel=0.0005, segs=1, cut=cut)

def mlok_cutters(name, x0, x1, pitch, loc_fn):
    items = []
    x = x0
    while x + 0.032 <= x1:
        items += loc_fn(x + 0.016)
        x += pitch
    return cutters(name, items)

def cartridge(name, loc, axis='Y', case_r=0.0059, case_l=0.051, bullet_l=0.022, neck_r=0.0043, mat_brass=None, mat_tip=None, segs=16, rot=(0, 0, 0)):
    cl = case_l
    prof = [(0, 0.0001), (0, case_r * 1.02), (0.0012, case_r * 1.02), (0.0014, case_r * 0.85), (0.0024, case_r * 0.85),
            (0.0028, case_r), (cl * 0.78, case_r * 0.94), (cl * 0.86, neck_r), (cl, neck_r), (cl, 0.0001)]
    c = lathe(name, prof, loc, axis, segs, mat=mat_brass, bevel=0, wn=False, rot=rot)
    b = lathe(name + "_bul", [(cl - 0.002, neck_r * 0.98), (cl + bullet_l * 0.45, neck_r * 0.95), (cl + bullet_l * 0.8, neck_r * 0.55), (cl + bullet_l, 0.0004), (cl + bullet_l, 0.0001)],
              loc, axis, segs, mat=mat_tip, bevel=0, wn=False, rot=rot)
    return c, b

# ---------------------------------------------------------------- materials
def _node(nt, t, x=0, y=0, **kw):
    n = nt.nodes.new(t); n.location = (x, y)
    for k, v in kw.items():
        setattr(n, k, v)
    return n

def _s(socks, key):
    for s in socks:
        if s.identifier == key:
            return s
    for s in socks:
        if s.name == key:
            return s
    raise KeyError(key)

def _math(nt, op, a, b=None, x=0, y=0, clamp=False):
    m = _node(nt, 'ShaderNodeMath', x, y, operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]

def _mixc(nt, fac, a, b, blend='MIX', x=0, y=0):
    m = _node(nt, 'ShaderNodeMix', x, y, data_type='RGBA', blend_type=blend)
    for key, v in (('Factor_Float', fac), ('A_Color', a), ('B_Color', b)):
        s = _s(m.inputs, key)
        if isinstance(v, (int, float)): s.default_value = v
        elif isinstance(v, tuple): s.default_value = (*v[:3], 1.0)
        else: nt.links.new(v, s)
    return _s(m.outputs, 'Result_Color')

def _mixf(nt, fac, a, b, x=0, y=0):
    m = _node(nt, 'ShaderNodeMix', x, y, data_type='FLOAT')
    for key, v in (('Factor_Float', fac), ('A_Float', a), ('B_Float', b)):
        s = _s(m.inputs, key)
        if isinstance(v, (int, float)): s.default_value = v
        else: nt.links.new(v, s)
    return _s(m.outputs, 'Result_Float')

def _maprange(nt, v, a, b, c=0.0, d=1.0, x=0, y=0):
    m = _node(nt, 'ShaderNodeMapRange', x, y, clamp=True)
    nt.links.new(v, m.inputs[0])
    m.inputs[1].default_value = a; m.inputs[2].default_value = b
    m.inputs[3].default_value = c; m.inputs[4].default_value = d
    return m.outputs[0]

def _noise(nt, vec, scale, detail=6, rough=0.55, x=0, y=0, dist=0.0):
    n = _node(nt, 'ShaderNodeTexNoise', x, y)
    nt.links.new(vec, n.inputs['Vector'])
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    n.inputs['Distortion'].default_value = dist
    return n

def pbr(name, base=(0.05, 0.05, 0.05), metal=0.0, rough=0.45, wear=0.4, bare=None, bare_metal=1.0,
        bare_rough=0.28, scratch=0.35, dirt=0.45, micro=0.25, brushed=0.0, coat=0.0, aniso=0.0,
        heat=None, emission=None, estr=0.0, stipple=0.0, carbon=False, bevel_r=0.0012, seed=0.0,
        macro=0.12, spec=0.5):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputMaterial', 1400, 0)
    bsdf = _node(nt, 'ShaderNodeBsdfPrincipled', 1100, 0)
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    tc = _node(nt, 'ShaderNodeTexCoord', -1600, 0)
    mp = _node(nt, 'ShaderNodeMapping', -1400, 0)
    mp.inputs['Location'].default_value = (seed * 3.1, seed * 1.7, seed * 2.3)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    V = mp.outputs[0]
    geo = _node(nt, 'ShaderNodeNewGeometry', -1400, -400)
    bev = _node(nt, 'ShaderNodeBevel', -1400, -600, samples=8)
    bev.inputs['Radius'].default_value = bevel_r
    # edge mask
    dot = _node(nt, 'ShaderNodeVectorMath', -1200, -500, operation='DOT_PRODUCT')
    nt.links.new(bev.outputs['Normal'], dot.inputs[0]); nt.links.new(geo.outputs['Normal'], dot.inputs[1])
    edge = _math(nt, 'SUBTRACT', 1.0, dot.outputs['Value'], -1000, -500)
    edge = _math(nt, 'MULTIPLY', edge, 30.0, -850, -500, clamp=True)
    brk = _noise(nt, V, 90, 10, 0.65, -1200, -750)
    brk = _maprange(nt, brk.outputs['Fac'], 0.42, 0.62, 0, 1, -1000, -750)
    edge = _math(nt, 'MULTIPLY', edge, brk, -700, -550)
    edge = _math(nt, 'MULTIPLY', edge, wear * 1.6, -550, -550, clamp=True)
    # scratches: three sets of stretched noise streaks in different directions
    scr = None
    for k, (rot, yy) in enumerate((((0, 0, 32), -1000), ((0, 0, -55), -1100), ((70, 25, 10), -1200))):
        smp = _node(nt, 'ShaderNodeMapping', -1200, yy)
        nt.links.new(tc.outputs['Object'], smp.inputs['Vector'])
        smp.inputs['Rotation'].default_value = [radians(r) for r in rot]
        smp.inputs['Scale'].default_value = (2.0, 320.0, 320.0)
        smp.inputs['Location'].default_value = (seed * 0.37 + k, seed * 0.71, k * 0.5)
        sn = _noise(nt, smp.outputs[0], 1.0, 1, 0.5, -1000, yy)
        sm = _maprange(nt, sn.outputs['Fac'], 0.76, 0.80, 0, 1, -850, yy)
        scr = sm if scr is None else _math(nt, 'MAXIMUM', scr, sm, -700, yy)
    patch = _noise(nt, V, 6.0, 3, 0.5, -700, -1300)
    patch = _maprange(nt, patch.outputs['Fac'], 0.50, 0.66, 0, 1, -550, -1300)
    scr = _math(nt, 'MULTIPLY', scr, patch, -400, -1050)
    scr = _math(nt, 'MULTIPLY', scr, scratch, -300, -1050, clamp=True)
    wearm = _math(nt, 'MAXIMUM', edge, _math(nt, 'MULTIPLY', scr, 0.3, -300, -800), -200, -700)
    # dirt (cavity)
    ao = _node(nt, 'ShaderNodeAmbientOcclusion', -1200, 500, samples=8, only_local=True)
    ao.inputs['Distance'].default_value = 0.012
    cav = _maprange(nt, ao.outputs['AO'], 0.95, 0.35, 0, 1, -1000, 500)
    dn = _noise(nt, V, 22, 6, 0.6, -1200, 300)
    dn = _maprange(nt, dn.outputs['Fac'], 0.35, 0.7, 0.3, 1, -1000, 300)
    dirtm = _math(nt, 'MULTIPLY', cav, dn, -850, 400)
    dirtm = _math(nt, 'MULTIPLY', dirtm, dirt, -700, 400, clamp=True)
    # base color
    if carbon:
        cmp = _node(nt, 'ShaderNodeMapping', -1200, 800)
        nt.links.new(tc.outputs['Object'], cmp.inputs['Vector'])
        cmp.inputs['Scale'].default_value = (260, 260, 260)
        w1 = _node(nt, 'ShaderNodeTexWave', -1000, 900, wave_type='BANDS', bands_direction='X')
        w2 = _node(nt, 'ShaderNodeTexWave', -1000, 700, wave_type='BANDS', bands_direction='Y')
        for w in (w1, w2):
            nt.links.new(cmp.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = 1.0
        ck = _node(nt, 'ShaderNodeTexChecker', -1000, 1100)
        nt.links.new(cmp.outputs[0], ck.inputs['Vector']); ck.inputs['Scale'].default_value = 0.5
        weave = _mixf(nt, ck.outputs['Fac'], w1.outputs['Fac'], w2.outputs['Fac'], -800, 900)
        col = _mixc(nt, weave, (0.012, 0.012, 0.013), (0.07, 0.07, 0.075), 'MIX', -600, 900)
    else:
        mac = _noise(nt, V, 2.5, 4, 0.5, -1000, 700)
        col = _mixc(nt, macro, tuple(base), mac.outputs['Color'], 'OVERLAY', -800, 700)
    if heat is not None:
        sep = _node(nt, 'ShaderNodeSeparateXYZ', -1000, 1300)
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        g = _maprange(nt, sep.outputs[heat[0]], heat[1], heat[2], 0, 1, -850, 1300)
        ramp = _node(nt, 'ShaderNodeValToRGB', -700, 1300)
        nt.links.new(g, ramp.inputs[0])
        el = ramp.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*base[:3], 1)
        el[1].position = 1.0; el[1].color = (0.10, 0.12, 0.20, 1)
        for pos, c in ((0.3, (0.42, 0.30, 0.12)), (0.55, (0.30, 0.16, 0.22)), (0.78, (0.13, 0.16, 0.32))):
            e = el.new(pos); e.color = (*c, 1)
        col = _mixc(nt, _math(nt, 'MULTIPLY', g, 3.0, -550, 1300, clamp=True), col, ramp.outputs['Color'], 'MIX', -400, 1100)
    barec = tuple(bare) if bare is not None else (0.62, 0.62, 0.63)
    col = _mixc(nt, wearm, col, barec, 'MIX', -100, 600)
    col = _mixc(nt, dirtm, col, (0.035, 0.03, 0.025), 'MIX', 100, 500)
    if emission is not None:
        nt.links.new(col, bsdf.inputs['Base Color'])
    else:
        nt.links.new(col, bsdf.inputs['Base Color'])
    # metallic
    met = _mixf(nt, wearm, metal, bare_metal, 100, 200)
    nt.links.new(met, bsdf.inputs['Metallic'])
    # roughness
    rn = _noise(nt, V, 140, 6, 0.6, -800, 100)
    rv = _maprange(nt, rn.outputs['Fac'], 0.3, 0.7, rough - 0.08, rough + 0.08, -600, 100)
    if brushed > 0:
        bm_ = _node(nt, 'ShaderNodeMapping', -1000, -100)
        nt.links.new(tc.outputs['Object'], bm_.inputs['Vector'])
        bm_.inputs['Scale'].default_value = (3, 900, 900)
        bn = _noise(nt, bm_.outputs[0], 1.0, 8, 0.7, -800, -100)
        bv = _maprange(nt, bn.outputs['Fac'], 0.3, 0.7, -brushed, brushed, -600, -100)
        rv = _math(nt, 'ADD', rv, bv, -450, 0)
    rv = _mixf(nt, wearm, rv, bare_rough, -300, 100)
    rv = _mixf(nt, dirtm, rv, 0.85, -150, 100)
    nt.links.new(rv, bsdf.inputs['Roughness'])
    # normal: bevel rounded edges + micro bump + stipple + scratch grooves
    mn = _noise(nt, V, 700, 4, 0.5, -800, -1400)
    h = _math(nt, 'MULTIPLY', mn.outputs['Fac'], micro, -600, -1400)
    if stipple > 0:
        st = _node(nt, 'ShaderNodeTexVoronoi', -800, -1600)
        nt.links.new(V, st.inputs['Vector']); st.inputs['Scale'].default_value = 1100
        h = _math(nt, 'ADD', h, _math(nt, 'MULTIPLY', st.outputs['Distance'], stipple, -600, -1600), -450, -1450)
    h = _math(nt, 'SUBTRACT', h, _math(nt, 'MULTIPLY', scr, 0.15, -450, -1150), -300, -1300)
    bump = _node(nt, 'ShaderNodeBump', 800, -400)
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.00025
    nt.links.new(h, bump.inputs['Height'])
    nt.links.new(bev.outputs['Normal'], bump.inputs['Normal'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    bsdf.inputs['Coat Weight'].default_value = coat
    bsdf.inputs['Coat Roughness'].default_value = 0.08
    bsdf.inputs['Anisotropic'].default_value = aniso
    bsdf.inputs['Specular IOR Level'].default_value = spec
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1)
        bsdf.inputs['Emission Strength'].default_value = estr
    return m

def emit_mat(name, color, strength=12.0, pulse=0.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputMaterial', 600, 0)
    bs = _node(nt, 'ShaderNodeBsdfPrincipled', 300, 0)
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Emission Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = 0.2
    if pulse > 0:
        tc = _node(nt, 'ShaderNodeTexCoord', -500, 0)
        nz = _noise(nt, tc.outputs['Object'], 60, 4, 0.5, -300, 0)
        s = _maprange(nt, nz.outputs['Fac'], 0.3, 0.7, strength * (1 - pulse), strength * (1 + pulse), 0, -100)
        nt.links.new(s, bs.inputs['Emission Strength'])
    else:
        bs.inputs['Emission Strength'].default_value = strength
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    return m

def glass_mat(name, tint=(0.8, 0.9, 1.0), rough=0.02, ior=1.45):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*tint, 1)
    bs.inputs['Transmission Weight'].default_value = 1.0
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['IOR'].default_value = ior
    m["glass"] = True
    return m

def plasma_mat(name, c1=(0.55, 0.05, 1.0), c2=(1.0, 0.25, 0.85), strength=30.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputMaterial', 800, 0)
    bs = _node(nt, 'ShaderNodeBsdfPrincipled', 500, 0)
    tc = _node(nt, 'ShaderNodeTexCoord', -700, 0)
    nz = _noise(nt, tc.outputs['Object'], 45, 10, 0.7, -500, 0, dist=3.5)
    ramp = _node(nt, 'ShaderNodeValToRGB', -250, 0)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position = 0.35; el[0].color = (*c1, 1)
    el[1].position = 0.7; el[1].color = (1, 0.9, 1, 1)
    e = el.new(0.55); e.color = (*c2, 1)
    nt.links.new(ramp.outputs['Color'], bs.inputs['Emission Color'])
    nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    st = _maprange(nt, nz.outputs['Fac'], 0.3, 0.75, strength * 0.4, strength * 1.6, 0, -200)
    nt.links.new(st, bs.inputs['Emission Strength'])
    nt.links.new(bs.outputs[0], out.inputs['Surface'])
    return m

def std_mats():
    M = {}
    M['gunmetal'] = pbr('M_Gunmetal_Anodized', (0.025, 0.026, 0.028), 0.85, 0.38, wear=0.45, bare=(0.55, 0.55, 0.56), brushed=0.06, aniso=0.3, seed=1)
    M['steel'] = pbr('M_Steel_Parkerized', (0.06, 0.06, 0.062), 0.9, 0.48, wear=0.35, bare=(0.6, 0.6, 0.61), scratch=0.3, seed=2)
    M['brushed'] = pbr('M_Steel_Brushed', (0.45, 0.45, 0.46), 1.0, 0.25, wear=0.15, bare=(0.7, 0.7, 0.7), brushed=0.12, aniso=0.6, dirt=0.3, seed=3)
    M['chrome'] = pbr('M_Chrome_Nickel', (0.75, 0.75, 0.76), 1.0, 0.12, wear=0.05, scratch=0.15, dirt=0.25, seed=4)
    M['polymer'] = pbr('M_Polymer_Black', (0.018, 0.018, 0.019), 0.0, 0.62, wear=0.25, bare=(0.08, 0.08, 0.08), bare_metal=0.0, bare_rough=0.5, scratch=0.25, stipple=0.0, micro=0.5, seed=5)
    M['fde'] = pbr('M_Polymer_FDE', (0.19, 0.135, 0.08), 0.0, 0.6, wear=0.3, bare=(0.3, 0.23, 0.15), bare_metal=0.0, bare_rough=0.5, scratch=0.2, micro=0.5, seed=6)
    M['rubber'] = pbr('M_Rubber_Grip', (0.012, 0.012, 0.012), 0.0, 0.85, wear=0.1, bare=(0.04, 0.04, 0.04), bare_metal=0.0, bare_rough=0.7, scratch=0.05, stipple=0.9, micro=0.3, seed=7)
    M['carbon'] = pbr('M_CarbonFiber', (0.03, 0.03, 0.03), 0.0, 0.35, wear=0.1, bare=(0.1, 0.1, 0.1), bare_metal=0.0, carbon=True, coat=1.0, scratch=0.05, seed=8)
    M['brass'] = pbr('M_Brass', (0.78, 0.55, 0.22), 1.0, 0.25, wear=0.1, bare=(0.9, 0.7, 0.35), scratch=0.1, dirt=0.35, seed=9)
    M['copper'] = pbr('M_Copper_Coil', (0.85, 0.42, 0.25), 1.0, 0.22, wear=0.1, bare=(0.95, 0.6, 0.45), scratch=0.05, dirt=0.4, seed=10)
    M['bullet'] = pbr('M_Bullet_Copper', (0.72, 0.38, 0.22), 1.0, 0.3, wear=0.05, scratch=0.05, seed=11)
    M['engrave'] = pbr('M_Engraving_Fill', (0.75, 0.75, 0.72), 0.0, 0.5, wear=0.0, scratch=0.0, dirt=0.4, seed=12)
    M['dark'] = pbr('M_Black_Oxide', (0.01, 0.01, 0.011), 0.6, 0.5, wear=0.2, seed=13)
    return M

# ---------------------------------------------------------------- studio
def studio(theme='warm', floor=True, hdri_strength=0.35):
    sc = bpy.context.scene
    w = bpy.data.worlds.get("Studio") or bpy.data.worlds.new("Studio")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = _node(nt, 'ShaderNodeOutputWorld', 600, 0)
    env = _node(nt, 'ShaderNodeTexEnvironment', -300, 100)
    import os
    p = bpy.utils.system_resource('DATAFILES', path="studiolights/world")
    env.image = bpy.data.images.load(os.path.join(p, "interior.exr"), check_existing=True)
    bgE = _node(nt, 'ShaderNodeBackground', 0, 100)
    bgE.inputs['Strength'].default_value = hdri_strength
    nt.links.new(env.outputs['Color'], bgE.inputs['Color'])
    bgC = _node(nt, 'ShaderNodeBackground', 0, -100)
    bgC.inputs['Color'].default_value = (0.004, 0.0045, 0.005, 1)
    lp = _node(nt, 'ShaderNodeLightPath', 0, 300)
    mix = _node(nt, 'ShaderNodeMixShader', 300, 0)
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(bgE.outputs[0], mix.inputs[1]); nt.links.new(bgC.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    col = bpy.data.collections.get("_STUDIO") or bpy.data.collections.new("_STUDIO")
    if col.name not in sc.collection.children: sc.collection.children.link(col)
    for o in list(col.objects): bpy.data.objects.remove(o)
    def area(name, loc, rot, size, power, color, shape='RECTANGLE', sy=None):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color
        ld.shape = shape; ld.size = size
        if sy: ld.size_y = sy
        o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = [radians(a) for a in rot]
        o.visible_camera = False
        col.objects.link(o); return o
    rim = (0.45, 0.75, 1.0) if theme == 'cool' else ((1.0, 0.55, 0.25) if theme == 'warm' else (0.85, 0.4, 1.0))
    area("Key", (-1.2, -2.0, 2.0), (50, 0, -30), 1.6, 380, (1, 0.97, 0.92))
    area("Fill", (2.2, -1.5, 0.6), (75, 0, 55), 2.5, 70, (0.85, 0.9, 1.0))
    area("Rim", (0.6, 2.4, 1.4), (-60, 0, 170), 0.3, 700, rim, 'RECTANGLE', 3.0)
    area("Top", (0, 0, 2.6), (0, 0, 0), 3.0, 140, (1, 1, 1), 'RECTANGLE', 0.4)
    area("StripL", (-2.5, 0.8, 0.8), (80, 0, -110), 0.15, 260, rim, 'RECTANGLE', 2.5)
    if floor:
        mat = bpy.data.materials.get("M_Studio_Floor")
        if mat is None:
            mat = bpy.data.materials.new("M_Studio_Floor"); mat.use_nodes = True
            b = mat.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = (0.006, 0.0065, 0.007, 1)
            b.inputs['Roughness'].default_value = 0.32
        prof = [(-12, -0.5), (3.0, -0.5)] + [(3.0 + 1.2 * sin(radians(a)), -0.5 + 1.2 * (1 - cos(radians(a)))) for a in range(10, 91, 10)] + [(4.2, 5)]
        bm = bmesh.new()
        A = [bm.verts.new((-25, p[0], p[1])) for p in prof]
        B = [bm.verts.new((25, p[0], p[1])) for p in prof]
        for i in range(len(prof) - 1):
            bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new("Cyclorama"); bm.to_mesh(me); bm.free()
        cy = bpy.data.objects.new("Cyclorama", me); col.objects.link(cy)
        cy.data.materials.append(mat)
    return col

def render_settings(res=(1920, 1080), samples=256, fmt='JPEG'):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'GPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPTIX'
    except Exception: pass
    sc.cycles.max_bounces = 12
    sc.cycles.transmission_bounces = 12
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = fmt
    if fmt == 'JPEG': sc.render.image_settings.quality = 92
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.refresh_devices()
        for d in prefs.devices: d.use = (d.type == 'OPTIX')
    except Exception:
        pass

def weapon_bounds(root):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in root.children_recursive:
        if o.type != 'MESH' or o.hide_render: continue
        oe = o.evaluated_get(dg)
        pts = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        if max(abs(v) for p in pts for v in p) > 100.0:
            continue          # ignore boolean/bevel solver outliers (stray vertices far from the model)
        for w in pts:
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx

def camera(name, loc, target, lens=50, ortho=None, dof=None, fstop=2.8):
    cd = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'
    co = bpy.data.objects.get(name)
    if co is None:
        co = bpy.data.objects.new(name, cd)
        bpy.context.scene.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.dof.use_dof = dof is not None
    if dof is not None:
        cd.dof.focus_distance = dof; cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = co
    return co

def frame_cam(root, direction, lens=50, margin=1.12, ortho=False, aspect=16 / 9, up_bias=0.0):
    mn, mx = weapon_bounds(root)
    c = (mn + mx) / 2
    c.z += up_bias
    size = mx - mn
    d = Vector(direction).normalized()
    if ortho:
        # project extents onto camera plane
        q = d.to_track_quat('-Z', 'Y')
        right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0))
        pts = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
        wr = max(abs((p - c).dot(right)) for p in pts) * 2
        hr = max(abs((p - c).dot(up)) for p in pts) * 2
        sc = max(wr, hr * aspect) * margin
        return camera("Cam", c - d * 5, c, lens, ortho=sc)
    r = size.length / 2
    fov = 2 * math.atan(36 / 2 / lens) / aspect * 1.0
    fovv = 2 * math.atan((36 / aspect) / 2 / lens)
    dist = r / math.sin(fovv / 2) * 0.62 * margin
    return camera("Cam", c - d * dist, c, lens)


def aim_backdrop(direction):
    cy = bpy.data.objects.get("Cyclorama")
    if cy is None: return
    d = Vector(direction); d.z = 0
    if d.length < 1e-6: return
    d.normalize()
    cy.rotation_euler = (0, 0, math.atan2(-d.x, d.y))

def swap_materials(root, mat):
    for o in root.children_recursive:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            if mat is None:
                sl.link = 'DATA'
            else:
                sl.link = 'OBJECT'; sl.material = mat

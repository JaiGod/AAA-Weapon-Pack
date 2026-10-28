
# export_game.py - build Unreal-ready game assets from the high-poly master
# blender -b <weapon>.blend -P export_game.py -- <weapon> [texsize]
import bpy, bmesh, sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector, Matrix

NAMES = {"assault_rifle": "AR7_Vanguard", "shotgun": "SG12_Breacher", "minigun": "M6_Tempest", "laser_rifle": "LR9_Helios", "plasma_gun": "PX3_Nova",
         "pistol": "P9_Warden", "smg": "VX45_Viper", "sniper_rifle": "SR338_Longbow", "rocket_launcher": "RL84_Hammerfall",
         "combat_knife": "CK7_Fang", "katana": "KT1_Raijin", "orbital_cannon": "OX1_Zenith"}
argv = sys.argv[sys.argv.index("--") + 1:]
W = argv[0]; TEX = int(argv[1]) if len(argv) > 1 else 4096
NAME = NAMES[W]
SM = "SM_" + NAME
TDIR = os.path.join(ROOT, "exports", "textures", W); os.makedirs(TDIR, exist_ok=True)
sc = bpy.context.scene
vl = bpy.context.view_layer
t0 = time.time()
root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]

def tris(objs):
    n = 0
    for o in objs:
        for p in o.data.polygons: n += len(p.vertices) - 2
    return n

def is_glass(o):
    return any(sl.material and sl.material.get("glass") for sl in o.material_slots)

# ------------------------------------------------ 1. evaluate low-poly game meshes
old = bpy.data.collections.get("GAME_READY")
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
gcol = bpy.data.collections.new("GAME_READY"); sc.collection.children.link(gcol)
src = [o for o in root.children_recursive if o.type == 'MESH' and not o.get("decal")]
hp_tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in src:
    hp_tris += sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
saved = {}
for o in src:
    for m in o.modifiers:
        if m.type == 'BEVEL':
            saved[(o.name, m.name)] = m.segments
            m.segments = 1
            m.width = max(m.width * 0.8, 0.0003)
dg = bpy.context.evaluated_depsgraph_get()
groups = {}
for o in src:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    me.transform(o.matrix_world)
    g = "Glass" if is_glass(o) else o.get("grp", "body").capitalize()
    no = bpy.data.objects.new("tmp_" + o.name, me)
    gcol.objects.link(no)
    groups.setdefault(g, []).append(no)
for o in src:
    for m in o.modifiers:
        if m.type == 'BEVEL' and (o.name, m.name) in saved:
            m.segments = saved[(o.name, m.name)]; m.width = m.width / 0.8

def select_only(objs, active=None):
    for o in vl.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    vl.objects.active = active or objs[0]

game = {}
for g, objs in groups.items():
    select_only(objs)
    bpy.ops.object.join()
    ob = vl.objects.active
    ob.name = "%s_%s" % (SM, g); ob.data.name = ob.name
    # merge by distance lightly, keep custom normals
    game[g] = ob
print("STAT groups", list(game.keys()))
lod0 = [o for g, o in game.items() if g != "Glass"]

# ------------------------------------------------ 2. per-material copies for baking
matmap = {}
for o in lod0:
    for sl in o.material_slots:
        m = sl.material
        if m is None: continue
        if m.name not in matmap:
            c = m.copy(); c.name = m.name + "_BAKE"; matmap[m.name] = c
        sl.material = matmap[m.name]

# ------------------------------------------------ 3. UV atlas
select_only(lod0)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=0.0025)
bpy.ops.object.mode_set(mode='OBJECT')
print("STAT uv done %.0fs" % (time.time() - t0))

# ------------------------------------------------ 4. bake
sc.render.engine = 'CYCLES'
sc.cycles.device = 'GPU'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.refresh_devices()
    for d in prefs.devices: d.use = (d.type == 'OPTIX')
except Exception: pass
sc.render.bake.margin = 16
sc.render.bake.use_clear = True

def new_img(name, srgb=True, alpha=False):
    im = bpy.data.images.get(name)
    if im: bpy.data.images.remove(im)
    im = bpy.data.images.new(name, TEX, TEX, alpha=alpha, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im

def principled(m):
    out = next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) or next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    l = out.inputs['Surface'].links
    bs = l[0].from_node if l else None
    return out, bs

def set_target(im):
    for m in matmap.values():
        nt = m.node_tree
        n = nt.nodes.get("BAKE_TARGET") or nt.nodes.new('ShaderNodeTexImage')
        n.name = "BAKE_TARGET"; n.image = im
        nt.nodes.active = n

def emit_swap(sock_name):
    """route a principled input into an emission shader; return restore list"""
    rest = []
    for m in matmap.values():
        nt = m.node_tree
        out, bs = principled(m)
        if bs is None or bs.type != 'BSDF_PRINCIPLED': continue
        em = nt.nodes.new('ShaderNodeEmission'); em.name = "BAKE_EMIT"
        s = bs.inputs[sock_name]
        if s.links:
            nt.links.new(s.links[0].from_socket, em.inputs['Color'])
        else:
            v = s.default_value
            em.inputs['Color'].default_value = (v[0], v[1], v[2], 1) if hasattr(v, '__len__') else (v, v, v, 1)
        em.inputs['Strength'].default_value = 1.0
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        rest.append((nt, em, bs, out))
    return rest

def restore(rest):
    for nt, em, bs, out in rest:
        nt.nodes.remove(em)
        nt.links.new(bs.outputs[0], out.inputs['Surface'])

def bake(kind, im, samples):
    sc.cycles.samples = samples
    set_target(im)
    select_only(lod0)
    t = time.time()
    if kind in ('Base Color', 'Roughness', 'Metallic'):
        r = emit_swap(kind)
        bpy.ops.object.bake(type='EMIT')
        restore(r)
    elif kind == 'Emission':
        keep = []
        for m in matmap.values():
            out, bs = principled(m)
            if bs is not None and bs.type == 'BSDF_PRINCIPLED':
                s = bs.inputs['Emission Strength']
                keep.append((m, s.default_value, [l.from_socket for l in s.links]))
                for l in list(s.links): m.node_tree.links.remove(l)
                s.default_value = 1.0 if s.default_value > 0 or keep[-1][2] else 0.0
        bpy.ops.object.bake(type='EMIT')
        for m, v, ls in keep:
            out, bs = principled(m)
            bs.inputs['Emission Strength'].default_value = v
            for fs in ls: m.node_tree.links.new(fs, bs.inputs['Emission Strength'])
    elif kind == 'Normal':
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    elif kind == 'AO':
        bpy.ops.object.bake(type='AO')
    print("BAKED %s %.0fs" % (kind, time.time() - t))

imgs = {}
imgs['BaseColor'] = new_img("T_%s_BaseColor" % NAME, True); bake('Base Color', imgs['BaseColor'], 16)
imgs['Roughness'] = new_img("T_%s_R" % NAME, False); bake('Roughness', imgs['Roughness'], 8)
imgs['Metallic'] = new_img("T_%s_M" % NAME, False); bake('Metallic', imgs['Metallic'], 8)
imgs['AO'] = new_img("T_%s_AO" % NAME, False); bake('AO', imgs['AO'], 64)
imgs['Normal'] = new_img("T_%s_Normal" % NAME, False); bake('Normal', imgs['Normal'], 16)
has_emit = any(any(s.links or (s.default_value > 0) for s in [principled(m)[1].inputs['Emission Strength']]) for m in matmap.values() if principled(m)[1] is not None and principled(m)[1].type == 'BSDF_PRINCIPLED')
if has_emit:
    imgs['Emissive'] = new_img("T_%s_Emissive" % NAME, True); bake('Emission', imgs['Emissive'], 4)

def px(im):
    a = np.empty(TEX * TEX * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(TEX, TEX, 4)

def save(im, fname, fmt):
    sc.render.image_settings.file_format = fmt
    if fmt == 'JPEG': sc.render.image_settings.quality = 94
    if fmt == 'PNG': sc.render.image_settings.color_depth = '8'; sc.render.image_settings.compression = 100
    path = os.path.join(TDIR, fname)
    im.save_render(path)
    return path

files = {}
files['BaseColor'] = save(imgs['BaseColor'], "T_%s_BaseColor.jpg" % NAME, 'JPEG')
files['Normal'] = save(imgs['Normal'], "T_%s_Normal.png" % NAME, 'PNG')
orm = new_img("T_%s_ORM" % NAME, False)
o = np.ones((TEX, TEX, 4), np.float32)
o[:, :, 0] = px(imgs['AO'])[:, :, 0]; o[:, :, 1] = px(imgs['Roughness'])[:, :, 0]; o[:, :, 2] = px(imgs['Metallic'])[:, :, 0]
orm.pixels.foreach_set(o.ravel())
files['ORM'] = save(orm, "T_%s_ORM.jpg" % NAME, 'JPEG')
if 'Emissive' in imgs:
    files['Emissive'] = save(imgs['Emissive'], "T_%s_Emissive.jpg" % NAME, 'JPEG')
print("STAT textures", {k: os.path.getsize(v) // 1024 for k, v in files.items()})

# ------------------------------------------------ 5. final game material
fm = bpy.data.materials.new("M_%s" % NAME); fm.use_nodes = True
nt = fm.node_tree; bs = nt.nodes['Principled BSDF']
def tex(path, srgb, x, y):
    n = nt.nodes.new('ShaderNodeTexImage'); n.location = (x, y)
    n.image = bpy.data.images.load(path, check_existing=True)
    n.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return n
tb = tex(files['BaseColor'], True, -700, 300); nt.links.new(tb.outputs['Color'], bs.inputs['Base Color'])
to = tex(files['ORM'], False, -700, 0)
sep = nt.nodes.new('ShaderNodeSeparateColor'); sep.location = (-400, 0)
nt.links.new(to.outputs['Color'], sep.inputs[0])
nt.links.new(sep.outputs[1], bs.inputs['Roughness']); nt.links.new(sep.outputs[2], bs.inputs['Metallic'])
tn = tex(files['Normal'], False, -700, -300)
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-400, -300)
nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
if 'Emissive' in files:
    te = tex(files['Emissive'], True, -700, -600)
    nt.links.new(te.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 8.0
for ob in lod0:
    ob.data.materials.clear(); ob.data.materials.append(fm)
if "Glass" in game:
    gm = bpy.data.materials.new("M_%s_Glass" % NAME); gm.use_nodes = True
    b = gm.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.03
    game["Glass"].data.materials.clear(); game["Glass"].data.materials.append(gm)
for m in list(matmap.values()): bpy.data.materials.remove(m)

# ------------------------------------------------ 6. LODs + collision
allg = list(game.values())
lods = {0: allg}
for lvl, ratio in ((1, 0.5), (2, 0.22)):
    lods[lvl] = []
    for ob in allg:
        c = ob.copy(); c.data = ob.data.copy(); c.name = ob.name + "_LOD%d" % lvl; c.data.name = c.name
        gcol.objects.link(c)
        d = c.modifiers.new("Decimate", 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True
        select_only([c]); bpy.ops.object.modifier_apply(modifier="Decimate")
        lods[lvl].append(c)
ucx = []
def hull(name, verts):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    if len(vs) < 4: bm.free(); return None
    r = bmesh.ops.convex_hull(bm, input=vs)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose: bmesh.ops.delete(bm, geom=loose, context='VERTS')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); gcol.objects.link(o); o.display_type = 'WIRE'
    return o
k = 0
for g, ob in game.items():
    if g == "Glass": continue
    V = [v.co.copy() for v in ob.data.vertices]
    xs = [v.x for v in V]; x0, x1 = min(xs), max(xs)
    n = 5 if g == "Body" else 1
    for i in range(n):
        a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n
        chunk = [v for v in V if a - 1e-4 <= v.x <= b + 1e-4]
        h = hull("UCX_%s_%s_%02d" % (SM, "Body", k), chunk)
        if h: ucx.append(h); k += 1
for o in ucx:
    o.name = "UCX_%s_Body_%02d" % (SM, ucx.index(o))
# ------------------------------------------------ 7. export
FBX = os.path.join(ROOT, "exports", "fbx"); OBJ = os.path.join(ROOT, "exports", "obj")
os.makedirs(FBX, exist_ok=True); os.makedirs(OBJ, exist_ok=True)
def fbx(objs, path):
    select_only(objs)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, axis_forward='X', axis_up='Z',
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', use_tspace=True, use_mesh_modifiers=True,
                             path_mode='RELATIVE', bake_space_transform=False, add_leaf_bones=False)
fbx(lods[0] + ucx, os.path.join(FBX, SM + ".fbx"))
fbx(lods[1], os.path.join(FBX, SM + "_LOD1.fbx"))
fbx(lods[2], os.path.join(FBX, SM + "_LOD2.fbx"))
select_only(lods[0])
bpy.ops.wm.obj_export(filepath=os.path.join(OBJ, SM + ".obj"), export_selected_objects=True, forward_axis='X', up_axis='Z',
                      export_materials=True, path_mode='RELATIVE', export_triangulated_mesh=False)
print("EXPORTED")
# ------------------------------------------------ 8. stats + save
stats = {"weapon": W, "asset": SM, "parts": len([o for o in root.children_recursive if o.type == 'MESH']),
         "highpoly_tris": hp_tris, "lod0_tris": tris(lods[0]), "lod1_tris": tris(lods[1]), "lod2_tris": tris(lods[2]),
         "collision_hulls": len(ucx), "mesh_groups": list(game.keys()), "texture_size": TEX,
         "textures": {k: os.path.basename(v) for k, v in files.items()},
         "source_materials": sorted({sl.material.name for o in root.children_recursive if o.type == 'MESH' for sl in o.material_slots if sl.material}),
         "bake_time_s": round(time.time() - t0)}
json.dump(stats, open(os.path.join(ROOT, "documentation", "stats_%s.json" % W), "w"), indent=2)
print("STAT", json.dumps({k: stats[k] for k in ("lod0_tris", "lod1_tris", "lod2_tris", "highpoly_tris", "parts")}))
gcol.hide_render = True
for o in list(bpy.data.images):
    if o.users == 0: bpy.data.images.remove(o)
for im in imgs.values():
    pass
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

# w_export_rbx.py - weapon variant of t_export_rbx: moving parts keep their own MeshParts (glow/glass parts on a
# moving group are named Glow_<mat>__<grp> / Glass__<grp>), stray far-away vertices are culled, offset recorded.
# blender -b blender/towers/<name>.blend -P t_export_rbx.py -- <name> [texsize]
# Output: exports/roblox/<name>/<name>.fbx (one mesh per part group, each < 18k tris, shared UV atlas)
#         + SurfaceAppearance maps: <name>_Color.png (AO baked in), _Normal.png (OpenGL), _Metal.png, _Rough.png
#         + manifest.json (groups, glow colours, glass parts, size in metres)
import bpy, bmesh, sys, os, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
NAME = argv[0]
TEX = int(argv[1]) if len(argv) > 1 else 1024
MAXTRI = 17000
OUT = os.path.join(ROOT, "exports", "roblox", NAME); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
vl = bpy.context.view_layer
t0 = time.time()
root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def select_only(objs, active=None):
    for o in vl.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    vl.objects.active = active or objs[0]


def principled(m):
    out = next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) or next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    l = out.inputs['Surface'].links
    return out, (l[0].from_node if l else None)


def emissive(m):
    if m is None or not m.use_nodes: return None
    out, bs = principled(m)
    if bs is None or bs.type != 'BSDF_PRINCIPLED': return None
    s = bs.inputs['Emission Strength']
    if s.links or s.default_value > 0.5:
        c = bs.inputs['Emission Color'].default_value
        if m.name == 'M_Plasma': return (0.8, 0.4, 1.0)
        return (c[0], c[1], c[2])
    return None


# ------------------------------------------------ 1. evaluate meshes, sort into part groups
gcol = bpy.data.collections.new("RBX"); sc.collection.children.link(gcol)
src = [o for o in root.children_recursive if o.type == 'MESH' and not o.hide_render]
for o in src:
    for m in o.modifiers:
        if m.type == 'BEVEL':
            m.segments = max(1, min(m.segments, 2))
dg = bpy.context.evaluated_depsgraph_get()
groups, glow, glass = {}, {}, []
for o in src:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    me.transform(o.matrix_world)
    mat = o.material_slots[0].material if o.material_slots else None
    em = emissive(mat)
    mg = o.get("grp", "body")
    sfx = "" if mg in ("body", "scope", "belt") else "__" + mg.capitalize()
    if mat is not None and mat.get("glass"):
        g = "Glass" + sfx
    elif em is not None:
        g = "Glow_" + mat.name.replace("M_", "") + sfx
        glow[g] = em
    elif o.get("decal") and not sfx:
        g = "Decals"
    else:
        g = mg.capitalize()
    no = bpy.data.objects.new("tmp_" + o.name, me)
    gcol.objects.link(no)
    groups.setdefault(g, []).append(no)
parts = {}
for g, objs in groups.items():
    select_only(objs)
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = vl.objects.active
    ob.name = "%s_%s" % (NAME, g); ob.data.name = ob.name
    # weld + triangulate budget
    n = tris(ob)
    if n > MAXTRI:
        d = ob.modifiers.new("Dec", 'DECIMATE'); d.ratio = MAXTRI / n * 0.95; d.use_collapse_triangulate = True
        select_only([ob]); bpy.ops.object.modifier_apply(modifier="Dec")
    bm = bmesh.new(); bm.from_mesh(ob.data)
    far = [v for v in bm.verts if max(abs(c) for c in v.co) > 20.0]
    if far:
        bmesh.ops.delete(bm, geom=far, context='VERTS'); bm.to_mesh(ob.data); print("CULLED", g, len(far))
    bm.free()
    parts[g] = ob
print("STAT parts", {g: tris(o) for g, o in parts.items()})
solid = [o for g, o in parts.items() if not g.startswith("Glass") and not g.startswith("Glow_")]

# ------------------------------------------------ 2. bake copies of the materials
matmap = {}
for o in solid:
    for sl in o.material_slots:
        m = sl.material
        if m is None: continue
        if m.name not in matmap:
            c = m.copy(); c.name = m.name + "_BAKE"; matmap[m.name] = c
        sl.material = matmap[m.name]

# ------------------------------------------------ 3. one UV atlas across all solid parts
select_only(solid)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
print("STAT uv %.0fs" % (time.time() - t0))

# ------------------------------------------------ 4. bake
sc.render.engine = 'CYCLES'
sc.cycles.device = 'GPU'
sc.render.bake.margin = 8
sc.render.bake.use_clear = True


def new_img(name, srgb=True):
    im = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im


def set_target(im):
    for m in matmap.values():
        nt = m.node_tree
        n = nt.nodes.get("BAKE_TARGET") or nt.nodes.new('ShaderNodeTexImage')
        n.name = "BAKE_TARGET"; n.image = im
        nt.nodes.active = n


def emit_swap(sock):
    rest = []
    for m in matmap.values():
        nt = m.node_tree
        out, bs = principled(m)
        if bs is None or bs.type != 'BSDF_PRINCIPLED': continue
        em = nt.nodes.new('ShaderNodeEmission')
        s = bs.inputs[sock]
        if s.links:
            nt.links.new(s.links[0].from_socket, em.inputs['Color'])
        else:
            v = s.default_value
            em.inputs['Color'].default_value = (v[0], v[1], v[2], 1) if hasattr(v, '__len__') else (v, v, v, 1)
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        rest.append((nt, em, bs, out))
    return rest


def bake(kind, im, samples):
    sc.cycles.samples = samples
    set_target(im)
    select_only(solid)
    if kind in ('Base Color', 'Roughness', 'Metallic'):
        r = emit_swap(kind)
        bpy.ops.object.bake(type='EMIT')
        for nt, em, bs, out in r:
            nt.nodes.remove(em); nt.links.new(bs.outputs[0], out.inputs['Surface'])
    elif kind == 'Normal':
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    elif kind == 'AO':
        bpy.ops.object.bake(type='AO')
    print("BAKED", kind, "%.0fs" % (time.time() - t0))


imgs = {}
for k, sock, srgb, smp in (("Color", 'Base Color', True, 8), ("Rough", 'Roughness', False, 4), ("Metal", 'Metallic', False, 4),
                           ("AO", 'AO', False, 48), ("Normal", 'Normal', False, 8)):
    imgs[k] = new_img("%s_%s" % (NAME, k), srgb)
    bake(sock, imgs[k], smp)


def px(im):
    a = np.empty(TEX * TEX * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(TEX, TEX, 4)


# AO into colour (Roblox SurfaceAppearance has no AO slot)
c = px(imgs["Color"]); ao = px(imgs["AO"])[:, :, 0:1]
c[:, :, 0:3] *= (0.35 + 0.65 * ao)
imgs["Color"].pixels.foreach_set(c.ravel())


def save(im, fname):
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    sc.render.image_settings.color_mode = 'RGB'
    path = os.path.join(OUT, fname)
    im.save_render(path)
    return path


files = {k: save(imgs[k], "%s_%s.png" % (NAME, k)) for k in ("Color", "Normal", "Metal", "Rough")}

# ------------------------------------------------ 5. final material + export
fm = bpy.data.materials.new("M_%s" % NAME); fm.use_nodes = True
nt = fm.node_tree; bs = nt.nodes['Principled BSDF']
def tex(path, srgb):
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = bpy.data.images.load(path, check_existing=True)
    n.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return n
nt.links.new(tex(files["Color"], True).outputs['Color'], bs.inputs['Base Color'])
nt.links.new(tex(files["Rough"], False).outputs['Color'], bs.inputs['Roughness'])
nt.links.new(tex(files["Metal"], False).outputs['Color'], bs.inputs['Metallic'])
nm = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(tex(files["Normal"], False).outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
for o in solid:
    o.data.materials.clear(); o.data.materials.append(fm)
for g, o in parts.items():
    if g.startswith("Glass") or g.startswith("Glow_"):
        m = bpy.data.materials.new("M_%s_%s" % (NAME, g)); m.use_nodes = True
        col = glow.get(g, (0.8, 0.9, 1.0))
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1)
        o.data.materials.clear(); o.data.materials.append(m)
# re-centre: put the footprint centre at the origin, floor at z=0
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in parts.values():
    for v in o.data.vertices:
        mn = Vector(map(min, mn, v.co)); mx = Vector(map(max, mx, v.co))
off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
for o in parts.values():
    o.data.transform(__import__("mathutils").Matrix.Translation(-off))
select_only(list(parts.values()))
fbxp = os.path.join(OUT, NAME + ".fbx")
bpy.ops.export_scene.fbx(filepath=fbxp, use_selection=True, object_types={'MESH'}, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_ALL', global_scale=1.0, mesh_smooth_type='FACE', use_tspace=True,
                         path_mode='COPY', embed_textures=True, bake_space_transform=True, add_leaf_bones=False)
man = {"name": NAME, "size_m": [round(v, 3) for v in (mx - mn)], "parts": {g: tris(o) for g, o in parts.items()},
       "glow": {g: [round(x, 3) for x in c] for g, c in glow.items()}, "glass": "Glass" in parts,
       "offset": [round(v, 5) for v in off], "min": [round(v, 5) for v in mn], "max": [round(v, 5) for v in mx],
       "maps": {k: os.path.basename(v) for k, v in files.items()}, "seconds": round(time.time() - t0)}
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print("EXPORT DONE", json.dumps(man))

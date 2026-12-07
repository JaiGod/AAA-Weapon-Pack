"""Game-mesh build, 4K PBR bake and exports for the PULSAR MK-IX.
usage: python bake_export.py <weapon/blender/model.blend> [texture_size] [Name]
Outputs: textures/T_Pulsar_*.png, export/*.fbx, export/*.glb, blender/PULSAR_MK9_GameMesh_Baked.blend
"""
import bpy, bmesh, os, sys, time
from math import radians as rad

args = [a for a in sys.argv[1:] if not a.endswith("bake_export.py")]
SRC = args[0]
SIZE = int(args[1]) if len(args) > 1 else 4096
NAME = args[2] if len(args) > 2 else "Pulsar_MK9"
ROOT = os.environ.get("JK_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(SRC)))
TEX = os.path.join(ROOT, "textures"); EXP = os.path.join(ROOT, "export")
os.makedirs(TEX, exist_ok=True); os.makedirs(EXP, exist_ok=True)
t0 = time.time()


def log(*a):
    print("[%6.1fs]" % (time.time() - t0), *a, flush=True)


bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
sc.frame_set(1)
vl = bpy.context.view_layer
SIMPLE = {m.name[len("Pulsar_"):].lower(): m for m in bpy.data.materials if m.name.startswith("Pulsar_")}
parts = [o for o in bpy.data.objects if o.type == 'MESH' and "mat" in o and o.name != "FX_Spark"]
BAKED_KEYS = ("ceramic", "graphite", "alu", "rubber", "cyan", "core")

# ---------------------------------------------------------------- 1. modular exports (animated, simple PBR values)
def select_only(objs, active=None):
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = active or objs[0]


orig = {}
for o in parts:
    orig[o.name] = o.data.materials[0]
    o.data.materials[0] = SIMPLE[o["mat"]]
select_only(parts)
bpy.ops.export_scene.gltf(filepath=os.path.join(EXP, NAME.upper() + "_Modular.glb"), export_format='GLB', use_selection=True,
                          export_apply=True, export_animations=True, export_animation_mode='SCENE', export_yup=True,
                          export_extras=False, export_image_format='AUTO')
log("modular GLB done")
bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, NAME.upper() + "_Modular.fbx"), use_selection=True, use_mesh_modifiers=True,
                         mesh_smooth_type='FACE', bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                         add_leaf_bones=False, axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=False, object_types={'MESH'})
log("modular FBX done")
for o in parts:
    o.data.materials[0] = orig[o.name]

# ---------------------------------------------------------------- 2. joined game mesh
gcol = bpy.data.collections.new("GameMesh"); sc.collection.children.link(gcol)
dg = bpy.context.evaluated_depsgraph_get()
dups = []
for o in parts:
    if o["mat"] not in BAKED_KEYS:
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.transform(o.matrix_world)
    d = bpy.data.objects.new("tmp_" + o.name, me); gcol.objects.link(d); dups.append(d)
vl.update()
select_only(dups)
bpy.ops.object.join()
game = vl.objects.active; game.name = "SM_" + NAME; game.data.name = "SM_" + NAME
quads = sum(1 for p in game.data.polygons if len(p.vertices) == 4); ngon = sum(1 for p in game.data.polygons if len(p.vertices) > 4)
tri0 = sum(1 for p in game.data.polygons if len(p.vertices) == 3)
log("joined: verts", len(game.data.vertices), "faces", len(game.data.polygons), "quads", quads, "tris", tri0, "ngons", ngon)
# UVs
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=rad(66), island_margin=0.0015, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
log("UV unwrap done")
tm = game.modifiers.new("Triangulate", 'TRIANGULATE'); tm.quad_method = 'SHORTEST_DIAGONAL'; tm.keep_custom_normals = True
me = bpy.data.meshes.new_from_object(game.evaluated_get(bpy.context.evaluated_depsgraph_get()))
old = game.data; game.modifiers.clear(); game.data = me; bpy.data.meshes.remove(old); me.name = "SM_" + NAME
TRIS = len(game.data.polygons)
log("game mesh triangles:", TRIS, "verts:", len(game.data.vertices))

# ---------------------------------------------------------------- 3. bake
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
sc.render.bake.margin = 6; sc.render.bake.use_clear = True; sc.render.bake.use_selected_to_active = False
for o in vl.objects:
    o.hide_render = (o != game)
select_only([game])
mats = [m for m in game.data.materials if m]
img_nodes = {}


def target(img):
    for m in mats:
        n = img_nodes.get(m.name)
        if n is None:
            n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "BAKE_TARGET"; img_nodes[m.name] = n
        n.image = img
        m.node_tree.nodes.active = n
        for x in m.node_tree.nodes:
            x.select = (x == n)
        m.node_tree.update_tag(); m.update_tag()
    vl.update(); bpy.context.evaluated_depsgraph_get().update()


def route(sock_name):
    """Wire OUT_* reroute into an emission shader on every material; returns undo info."""
    undo = []
    for m in mats:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        prev = out.inputs[0].links[0].from_socket
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(nt.nodes[sock_name].outputs[0], em.inputs[0])
        nt.links.new(em.outputs[0], out.inputs[0])
        undo.append((nt, out, prev, em))
    return undo


def unroute(undo):
    for nt, out, prev, em in undo:
        nt.links.new(prev, out.inputs[0]); nt.nodes.remove(em)


def new_img(name, srgb):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return img


def save(img, fn):
    img.filepath_raw = os.path.join(TEX, fn); img.file_format = 'PNG'; img.save()
    log("saved", fn)


IMG = {}
for name, sock, srgb in (("BaseColor", "OUT_COLOR", True), ("Roughness", "OUT_ROUGH", False),
                         ("Metallic", "OUT_METAL", False), ("Emissive", "OUT_EMIT", True)):
    img = new_img("T_%s_%s" % (NAME, name), srgb)
    sc.cycles.samples = 2
    u = route(sock); target(img)
    bpy.ops.object.bake(type='EMIT')
    unroute(u)
    save(img, "T_%s_%s.png" % (NAME, name)); IMG[name] = img
img = new_img("T_%s_Normal" % NAME, False); target(img); sc.cycles.samples = 2
bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
save(img, "T_%s_Normal.png" % NAME); IMG["Normal"] = img
# AO is low-frequency: bake at half size, then upsample (keeps the bake practical on CPU)
img = bpy.data.images.new("T_%s_AO" % NAME, SIZE // 2, SIZE // 2, alpha=False); img.colorspace_settings.name = 'Non-Color'
target(img); sc.cycles.samples = 10
bpy.ops.object.bake(type='AO')
save(img, "T_%s_AO.png" % NAME); IMG["AO"] = img
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
_p = os.path.join(TEX, "T_%s_AO.png" % NAME)
Image.open(_p).convert("L").filter(ImageFilter.GaussianBlur(1.2)).resize((SIZE, SIZE), Image.LANCZOS).save(_p)

# packed ORM (R = AO, G = Roughness, B = Metallic) for UE5 / Unity HDRP mask workflows
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ch = [Image.open(os.path.join(TEX, "T_%s_%s.png" % (NAME, n))).convert("L") for n in ("AO", "Roughness", "Metallic")]
Image.merge("RGB", ch).save(os.path.join(TEX, "T_%s_ORM.png" % NAME))
orm = bpy.data.images.load(os.path.join(TEX, "T_%s_ORM.png" % NAME)); orm.colorspace_settings.name = 'Non-Color'
log("ORM packed")

# ---------------------------------------------------------------- 4. single baked material + game exports
gm = bpy.data.materials.new("MI_" + NAME); gm.use_nodes = True
nt = gm.node_tree; b = nt.nodes["Principled BSDF"]


def tex(img):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; return n


for i in (IMG["BaseColor"], IMG["Emissive"], IMG["Normal"]):
    i.source = 'FILE'; i.reload()
nt.links.new(tex(IMG["BaseColor"]).outputs[0], b.inputs["Base Color"])
sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tex(orm).outputs[0], sep.inputs[0])
nt.links.new(sep.outputs[1], b.inputs["Roughness"]); nt.links.new(sep.outputs[2], b.inputs["Metallic"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex(IMG["Normal"]).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
nt.links.new(tex(IMG["Emissive"]).outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6.0
# glTF occlusion: exporter reads the R channel of the same ORM texture through a "glTF Material Output" group
try:
    grp = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    grp.interface.new_socket("Occlusion", in_out='INPUT', socket_type='NodeSocketFloat')
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = grp
    nt.links.new(sep.outputs[0], gn.inputs[0])
except Exception as e:
    log("occlusion group skipped", e)
game.data.materials.clear(); game.data.materials.append(gm)
for p in game.data.polygons:
    p.material_index = 0
extras = [o for o in parts if o["mat"] in ("glass", "holo")]
for o in extras:
    o.data.materials[0] = SIMPLE[o["mat"]]
for o in vl.objects:
    o.hide_render = False
select_only([game] + extras, game)
bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, "SM_%s_Game.fbx" % NAME), use_selection=True, use_mesh_modifiers=True,
                         mesh_smooth_type='FACE', use_tspace=True, bake_anim=False, add_leaf_bones=False,
                         axis_forward='-Z', axis_up='Y', path_mode='AUTO', object_types={'MESH'})
log("game FBX done")
bpy.ops.export_scene.gltf(filepath=os.path.join(EXP, "SM_%s_Game.glb" % NAME), export_format='GLB', use_selection=True,
                          export_apply=True, export_animations=False, export_yup=True, export_image_format='JPEG',
                          export_jpeg_quality=92, export_tangents=False)
log("game GLB done")
# keep the baked asset in its own .blend (textures referenced relatively)
for o in parts:
    if o not in extras:
        o.hide_viewport = True; o.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", NAME.upper() + "_GameMesh_Baked.blend"), relative_remap=True)
with open(os.path.join(EXP, "stats.txt"), "w") as f:
    f.write("game_mesh_triangles=%d\ngame_mesh_vertices=%d\nmodular_parts=%d\ntexture_size=%d\n" % (TRIS, len(game.data.vertices), len(parts), SIZE))
log("ALL DONE tris", TRIS)

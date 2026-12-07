"""Studio render setup for the PULSAR MK-IX: three-point lighting, dark sci-fi backdrop, 5 cameras.
usage: python render_rifle.py [width] [samples] [cam1,cam2,...]
"""
import bpy, os, sys
from math import radians as rad
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
BLEND = os.path.join(ROOT, "blender", "PULSAR_MK9_EnergyRifle.blend")
args = [a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".py")]
W = int(args[0]) if args else 1920
SAMPLES = int(args[1]) if len(args) > 1 else 64
ONLY = args[2].split(",") if len(args) > 2 else None
OUTDIR = os.path.join(ROOT, "renders" if W >= 1600 else "preview")

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
if "Studio" not in bpy.data.collections:
    st = bpy.data.collections.new("Studio"); sc.collection.children.link(st)
    # world: near-black with a faint blue lift
    w = bpy.data.worlds.new("SciFi_Dark"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.004, 0.007, 0.013, 1); bg.inputs[1].default_value = 1.0
    # floor: dark satin deck that picks up the cyan glow
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.175))
    fl = bpy.context.active_object; fl.name = "Studio_Floor"
    for c in fl.users_collection: c.objects.unlink(fl)
    st.objects.link(fl)
    m = bpy.data.materials.new("M_Studio_Floor"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.0016, 0.002, 0.003, 1); b.inputs["Roughness"].default_value = 0.34; b.inputs["Metallic"].default_value = 0.0
    fl.data.materials.append(m)

    def area(name, loc, target, power, color, size):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color; ld.size = size
        ob = bpy.data.objects.new(name, ld); st.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return ob
    area("Light_Key", (0.9, 1.6, 1.5), (0.05, 0, 0.03), 105, (1.0, 0.96, 0.92), 1.2)
    area("Light_Fill", (-1.2, -1.7, 0.7), (0.05, 0, 0.03), 40, (0.55, 0.75, 1.0), 2.0)
    area("Light_Rim", (-1.3, 0.5, 1.3), (0.05, 0, 0.05), 170, (0.25, 0.75, 1.0), 0.8)
    area("Light_Kicker", (1.5, -0.9, 0.2), (0.2, 0, 0.05), 45, (0.4, 0.8, 1.0), 0.8)
    area("Light_Top", (0.05, 0.0, 1.8), (0.05, 0, 0.0), 22, (1, 1, 1), 1.2)

    def cam(name, loc, target, lens):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.05
        ob = bpy.data.objects.new(name, cd); st.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    C = (0.065, 0, 0.012)
    cam("Cam_LeftProfile", (0.065, 2.05, 0.012), C, 70)
    cam("Cam_RightProfile", (0.065, -2.05, 0.012), C, 70)
    cam("Cam_FrontPerspective", (1.45, 0.62, 0.20), (0.12, 0, 0.02), 60)
    cam("Cam_RearPerspective", (-1.40, 0.85, 0.30), (0.02, 0, 0.02), 60)
    cam("Cam_Hero", (1.02, 1.22, 0.50), (0.07, 0, 0.005), 62)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
sc.render.resolution_x = W; sc.render.resolution_y = int(W * 9 / 16); sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
sc.render.threads_mode = 'AUTO'
try:    # bloom on the emissives
    tree = bpy.data.node_groups.new("Pulsar_Bloom", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = tree.nodes.new("CompositorNodeRLayers"); gl = tree.nodes.new("CompositorNodeGlare"); go = tree.nodes.new("NodeGroupOutput")
    try:
        gl.inputs["Type"].default_value = 'Bloom'
    except Exception:
        gl.glare_type = 'BLOOM'
    for k, v in (("Threshold", 1.6), ("Strength", 0.55), ("Size", 0.45), ("Saturation", 1.3)):
        if k in gl.inputs:
            gl.inputs[k].default_value = v
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"]); tree.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group = tree
    print("BLOOM on")
except Exception as e:
    print("BLOOM skipped:", e)
for f in range(1, 49):          # advance the sim so sparks/vents/pulses are mid-cycle
    sc.frame_set(f)
os.makedirs(OUTDIR, exist_ok=True)
names = {"Cam_LeftProfile": "01_left_profile", "Cam_RightProfile": "02_right_profile", "Cam_FrontPerspective": "03_front_perspective",
         "Cam_RearPerspective": "04_rear_perspective", "Cam_Hero": "05_hero"}
for cn, fn in names.items():
    if ONLY and not any(o in fn for o in ONLY):
        continue
    sc.camera = bpy.data.objects[cn]
    sc.render.filepath = os.path.join(OUTDIR, fn + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fn)
if W >= 1600 or ONLY == ['none']:
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)

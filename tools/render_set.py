
# render_set.py: blender -b <weapon>.blend -P render_set.py -- <weapon> [shots...]
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector

CFG = {
    "assault_rifle": dict(theme='warm', hero=(0.35, 1, -0.22), front=(-0.9, 0.6, -0.12), detail=((0.03, -0.012, 0.005), (0.25, 1, -0.32), 0.30), title="AR-7 VANGUARD"),
    "shotgun": dict(theme='warm', hero=(0.35, 1, -0.22), front=(-0.9, 0.6, -0.12), detail=((0.06, -0.016, 0.02), (0.2, 1, -0.28), 0.34), title="SG-12 BREACHER"),
    "minigun": dict(theme='cool', hero=(0.5, -1, -0.32), front=(-0.9, 0.55, -0.15), detail=((0.70, 0.0, 0.0), (-0.75, 0.62, -0.22), 0.42), title="M6 TEMPEST"),
    "laser_rifle": dict(theme='cool', hero=(0.35, 1, -0.22), front=(-0.9, 0.6, -0.12), detail=((0.37, 0.0, 0.045), (0.2, 1, -0.3), 0.30), title="LR-9 HELIOS"),
    "plasma_gun": dict(theme='violet', hero=(0.35, 1, -0.22), front=(-0.9, 0.6, -0.12), detail=((0.06, 0.0, 0.055), (0.25, 1, -0.3), 0.38), title="PX-3 NOVA"),
}

def override_mat(kind):
    name = "OVR_" + kind
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    if kind == 'clay':
        bs.inputs['Base Color'].default_value = (0.42, 0.42, 0.43, 1); bs.inputs['Roughness'].default_value = 0.55
        bev = nt.nodes.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value = 0.0008
        nt.links.new(bev.outputs['Normal'], bs.inputs['Normal'])
    else:
        out = nt.nodes['Material Output']
        bs.inputs['Base Color'].default_value = (0.045, 0.05, 0.055, 1); bs.inputs['Roughness'].default_value = 0.5
        wf = nt.nodes.new('ShaderNodeWireframe'); wf.use_pixel_size = True; wf.inputs['Size'].default_value = 1.0
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.0, 0.6, 1.0, 1); em.inputs['Strength'].default_value = 3.0
        ms = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(wf.outputs[0], ms.inputs[0]); nt.links.new(bs.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], out.inputs['Surface'])
    return m

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    w = argv[0]
    shots = argv[1:] or ["hero", "side", "front", "detail", "clay", "wire"]
    cfg = CFG[w]
    out = os.path.join(ROOT, "renders", w); os.makedirs(out, exist_ok=True)
    root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]
    mn, mx = weapon_bounds(root)
    studio(cfg['theme'])
    cy = bpy.data.objects.get("Cyclorama")
    if cy: cy.location.z = mn.z - 0.10 + 0.5
    render_settings((1920, 1080), 192)
    sc = bpy.context.scene
    vl = sc.view_layers[0]
    for s in shots:
        swap_materials(root, None)
        cam = None
        if s == "hero":
            cam = frame_cam(root, cfg['hero'], 70, margin=1.02)
        elif s == "side":
            cam = frame_cam(root, (0, 1, 0), 50, margin=1.08, ortho=True)
        elif s == "front":
            cam = frame_cam(root, cfg['front'], 45, margin=1.0)
        elif s == "detail":
            tgt, d, dist = cfg['detail']
            d = Vector(d).normalized()
            cam = camera("Cam", Vector(tgt) - d * dist, tgt, 100, dof=dist, fstop=4.0)
        elif s == "clay":
            swap_materials(root, override_mat('clay'))
            cam = frame_cam(root, cfg['hero'], 70, margin=1.02)
        elif s == "wire":
            swap_materials(root, override_mat('wire'))
            cam = frame_cam(root, (0, 1, 0), 50, margin=1.08, ortho=True)
        bpy.context.view_layer.update(); aim_backdrop(cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)))
        sc.render.filepath = os.path.join(out, "%s_%s.jpg" % (w, s))
        bpy.ops.render.render(write_still=True)
        print("RENDERED", s)
    swap_materials(root, None)

main()

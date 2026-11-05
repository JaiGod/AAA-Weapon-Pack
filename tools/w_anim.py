# w_anim.py - rig + animate a weapon master (.blend) for fire / reload, render a preview clip, save anim.json
# blender -b blender/<weapon>.blend -P w_anim.py -- <weapon> [render: 1|0]
# - Moving parts are tagged with a "grp" (so the Roblox export splits them into their own MeshParts) and parented
#   to an ANIM_<grp> empty at the part's pivot. Fire / Reload clips are keyframed on those empties.
# - anim.json (exports/roblox/<weapon>/anim.json) holds the same clips + pivots for the game to replay.
import bpy, sys, os, json, math, shutil, fnmatch
sys.path.insert(0, os.path.dirname(__file__))
from wlib import *
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
W = argv[0]
RENDER = (argv[1] != "0") if len(argv) > 1 else True
FPS = 30
sc = bpy.context.scene
root = [o for o in bpy.data.objects if o.name.startswith("WPN_") and o.type == 'EMPTY'][0]

# ----------------------------------------------------------------------------- the moves
# groups: grp -> object name patterns (existing grp tags are kept: mag, pump, barrels, rocket, cell, dish ...)
# pivot: "center" (bbox centre of the group) or "bore" (barrel axis, for rotating bolts / spinning barrel packs)
# tracks: (grp, "loc"|"rot"|"scl", axis 0/1/2, [(seconds, value)])  metres / degrees; "gun" = the whole weapon
SLIDE = ["Slide", "Slide_Backplate", "Rear_Sight", "Rear_Dot_*", "Front_Sight", "Front_Dot", "Mark_Slide_*", "Extractor", "Striker_Indicator", "Optic_Plate", "Optic_Screw_*"]
TILT = lambda t0, t1, t2, t3, deg=22: ("gun", "rot", 0, [(t0, 0), (t1, deg), (t2, deg), (t3, 0)])
MAG = lambda t0, t1, t2, t3, d=-0.17: ("mag", "loc", 2, [(t0, 0), (t1, d), (t2, d), (t3, 0)])
SPEC = {
    "pistol": {"groups": {"slide": SLIDE, "trigger": ["Trigger", "Trigger_Safety"]},
               "fire": {"len": 0.16, "tracks": [("slide", "loc", 0, [(0, 0), (0.035, -0.024), (0.13, 0)]), ("trigger", "loc", 0, [(0, 0), (0.02, -0.003), (0.1, 0)])]},
               "reload": {"len": 1.5, "tracks": [TILT(0, 0.18, 1.15, 1.4), MAG(0.12, 0.35, 0.7, 0.95),
                                                ("slide", "loc", 0, [(0, -0.024), (1.0, -0.024), (1.08, -0.026), (1.16, 0)])]},
               "preview": ["fire", "fire", "fire", "reload"]},
    "assault_rifle": {"groups": {"bolt": ["Bolt_Carrier", "Cam_Pin", "Extractor"], "charge": ["Charging_Handle"], "trigger": ["Trigger"]},
                      "fire": {"len": 0.1, "tracks": [("bolt", "loc", 0, [(0, 0), (0.03, -0.055), (0.09, 0)]), ("trigger", "loc", 0, [(0, 0), (0.015, -0.003), (0.07, 0)])]},
                      "reload": {"len": 2.1, "tracks": [TILT(0, 0.2, 1.75, 2.0), MAG(0.2, 0.45, 1.0, 1.3, -0.22),
                                                       ("charge", "loc", 0, [(1.45, 0), (1.58, -0.065), (1.7, 0)]),
                                                       ("bolt", "loc", 0, [(1.45, 0), (1.58, -0.06), (1.7, 0)])]},
                      "preview": ["fire"] * 6 + ["reload"]},
    "smg": {"groups": {"bolt": ["Bolt", "Charging_Knob"], "trigger": ["Trigger"]},
            "fire": {"len": 0.075, "tracks": [("bolt", "loc", 0, [(0, 0), (0.025, -0.035), (0.07, 0)])]},
            "reload": {"len": 1.8, "tracks": [TILT(0, 0.2, 1.45, 1.7), MAG(0.15, 0.38, 0.85, 1.1, -0.2),
                                             ("bolt", "loc", 0, [(1.2, 0), (1.32, -0.05), (1.42, 0)])]},
            "preview": ["fire"] * 8 + ["reload"]},
    "shotgun": {"groups": {"bolt": ["Bolt_Face"], "shell": ["Port_Shell_hull", "Port_Shell_head"], "trigger": ["Trigger"]},
                "fire": {"len": 0.7, "tracks": [("pump", "loc", 0, [(0.12, 0), (0.28, -0.09), (0.46, 0)]), ("bolt", "loc", 0, [(0.12, 0), (0.28, -0.08), (0.46, 0)]),
                                               ("shell", "loc", 1, [(0.2, 0), (0.34, -0.12), (0.35, 0)]), ("shell", "loc", 2, [(0.2, 0), (0.34, 0.06), (0.35, 0)]),
                                               ("gun", "rot", 1, [(0, 0), (0.04, -7), (0.2, 0)])]},
                "reload": {"len": 1.6, "tracks": [("gun", "rot", 0, [(0, 0), (0.2, -28), (1.3, -28), (1.55, 0)]),
                                                 ("shell", "loc", 2, [(0.3, -0.07), (0.5, 0), (0.6, -0.07), (0.8, 0), (0.9, -0.07), (1.1, 0)])]},
                "preview": ["fire", "fire", "reload"]},
    "sniper_rifle": {"groups": {"bolt": ["Bolt", "Bolt_Handle", "Bolt_Knob", "Bolt_Shroud", "Cocking_Indicator"], "trigger": ["Trigger"]},
                     "pivots": {"bolt": "bore"},
                     "fire": {"len": 1.3, "tracks": [("gun", "rot", 1, [(0, 0), (0.05, -9), (0.35, 0)]),
                                                    ("bolt", "rot", 0, [(0.35, 0), (0.5, -65), (0.95, -65), (1.1, 0)]),
                                                    ("bolt", "loc", 0, [(0.5, 0), (0.65, -0.1), (0.8, -0.1), (0.95, 0)])]},
                     "reload": {"len": 2.2, "tracks": [TILT(0, 0.2, 1.8, 2.1), MAG(0.2, 0.45, 1.0, 1.3),
                                                      ("bolt", "rot", 0, [(1.3, 0), (1.42, -65), (1.75, -65), (1.85, 0)]),
                                                      ("bolt", "loc", 0, [(1.42, 0), (1.52, -0.1), (1.65, 0)])]},
                     "preview": ["fire", "fire", "reload"]},
    "minigun": {"groups": {}, "pivots": {"barrels": "center"},
                "spin": {"barrels": {"axis": 0, "rps": 8, "spinup": 0.35}},
                "fire": {"len": 0.6, "tracks": [("barrels", "rot", 0, [(0, 0), (0.6, 1440)])], "linear": True},
                "reload": {"len": 2.6, "tracks": [("gun", "rot", 0, [(0, 0), (0.3, 15), (2.2, 15), (2.5, 0)])]},
                "preview": ["fire", "fire", "fire", "fire", "reload"]},
    "rocket_launcher": {"groups": {"rocket": ["Warhead", "Warhead_Band", "Fuze_*", "Mark_Warhead"]},
                        "fire": {"len": 0.5, "tracks": [("rocket", "loc", 0, [(0, 0), (0.12, 1.6)]), ("rocket", "scl", 0, [(0.11, 1), (0.12, 0.001)]),
                                                       ("gun", "rot", 1, [(0, 0), (0.05, -10), (0.4, 0)]), ("gun", "loc", 0, [(0, 0), (0.05, -0.06), (0.4, 0)])]},
                        "reload": {"len": 2.4, "tracks": [("rocket", "scl", 0, [(0, 0.001), (0.5, 0.001), (0.51, 1)]), ("rocket", "loc", 0, [(0.5, 0.45), (1.6, 0)]),
                                                         ("gun", "rot", 0, [(0, 0), (0.3, -20), (1.9, -20), (2.3, 0)])]},
                        "preview": ["fire", "reload"]},
    "laser_rifle": {"groups": {"charge": ["Charge_Seg_*"]},
                    "fire": {"len": 0.22, "tracks": [("gun", "rot", 1, [(0, 0), (0.03, -3), (0.2, 0)]), ("charge", "loc", 0, [(0, 0), (0.03, -0.006), (0.18, 0)])]},
                    "reload": {"len": 2.0, "tracks": [TILT(0, 0.2, 1.6, 1.9, 25), ("cell", "loc", 2, [(0.25, 0), (0.5, -0.13), (1.0, -0.13), (1.35, 0)]),
                                                     ("cell", "loc", 0, [(0.25, 0), (0.5, -0.04), (1.0, -0.04), (1.35, 0)])]},
                    "preview": ["fire"] * 4 + ["reload"]},
    "plasma_gun": {"groups": {"rings": ["Accel_Ring_*", "Accel_Winding_*", "Containment_Ring_*", "Ring_Winding_*"]},
                   "pivots": {"rings": "bore"},
                   "spin": {"rings": {"axis": 0, "rps": 1.5, "spinup": 0.6}},
                   "fire": {"len": 0.45, "tracks": [("rings", "rot", 0, [(0, 0), (0.45, 240)]), ("gun", "rot", 1, [(0, 0), (0.05, -5), (0.35, 0)])], "linear": True},
                   "reload": {"len": 2.2, "tracks": [TILT(0, 0.25, 1.8, 2.1, 18), ("rings", "rot", 0, [(0, 0), (2.2, -720)])]},
                   "preview": ["fire"] * 3 + ["reload"]},
    "orbital_cannon": {"groups": {}, "spin": {"dish": {"axis": 2, "rps": 0.25, "spinup": 1}},
                       "fire": {"len": 1.2, "tracks": [("dish", "rot", 2, [(0, 0), (1.2, 120)]), ("gun", "loc", 0, [(0, 0), (0.06, -0.12), (0.8, 0)])]},
                       "reload": {"len": 2.0, "tracks": [("dish", "rot", 2, [(0, 0), (2.0, -360)])]},
                       "preview": ["fire", "fire", "reload"]},
    "combat_knife": {"groups": {},
                     "fire": {"len": 0.45, "tracks": [("gun", "rot", 2, [(0, 0), (0.1, 40), (0.25, -75), (0.45, 0)]), ("gun", "rot", 0, [(0, 0), (0.25, 30), (0.45, 0)])]},
                     "preview": ["fire", "fire", "fire"]},
    "katana": {"groups": {},
               "fire": {"len": 0.6, "tracks": [("gun", "rot", 1, [(0, 0), (0.15, -60), (0.35, 70), (0.6, 0)]), ("gun", "rot", 2, [(0, 0), (0.35, -25), (0.6, 0)])]},
               "preview": ["fire", "fire", "fire"]},
}
spec = SPEC[W]

# ----------------------------------------------------------------------------- 1. tag + pivot rigs
meshes = [o for o in root.children_recursive if o.type == 'MESH']
for g, pats in spec.get("groups", {}).items():
    for o in meshes:
        if any(fnmatch.fnmatchcase(o.name, p) for p in pats):
            o["grp"] = g


def bounds(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            if max(abs(v) for v in w) > 100: continue
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx


barrel = bpy.data.objects.get("Barrel") or bpy.data.objects.get("Inner_Barrel") or bpy.data.objects.get("Cannon_Barrel")
used = set(t[0] for c in ("fire", "reload") if c in spec for t in spec[c]["tracks"]) - {"gun"}
rigs = {}
pivots = {}
for g in sorted(used):
    objs = [o for o in meshes if o.get("grp") == g and not o.hide_render]
    if not objs:
        print("WARN no parts for", g); continue
    mn, mx = bounds(objs)
    piv = (mn + mx) / 2
    if spec.get("pivots", {}).get(g) == "bore" and barrel:
        bmn, bmx = bounds([barrel])
        piv = Vector((piv.x, (bmn.y + bmx.y) / 2, (bmn.z + bmx.z) / 2))
    name = "ANIM_" + g
    e = bpy.data.objects.get(name)
    if e is None:
        e = bpy.data.objects.new(name, None)
        sc.collection.objects.link(e)
        e.empty_display_size = 0.03
    e.animation_data_clear()
    e.parent = root
    e.matrix_world = Matrix.Translation(piv)
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent != e:
            mw = o.matrix_world.copy()
            o.parent = e
            o.matrix_parent_inverse = e.matrix_world.inverted()
            o.matrix_world = mw
    rigs[g] = e
    pivots[g] = [round(v, 5) for v in piv]
bpy.context.view_layer.update()

# ----------------------------------------------------------------------------- 2. keyframe the preview timeline
for e in list(rigs.values()) + [root]:
    e.animation_data_clear()
rest = {e: (e.location.copy(), e.rotation_euler.copy(), e.scale.copy()) for e in list(rigs.values()) + [root]}


def key(e, ch, axis, frame, v):
    l, r, s = rest[e]
    if ch == "loc":
        e.location[axis] = l[axis] + v; e.keyframe_insert("location", index=axis, frame=frame)
    elif ch == "rot":
        e.rotation_euler[axis] = r[axis] + math.radians(v); e.keyframe_insert("rotation_euler", index=axis, frame=frame)
    else:
        e.scale = (s[0] * v, s[1] * v, s[2] * v); e.keyframe_insert("scale", frame=frame)


t = 0.0
marks = []
for clip in spec["preview"]:
    c = spec[clip]
    marks.append((clip, t))
    for g, ch, axis, keys in c["tracks"]:
        e = root if g == "gun" else rigs.get(g)
        if e is None: continue
        acc = 0.0
        if ch == "rot" and c.get("linear"):
            # keep spinning parts continuous across repeats
            acc = math.degrees(e.rotation_euler[axis] - rest[e][1][axis])
        for (kt, v) in keys:
            key(e, ch, axis, 1 + round((t + kt) * FPS), v + acc)
    t += c["len"] + (0.25 if clip == "fire" and c["len"] > 0.3 else (0.08 if clip == "fire" else 0.5))
end = 1 + round((t + 0.3) * FPS)
for e in list(rigs.values()) + [root]:
    ad = e.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:   # Blender 5 layered actions
            fcs = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            spin = any(fc.data_path == "rotation_euler" and spec[cl].get("linear") for cl in ("fire",) if cl in spec)
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR' if spin else 'BEZIER'
                kp.easing = 'EASE_IN_OUT'
sc.frame_start, sc.frame_end = 1, end
sc.render.fps = FPS
for name, tt in marks:
    sc.timeline_markers.new(name.upper(), frame=1 + round(tt * FPS))

# ----------------------------------------------------------------------------- 3. save master + anim.json
bak = os.path.join(ROOT, "blender", "backup_pre_anim"); os.makedirs(bak, exist_ok=True)
src = bpy.data.filepath
if not os.path.exists(os.path.join(bak, os.path.basename(src))):
    shutil.copy2(src, os.path.join(bak, os.path.basename(src)))
for e in list(rigs.values()) + [root]:
    l, r, s = rest[e]
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
OUT = os.path.join(ROOT, "exports", "roblox", W); os.makedirs(OUT, exist_ok=True)
clips = {k: {"len": spec[k]["len"], "linear": bool(spec[k].get("linear")), "tracks": [list(t) for t in spec[k]["tracks"]]} for k in ("fire", "reload") if k in spec}
json.dump({"weapon": W, "pivots_world": pivots, "spin": spec.get("spin", {}), "clips": clips, "units": "metres/degrees, blender axes (X fwd, Y left, Z up)"},
          open(os.path.join(OUT, "anim.json"), "w"), indent=1)
print("ANIM SAVED", W, "frames", end, "groups", list(rigs))

# ----------------------------------------------------------------------------- 4. preview clip (Eevee) + key stills
if RENDER:
    studio('warm')
    mn, mx = weapon_bounds(root)
    cy = bpy.data.objects.get("Cyclorama")
    if cy: cy.location.z = mn.z - 0.08 + 0.5
    d = (0.45, 1, -0.3)
    frame_cam(root, d, 50, margin=1.35)
    aim_backdrop(d)
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            sc.render.engine = eng; break
        except Exception:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    RD = os.path.join(ROOT, "renders", W, "anim"); os.makedirs(RD, exist_ok=True)
    try:
        sc.render.image_settings.media_type = 'VIDEO'   # Blender 5+
    except Exception:
        pass
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'
    sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    sc.render.filepath = os.path.join(RD, W + "_anim.mp4")
    bpy.ops.render.render(animation=True)
    # stills at interesting moments for the contact sheet
    try:
        sc.render.image_settings.media_type = 'IMAGE'
    except Exception:
        pass
    sc.render.image_settings.file_format = 'JPEG'
    picks = []
    for name, tt in marks:
        if name == "reload":
            picks += [tt + 0.3, tt + spec["reload"]["len"] * 0.55]
        elif not picks:
            picks += [tt, tt + spec["fire"]["len"] * 0.35]
    for i, pt in enumerate(picks[:4]):
        sc.frame_set(1 + round(pt * FPS))
        sc.render.filepath = os.path.join(RD, "k%d.jpg" % i)
        bpy.ops.render.render(write_still=True)
    print("ANIM RENDERED", W)
print("ANIM DONE", W)

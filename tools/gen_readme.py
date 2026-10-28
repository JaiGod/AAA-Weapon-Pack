
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = [
 ("minigun", "JK-M6 \"Tempest\"", "Heavy Rotary Minigun", "7.62x51mm, electrically driven, 6 barrels",
  ["Six-barrel rotating cluster with flower-profile barrel clamps", "Fluted rotor housing, perforated top heat shield", "16-fin electric drive motor, gearbox and cabling",
   "Feeder/delinker with sprocket; **every 7.62 cartridge and M13 link modeled** along the belt", "Olive-drab ammo can with stencils, spade grips, arming switch with LEDs, pintle mount"]),
 ("laser_rifle", "LR-9 \"Helios\"", "Directed-Energy Laser Rifle", "Class IV laser, 9.6 MJ power cell",
  ["Glass energy containment chamber with pulsing core and copper coil", "Copper induction coil, heat-sink fin stack, slotted emitter with lens", "Inset illuminated cyan energy conduits",
   "Cooling vents with angled fins over heat glow", "Removable hex power cell in a carbon-fibre bay, holographic optic with emissive reticle"]),
 ("plasma_gun", "PX-3 \"Nova\"", "Heavy Plasma Cannon", "Magnetically contained plasma",
  ["Plasma reactor with animated plasma core inside a glass vessel", "Chrome magnetic containment rings with dense copper windings", "Five-ring accelerator barrel and tri-prong energy emitter with glowing tips",
   "12-fin heat sink, side vents, twin glowing coolant tanks with lines", "Emissive charge display, hazard striping, warning labels"]),
 ("assault_rifle", "AR-7 \"Vanguard\"", "Modern Assault Rifle", "5.56x45mm NATO, 14.5\" barrel",
  ["Open dust cover reveals the bolt carrier, cam pin and extractor", "Free-float handguard with 35 M-LOK slots and full-length Picatinny rail",
   "Flip-up iron sights (aperture + hooded post), three-port muzzle brake with heat discolouration", "Curved 30-round magazine, collapsible stock, angled foregrip, weapon light",
   "Engraved markings, SAFE/SEMI/AUTO selector, takedown pins, mag release fence"]),
 ("shotgun", "SG-12 \"Breacher\"", "Pump-Action Combat Shotgun", "12 gauge, 3\" chamber, 18.5\" barrel",
  ["Perforated heat shield, breaching muzzle with crenellated teeth", "Ribbed sliding pump with action bars, magazine tube and knurled cap",
   "Side-saddle (6) and stock carrier (5): **every 12 ga shell modeled**", "Shell visible in the loading port, ghost-ring rear + fibre-optic front sight",
   "Tactical pistol-grip stock with rubber panel and grooved recoil pad"]),
 ("sniper_rifle", "SR-338 \"Longbow\"", "Bolt-Action Precision Rifle", ".338 Lapua Magnum, 24.5\" fluted barrel",
  ["Round receiver with open ejection port, **polished bolt with lug raceways**, shroud, red cocking indicator and tactical bolt knob",
   "Heavy barrel with **six machined flutes** and a three-port muzzle brake with heat discolouration",
   "5-25x56 scope: objective and ocular glass, **knurled elevation turret**, windage/parallax turrets, ribbed magnification ring, two rings on Picatinny",
   "Aluminium chassis with octagonal M-LOK forend (45 slots), detachable 5-round magazine, flat-face trigger",
   "Skeletonized folding stock with adjustable cheek riser, monopod, recoil pad and a **folded bipod** with extensions and rubber feet"]),
 ("rocket_launcher", "RL-84 \"Hammerfall\"", "Shoulder-Fired Rocket Launcher", "84 mm recoilless, HEAT round loaded",
  ["Olive-drab launch tube with **carbon-fibre wrap**, clamp bands, sling swivels and stencilled markings",
   "Flared rear **venturi** with throat cone and struts, sooty interior",
   "**HEAT warhead loaded in the muzzle**: ogive, yellow HE band, stand-off fuze probe with brass tip",
   "Side-mounted optical sight with glass, rubber eyecup and knurled range dial, plus flip-up backup irons",
   "Fire-control housing with pistol grip, cocking lever, red safety, vertical foregrip and rubber shoulder rest"]),
 ("smg", "VX-45 \"Viper\"", "Suppressed Submachine Gun", ".45 ACP, 25-round magazine",
  ["Machined upper with ejection port showing the **chrome bolt**, side flutes and non-reciprocating charging knob",
   "Integrated **mini reflex sight** with tinted glass and an emissive red dot, plus flip-up irons on a full-length rail",
   "Octagonal M-LOK handguard and a **knurl-grooved suppressor** with wrench flats",
   "Straight 25-round magazine with witness holes, ambidextrous S-1-F selector, engraved markings",
   "Collapsing chrome rod stock with cheek rest, butt plate and rubber pad"]),
 ("pistol", "P-9 \"Warden\"", "Striker-Fired Service Pistol", "9x19mm, 17-round magazine",
  ["Nitride slide with **angled front and rear serrations**, top chamfers and an optics-ready cut with cover plate",
   "**Gold TiN barrel** visible through the ejection port and at the muzzle",
   "Night sights with **green tritium inserts** (emissive)",
   "Polymer frame with stippled grip panel, accessory rail, beavertail, trigger safety blade, slide stop and takedown levers",
   "Flush magazine with extended baseplate, engraved slide and frame markings"]),
 ("combat_knife", "CK-7 \"Fang\"", "Fixed-Blade Combat Knife", "7\" clip-point blade, DLC-coated steel",
  ["**Lofted blade cross-sections**: flat grind to a true edge, distal taper, clip point, unsharpened ricasso",
   "Fuller and thumb jimping cut into the spine; DLC coating worn back to bright steel at the edges",
   "Black-oxide guard with finger hook and ferrule",
   "Textured OD G10 scales with **finger grooves**, Torx scale bolts and a lined lanyard hole on a full tang",
   "Crenellated glass-breaker pommel"]),
 ("katana", "KT-1 \"Raijin\"", "Katana", "70.5 cm blade, 1.8 cm sori",
  ["Blade lofted along a **true curvature (sori)** with shinogi ridge, peaked mune and a rounded kissaki",
   "**Procedural hamon** (temper line) and forging grain in the steel shader",
   "Brass habaki, seppa washers and an iron tsuba with sukashi openings",
   "Samegawa (ray skin) handle with **counter-wound flat silk ito** forming the diamond windows",
   "Gold menuki shaped as thunderbolts (Raijin, the thunder god), fuchi, kashira and a bamboo mekugi peg"]),
 ("orbital_cannon", "OX-1 \"Zenith\"", "Orbital Satellite Laser Cannon", "Directed-energy strike satellite, 3.4 m span",
  ["Hexagonal spacecraft bus wrapped in **crinkled gold MLI foil** with longerons and white end plates",
   "Laser cannon with 13-fin cooling stack, four capacitor banks with **glowing energy bands**, copper conduits and a focusing crystal",
   "Two solar-array wings (six panels) with a **procedural solar-cell grid**",
   "Power module with radiators and heat pipes, four main engines and RCS thruster blocks",
   "Gimballed high-gain antenna dish with feed horn, star trackers and a targeting sensor ball"]),
]
def st(w):
    s = json.load(open(os.path.join(R, "documentation", "stats_%s.json" % w)))
    try: s.update(json.load(open(os.path.join(R, "documentation", "dims_%s.json" % w))))
    except Exception: pass
    return s
S = {w: st(w) for w, *_ in W}
def img(p, w=None, alt=""):
    return '<img src="%s"%s alt="%s">' % (p, (' width="%s"' % w) if w else "", alt)
L = []
a = L.append
a('<p align="center">' + img("renders/group/banner.jpg", "100%", "Jaking Armory AAA Weapon Pack") + '</p>')
a('')
a('<h1 align="center">Jaking Armory &mdash; AAA Weapon Pack</h1>')
a('<p align="center"><b>Twelve detailed, realistic, game-ready weapons built in Blender</b><br>Rotary Minigun &bull; Laser Rifle &bull; Plasma Cannon &bull; Assault Rifle &bull; Combat Shotgun &bull; Precision Rifle<br>Rocket Launcher &bull; Submachine Gun &bull; Pistol &bull; Combat Knife &bull; Katana &bull; Orbital Laser Satellite</p>')
a('<p align="center">')
for b in ("Blender-5.2-orange?logo=blender&logoColor=white", "Render-Cycles%20GPU-blue", "Textures-4K%20PBR-green", "Engine-Unreal%20Ready-black?logo=unrealengine",
          "Formats-.blend%20%7C%20FBX%20%7C%20OBJ-informational", "License-MIT%20%2F%20CC%20BY%204.0-lightgrey"):
    a('  <img src="https://img.shields.io/badge/%s">' % b)
a('</p>')
a('')
a('## Overview')
a('')
a('A portfolio-grade weapon pack: six modern firearms (assault rifle, shotgun, precision rifle, SMG, pistol, rocket launcher), a heavy rotary minigun, two melee weapons (combat knife, katana) and three sci-fi energy weapons (laser rifle, plasma cannon and an orbital laser satellite), all with believable engineering. '
  'Every model is built at **real-world scale** from hundreds of individually modeled parts (pins, screws, springs of copper coil, cartridges, shells), shaded with '
  '**layered procedural PBR materials** (edge wear, scratches, cavity dirt, heat discolouration, carbon fibre, emissive energy), and shipped as an '
  '**Unreal-ready game asset**: optimized low-poly meshes, a shared UV atlas, **4K baked texture sets** (BaseColor / Normal / ORM / Emissive), 3 LODs and `UCX_` collision.')
a('')
a('The entire pack is generated by Python scripts in [`tools/`](tools) &mdash; a reusable hard-surface toolkit plus a one-command pipeline that builds, renders, bakes and exports everything.')
a('')
a('| | Weapon | Class | LOD0 tris | Parts |')
a('|---|---|---|---:|---:|')
for w, name, cls, cal, feats in W:
    a('| %s | [%s](#%s) | %s | %s | %d |' % (img("renders/%s/%s_hero.jpg" % (w, w), 160), name.replace('"', ''), w.replace("_", "-"), cls, format(S[w]["lod0_tris"], ","), S[w]["parts"]))
a('')
a('<p align="center">' + img("renders/group/armory_rack.jpg", "100%", "Armory rack") + '</p>')
a('')
a('---')
a('')
a('# Weapon Showcase')
for w, name, cls, cal, feats in W:
    s = S[w]
    a('')
    a('<a id="%s"></a>' % w.replace("_", "-"))
    a('## %s &mdash; %s' % (name, cls))
    a('')
    a(img("renders/%s/%s_hero.jpg" % (w, w), "100%", name + " hero"))
    a('')
    a('<table><tr>')
    a('<td width="33%%">%s<br><sub>Side (orthographic)</sub></td>' % img("renders/%s/%s_side.jpg" % (w, w), None, "side"))
    a('<td width="33%%">%s<br><sub>Front three-quarter</sub></td>' % img("renders/%s/%s_front.jpg" % (w, w), None, "front"))
    a('<td width="33%%">%s<br><sub>Close-up detail</sub></td>' % img("renders/%s/%s_detail.jpg" % (w, w), None, "detail"))
    a('</tr><tr>')
    a('<td>%s<br><sub>Clay (high-poly)</sub></td>' % img("renders/%s/%s_clay.jpg" % (w, w), None, "clay"))
    a('<td>%s<br><sub>Wireframe</sub></td>' % img("renders/%s/%s_wire.jpg" % (w, w), None, "wire"))
    a('<td>%s<br><sub>Turntable</sub></td>' % img("renders/%s/%s_turntable.gif" % (w, w), None, "turntable"))
    a('</tr></table>')
    a('')
    a('**%s** &middot; %s' % (cls, cal))
    a('')
    for f in feats: a('- ' + f)
    a('')
    a('<details><summary><b>Technical specifications</b></summary>')
    a('')
    a('| Spec | Value |')
    a('|---|---|')
    if "length_m" in s: a('| Dimensions (L x W x H) | %.2f x %.2f x %.2f m |' % (s["length_m"], s["width_m"], s["height_m"]))
    a('| High-poly triangles | %s |' % format(s["highpoly_tris"], ","))
    a('| LOD0 / LOD1 / LOD2 triangles | %s / %s / %s |' % (format(s["lod0_tris"], ","), format(s["lod1_tris"], ","), format(s["lod2_tris"], ",")))
    a('| Modeled parts | %d |' % s["parts"])
    a('| Source materials | %d |' % len(s["source_materials"]))
    a('| Game material | 1 (+ glass) |' if "Glass" in s["mesh_groups"] else '| Game material | 1 |')
    a('| Texture set | %d x %d: %s |' % (s["texture_size"], s["texture_size"], ", ".join(s["textures"].keys())))
    a('| Mesh groups | %s |' % ", ".join("`SM_..._%s`" % g for g in s["mesh_groups"]))
    a('| Collision | %d `UCX_` convex hulls |' % s["collision_hulls"])
    a('| Exports | `.blend`, `.fbx` (LOD0-2), `.obj` |')
    a('| Target platform | PC / current-gen consoles, Unreal Engine 5 |')
    a('')
    a('</details>')
    a('')
    a(img("renders/%s/%s_textures.jpg" % (w, w), "100%", "texture breakdown"))
    a('<sub>Texture breakdown: BaseColor &middot; Normal &middot; AO &middot; Roughness &middot; Metallic%s</sub>' % (" &middot; Emissive" if "Emissive" in s["textures"] else ""))
    a('')
    a('---')
a('')
a('# Lineup & Scale')
a('')
a('<p align="center">' + img("renders/group/lineup.jpg", "100%", "lineup") + '</p>')
a('')
a('<sub>All handheld weapons at true scale with a 1 m scale bar. The OX-1 Zenith satellite (3.4 m span) is shown in its own section.</sub>')
a('')
a('# Development Process')
a('')
a('Shown on the AR-7. Every weapon goes through the same automated pipeline.')
a('')
a('<table><tr>')
for k, t in (("1_blockout", "1. Blockout"), ("2_highpoly", "2. High poly")):
    a('<td width="50%%">%s<br><sub>%s</sub></td>' % (img("renders/assault_rifle/assault_rifle_process_%s.jpg" % k, None, t), t))
a('</tr><tr>')
for k, t in (("3_lowpoly", "3. Low poly / retopology"), ("4_uv", "4. UV mapping (shared atlas)")):
    a('<td>%s<br><sub>%s</sub></td>' % (img("renders/assault_rifle/assault_rifle_process_%s.jpg" % k, None, t), t))
a('</tr><tr>')
a('<td>%s<br><sub>5. Baked 4K textures on the game mesh</sub></td>' % img("renders/assault_rifle/assault_rifle_process_5_baked.jpg", None, "baked"))
a('<td>%s<br><sub>6. Final render</sub></td>' % img("renders/assault_rifle/assault_rifle_hero.jpg", None, "final"))
a('</tr></table>')
a('')
a('| Stage | How |')
a('|---|---|')
a('| Blockout | primary silhouettes from extruded 2D profiles and revolved lathe profiles |')
a('| High poly | boolean cuts (Manifold solver), angle-limited bevels with harden normals, weighted normals, hundreds of detail parts |')
a('| Retopology / low poly | bevels reduced to 1 segment, booleans applied, decals removed, parts merged per moving group |')
a('| UV mapping | smart project + average island scale + packed atlas shared across all meshes of a weapon |')
a('| Texturing | layered procedural shader baked on the GPU to BaseColor, Normal, AO, Roughness, Metallic, Emissive at 4K |')
a('| Final renders | Cycles GPU (OptiX), AgX colour management, studio cyclorama, softbox + strip lights |')
a('')
a('# Technical Summary')
a('')
a('| Weapon | Dimensions (m) | High poly | LOD0 | LOD1 | LOD2 | Parts | Textures |')
a('|---|---|---:|---:|---:|---:|---:|---|')
for w, name, *_ in W:
    s = S[w]
    dim = ("%.2f x %.2f x %.2f" % (s["length_m"], s["width_m"], s["height_m"])) if "length_m" in s else "-"
    a('| %s | %s | %s | %s | %s | %s | %d | 4K %s |' % (name.replace('"', ''), dim, format(s["highpoly_tris"], ","), format(s["lod0_tris"], ","), format(s["lod1_tris"], ","), format(s["lod2_tris"], ","), s["parts"], " / ".join(s["textures"].keys())))
a('')
a('# Unreal Engine Ready')
a('')
a('Not imported into Unreal for this project, but prepared exactly as if shipping to UE5:')
a('')
a('- Real-world scale, **+X forward / +Z up**, pivots at the grip (minigun: rotor axis; knife and katana: the guard; satellite: centre of the bus)')
a('- Unreal naming: `SM_` meshes, `UCX_` collision hulls, `T_` textures, `M_` materials')
a('- **ORM channel packing** (R = AO, G = Roughness, B = Metallic) to plug straight into a UE material')
a('- 3 LODs per weapon, separate meshes for animated parts (magazine, pump, barrel cluster, belt, power cell, rocket, scope, antenna dish, solar arrays) and glass')
a('')
a('Step-by-step import settings: [`documentation/unreal_import_guide.md`](documentation/unreal_import_guide.md)')
a('')
a('# Repository Structure')
a('')
a('```')
a('AAA-Weapon-Pack/')
a('├── README.md')
a('├── LICENSE')
a('├── blender/            # .blend masters (high poly + GAME_READY collection)')
a('│   ├── minigun.blend  laser_rifle.blend  plasma_gun.blend  assault_rifle.blend  shotgun.blend  sniper_rifle.blend')
a('│   ├── rocket_launcher.blend  smg.blend  pistol.blend  combat_knife.blend  katana.blend  orbital_cannon.blend')
a('├── exports/')
a('│   ├── fbx/            # SM_<Name>.fbx (LOD0 + UCX), SM_<Name>_LOD1.fbx, SM_<Name>_LOD2.fbx')
a('│   ├── obj/            # SM_<Name>.obj + .mtl')
a('│   └── textures/       # <weapon>/T_<Name>_BaseColor | _Normal | _ORM | _Emissive (4096 px)')
a('├── renders/            # <weapon>/ hero, side, front, detail, clay, wire, process, textures, turntable GIF')
a('│   └── group/          # banner, armory rack, lineup')
a('├── documentation/      # design notes, material breakdown, optimization notes, UE import guide, stats')
a('└── tools/              # Python source: hard-surface toolkit, weapon builders, render/bake/export pipeline')
a('```')
a('')
a('# Rebuild Everything From Source')
a('')
a('Requires Blender 5.2 (Cycles, an NVIDIA GPU recommended).')
a('')
a('```bash')
a('python tools/pipeline.py build render group export process turntable')
a('```')
a('')
a('| Script | Purpose |')
a('|---|---|')
a('| `tools/wlib.py` | hard-surface toolkit: lathe, prism, fillet, pipes, Picatinny, booleans, procedural PBR materials, studio |')
a('| `tools/w_*.py` | one builder per weapon |')
a('| `tools/render_set.py` | hero / side / front / detail / clay / wireframe renders |')
a('| `tools/render_group.py` | banner, armory rack and lineup |')
a('| `tools/export_game.py` | low-poly, UVs, 4K bakes, ORM pack, LODs, UCX, FBX/OBJ export, stats |')
a('| `tools/process.py` | development-stage renders and texture breakdown sheets |')
a('| `tools/turntable.py` | 24-frame turntables encoded to GIF (pure-Python LZW) |')
a('')
a('# Documentation')
a('')
a('- [Design notes](documentation/design_notes.md)')
a('- [Material breakdown](documentation/material_breakdown.md)')
a('- [Optimization notes](documentation/optimization_notes.md)')
a('- [Unreal import guide](documentation/unreal_import_guide.md)')
a('')
a('# License')
a('')
a('Code in `tools/` is MIT licensed. 3D models, textures and renders are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) &mdash; free to use with credit to **Jaineil Rana / Jaking Company**. '
  'All weapon names, brands and markings are fictional.')
a('')
a('<p align="center"><sub>A <b>Jaking Company</b> production &middot; made by <a href="https://github.com/jaineil32624">Jaineil Rana</a></sub></p>')
open(os.path.join(R, "README.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("README written", len(L))

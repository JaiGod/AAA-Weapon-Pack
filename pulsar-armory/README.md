<p align="center"><img src="pulsar-mk9/renders/05_hero.jpg" width="100%" alt="PULSAR MK-IX energy rifle"></p>

# Pulsar Armory &mdash; JaKing Studios

Nine modular sci-fi energy weapons from the year 2150, modelled in Blender 5.3 entirely with Python. Every weapon shares one design language (ceramic armour plates over a graphite-titanium chassis, brushed-aluminium hardware, glowing plasma conduits and a windowed reactor) and comes in eight colour schemes, including Christmas and Halloween editions.

**3D viewer:** open `index.html` (GitHub Pages: `https://jaigod.github.io/AAA-Weapon-Pack/pulsar-armory/` once this folder is on `main`). Pick an item, pick a colour scheme, orbit, toggle the baked game mesh.

| | Weapon | Class | Parts | Game-mesh tris | Textures |
|---|---|---|---:|---:|---:|
| <img src="pulsar-mk9/renders/05_hero.jpg" width="200" alt=""> | **PULSAR MK-IX** | Energy assault rifle | 159 | 59,454 | 4K |
| <img src="nova-p7/renders/05_hero.jpg" width="200" alt=""> | **NOVA P-7** | Energy sidearm | 56 | 21,864 | 2K |
| <img src="strix-s9/renders/05_hero.jpg" width="200" alt=""> | **STRIX S-9** | Compact energy SMG | 61 | 29,916 | 2K |
| <img src="hammer-sg8/renders/05_hero.jpg" width="200" alt=""> | **HAMMER SG-8** | Triple-emitter scatter shotgun | 73 | 32,064 | 2K |
| <img src="lance-r12/renders/05_hero.jpg" width="200" alt=""> | **LANCE R-12** | Long-range rail rifle | 104 | 41,734 | 2K |
| <img src="titan-rl4/renders/05_hero.jpg" width="200" alt=""> | **TITAN RL-4** | Plasma rocket launcher | 59 | 31,400 | 2K |
| <img src="vortex-m6/renders/05_hero.jpg" width="200" alt=""> | **VORTEX M-6** | Rotary plasma minigun | 47 | 24,584 | 2K |
| <img src="zenith-oc1/renders/05_hero.jpg" width="200" alt=""> | **ZENITH OC-1** | Orbital strike cannon satellite | 64 | 20,452 | 2K |
| <img src="bastion-t3/renders/05_hero.jpg" width="200" alt=""> | **BASTION T-3** | Triple-barrel defence turret | 74 | 38,408 | 2K |

## What each weapon folder contains

| Folder | Contents |
|---|---|
| `blender/` | `<NAME>.blend` (modular parts in collections, procedural PBR materials, 120-frame animation, studio lights and five cameras), `<NAME>_GameMesh_Baked.blend`, plus colour-scheme variants such as `_Christmas.blend` |
| `export/` | `SM_<Name>_Game.fbx/.glb` (single triangulated mesh, one material, baked textures) and `<NAME>_Modular.fbx/.glb` (separate animated parts) |
| `textures/` | `T_<Name>_BaseColor`, `_Normal`, `_Roughness`, `_Metallic`, `_AO`, `_Emissive`, packed `_ORM` (R=AO, G=Roughness, B=Metallic) and the hologram read-out |
| `renders/` | Cycles renders: left profile and hero for every weapon (five angles for the PULSAR rifle), plus hero shots of colour variants |

## Colour schemes

Arctic (white / cyan, the baked default), Crimson, Desert, Toxic, Royal, Solar, **Christmas** (red and white candy-stripe armour, green frame, gold hardware, snowflake emblem) and **Halloween** (orange and black hazard-stripe armour, purple metal, green core, jack-o'-lantern emblem).

<img src="pulsar-mk9/renders/05_hero_christmas.jpg" width="49%" alt="">
<img src="pulsar-mk9/renders/05_hero_crimson.jpg" width="49%" alt="">
<img src="pulsar-mk9/renders/05_hero_halloween.jpg" width="49%" alt="">
<img src="nova-p7/renders/05_hero_royal.jpg" width="49%" alt="">
<img src="strix-s9/renders/05_hero_solar.jpg" width="49%" alt="">
<img src="hammer-sg8/renders/05_hero_toxic.jpg" width="49%" alt="">
<img src="lance-r12/renders/05_hero_desert.jpg" width="49%" alt="">
<img src="titan-rl4/renders/05_hero_halloween.jpg" width="49%" alt="">
<img src="vortex-m6/renders/05_hero_christmas.jpg" width="49%" alt="">
<img src="zenith-oc1/renders/05_hero_crimson.jpg" width="49%" alt="">
<img src="bastion-t3/renders/05_hero_halloween.jpg" width="49%" alt="">

Build any weapon in any scheme:

```
JK_SKIN=halloween blender -b -P src/build_titan_launcher.py
blender -b -P src/render_weapon.py -- titan-rl4/blender/TITAN_RL4_RocketLauncher_Halloween.blend 1920 64
blender -b -P src/bake_export.py -- titan-rl4/blender/TITAN_RL4_RocketLauncher_Halloween.blend 4096 Titan_RL4
```

`src/jk_kit.py` is the shared toolkit: PBR material builder (edge wear, grain, energy pulses), quad primitives, bevel + weighted-normal finishing, boolean cut-outs, and sub-assemblies (reactor, picatinny rail, grips, louvres, hologram, muzzle particles).

## Engine notes

- **Unreal Engine 5:** import `SM_<Name>_Game.fbx`; BaseColor and Emissive as sRGB, Normal as normal map, ORM with sRGB off (R to AO, G to Roughness, B to Metallic). Multiply Emissive by 5 to 20.
- **Unity HDRP:** same FBX with the HDRP/Lit shader; build the mask map from Metallic (R), AO (G) and inverted Roughness (A).
- **VR:** the game meshes are 22k to 60k triangles with a single material each.

## Honest limits

- Geometry is procedural hard-surface: quad-dominant with n-gon caps on extruded profiles, finished with bevel and weighted-normal modifiers. It has not been hand-retopologised or sculpted, and UVs are automatic (Smart UV Project), so texel density is uneven.
- The PULSAR rifle is baked at 4K (AO baked at 2K and upsampled); the other eight are baked at 2K. Rebake at 4096 with the command above if needed.
- Baked textures and exports are the Arctic scheme. Other schemes ship as `.blend` files and renders, and as live recolours in the web viewer (the viewer does not show the holiday stripes or emblems).
- Energy-pulse and particle effects live in the `.blend` (Cycles shader animation and a particle system); they are not part of the FBX.

## Music credit (website)

Gustav Holst, "Mars, the Bringer of War" from *The Planets* (1916), performed by the United States Air Force Heritage of America Band. Public-domain composition and US government recording, streamed from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Holst-_mars.ogg). No AI-generated music.

&copy; Jaineil Rana &middot; JaKing Studios

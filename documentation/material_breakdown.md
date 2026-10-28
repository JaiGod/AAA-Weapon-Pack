# Material Breakdown

Every surface uses one procedural PBR shader (`wlib.pbr`) with parameters per material. Because it is procedural, it renders at any resolution and is **baked to 4K texture sets** for the game meshes.

## Shader layers (in order)
1. **Base layer**: base colour with a large-scale overlay noise for subtle colour variation
2. **Edge wear**: edge mask from `Bevel node normal · geometric normal`, broken up with noise, reveals the bare substrate (metal under paint, lighter polymer under scuffs)
3. **Scratches**: three sets of stretched noise streaks at different angles, masked into patches; affect colour slightly and roughness strongly
4. **Cavity dirt**: local ambient occlusion darkens and roughens crevices
5. **Micro surface**: high-frequency bump, optional stipple (Voronoi) for grips, brushed-metal anisotropic streaks
6. **Rounded edges**: the Bevel shader node feeds the normal, giving low-poly geometry soft highlights that bake into the normal map
7. **Heat discolouration** (barrels): object-space gradient through straw -> bronze -> purple -> blue temper colours
8. **Carbon fibre**: twill weave from two banded wave textures selected by a checker, under a clear coat

## Material library
| Material | Used for | Metal | Roughness | Notes |
|---|---|---|---|---|
| `M_Gunmetal_Anodized` | receivers, rails, housings | 0.85 | 0.38 | anisotropic brushed streaks, edge wear to bright aluminium |
| `M_Steel_Parkerized` | pins, tubes | 0.9 | 0.48 | |
| `M_Steel_Brushed` | triggers | 1.0 | 0.25 | strong brushing |
| `M_Chrome_Nickel` | bolt carrier, tie rods, rings | 1.0 | 0.12 | |
| `M_*_Barrel` | barrels, muzzle devices | 0.9-0.95 | 0.32-0.42 | heat discolouration gradient |
| `M_Polymer_Black` / `M_Polymer_FDE` | furniture, magazines | 0 | 0.6 | scuffs to lighter polymer |
| `M_Rubber_Grip` | grips, pads | 0 | 0.85 | stipple texture |
| `M_CarbonFiber` | laser bay plates, cheek rest | 0 | 0.35 | twill weave + clear coat |
| `M_Brass`, `M_Bullet_Copper` | cartridges, shells | 1.0 | 0.25-0.3 | |
| `M_Copper_Coil` | induction coils, windings | 1.0 | 0.22 | |
| `M_OD_Paint` | minigun motor, ammo can | 0.15 | 0.55 | heavy chipping to steel |
| `M_SG12_Cerakote` | shotgun receiver | 0.25 | 0.5 | painted coating, wear to steel |
| `M_LR9_WhitePaint` | laser armour shells | 0 | 0.36 | chips to aluminium |
| `M_PX3_Graphite` / `M_PX3_Orange` | plasma body / accents | 0.35 / 0 | 0.42 / 0.4 | painted coatings |
| `M_Energy_*`, `M_Plasma_*` | glowing parts | - | - | emissive; plasma uses distorted noise colour ramp |
| `M_RL84_OliveDrab`, `M_SR338_Cerakote` | launcher tube, rifle chassis | 0 / 0.2 | 0.52-0.62 | painted coatings worn to metal |
| `M_P9_Barrel_TiN` | pistol barrel | 1.0 | 0.28 | gold titanium-nitride |
| `M_CK7_DLC_Steel`, `M_CK7_G10` | knife blade / scales | 0.9 / 0 | 0.30 / 0.64 | coating worn at edges / stippled fibreglass |
| `M_KT1_Tamahagane` | katana blade | 1.0 | 0.11-0.36 | custom shader: object-space hamon, forging grain |
| `M_KT1_Samegawa`, `M_KT1_Ito_Silk` | katana handle | 0 | 0.62 / 0.72 | ray-skin stipple / silk wrap |
| `M_OX1_MLI_Gold_Foil` | satellite bus | 1.0 | 0.12-0.32 | custom shader: crinkle bump from noise + Voronoi creases |
| `M_OX1_Solar_Cells` | solar arrays | 0.25-1.0 | 0.12-0.35 | Brick-texture cell grid with silver busbars, clear coat |
| `M_*_Glass` | chambers, lenses, optic | - | 0.02 | transmission 1.0, exported as a separate glass mesh |

## Baked texture set (per weapon, 4096 x 4096)
| Texture | Format | Contents |
|---|---|---|
| `T_<Name>_BaseColor` | JPG (sRGB) | albedo including wear, dirt, heat tint |
| `T_<Name>_Normal` | PNG (linear, OpenGL/+Y) | bevel-rounded edges, micro bump, stipple, scratches |
| `T_<Name>_ORM` | JPG (linear) | **R** = ambient occlusion, **G** = roughness, **B** = metallic (Unreal channel packing) |
| `T_<Name>_Emissive` | JPG (sRGB) | glow mask/colour (sci-fi weapons and fibre optic) |

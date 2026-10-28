# Optimization Notes

## High-poly master -> game mesh
The `.blend` files contain the high-poly master (live modifiers) **and** a `GAME_READY` collection with the optimized assets.

| Step | What happens |
|---|---|
| Bevel reduction | every Bevel modifier drops to 1 segment (with harden normals) - silhouettes keep their chamfers, the rounded look comes from the normal map |
| Booleans applied | all cuts (M-LOK slots, vents, ports) applied to clean geometry |
| Decal removal | raised engraving meshes are excluded from game meshes (they exist in the high-poly renders) |
| Merge by group | parts are joined into a few meshes by function: `Body`, plus moving parts (`Mag`, `Pump`, `Barrels`, `Belt`, `Cell`, `Rocket`, `Scope`, `Array`, `Dish`) and a separate `Glass` mesh |
| UV atlas | Smart UV project, island scale averaged for uniform texel density, packed with rotation into one 0-1 atlas shared by all meshes of a weapon |
| Baking | Cycles GPU bake of BaseColor, Roughness, Metallic, AO, tangent-space Normal and Emissive at 4K, 16 px margin |
| LODs | LOD1 = 50% and LOD2 = 22% decimate (collapse) from LOD0 |
| Collision | `UCX_` convex hulls: the body is sliced into 5 hulls along the barrel axis, plus one hull per moving part |

## Modular / animation-ready parts
| Weapon | Separate meshes (own pivot = weapon origin) |
|---|---|
| AR-7 | Body, Mag (reload), Glass |
| SG-12 | Body, Pump (slides along X) |
| M6 | Body, Barrels (spin around X axis through origin), Belt |
| LR-9 | Body, Cell (removable power cell), Glass |
| PX-3 | Body, Glass |
| SR-338 | Body, Mag, Scope, Glass |
| RL-84 | Body, Rocket (reload), Glass |
| VX-45 | Body, Mag, Glass |
| P-9 | Body, Mag |
| CK-7 | Body |
| KT-1 | Body |
| OX-1 | Body, Array (solar wings), Dish (antenna gimbal), Glass |

## Triangle budgets
See the per-weapon `stats_<weapon>.json` files in this folder (also summarized in the main README). LOD0 counts sit in the 20k-90k range typical of current-gen first-person hero weapons.

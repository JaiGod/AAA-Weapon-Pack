# Unreal Engine Import Guide

The assets were prepared as if shipping to Unreal Engine 5 (they were not imported into Unreal as part of this project).

1. **Import FBX** - drag `exports/fbx/SM_<Name>.fbx` into the Content Browser.
   - Skeletal Mesh: off (static meshes)
   - Combine Meshes: **off** to keep moving parts (mag, pump, barrels, cell) separate, on for a single prop
   - Auto Generate Collision: **off** - `UCX_` hulls are included and picked up automatically
   - Import Uniform Scale: 1.0 (FBX is exported with unit scaling to centimetres)
   - Normal Import Method: Import Normals and Tangents
2. **LODs** - open the static mesh, set Number of LODs to 3 and import `SM_<Name>_LOD1.fbx` / `_LOD2.fbx` into LOD 1 and 2.
3. **Textures** - import `exports/textures/<weapon>/`:
   - `T_*_BaseColor`: sRGB on
   - `T_*_Normal`: Compression = Normalmap. Exported OpenGL style (+Y); enable **Flip Green Channel** in Unreal
   - `T_*_ORM`: sRGB **off**, Compression = Masks
   - `T_*_Emissive`: sRGB on
4. **Material** - BaseColor -> Base Color; ORM.R -> Ambient Occlusion, ORM.G -> Roughness, ORM.B -> Metallic; Normal -> Normal; Emissive x intensity (10-50) -> Emissive Color.
5. **Glass** - `SM_<Name>_Glass` uses a separate translucent material.
6. **Sockets** - suggested: `Muzzle` at the barrel tip (+X), `Optic` on the top rail, `Grip_R` at the pistol grip.

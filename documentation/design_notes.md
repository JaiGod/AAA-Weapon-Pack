# Design Notes

All five weapons were modeled **procedurally in Blender 5.2 with Python** (see `tools/`). Every part is built from a small hard-surface toolkit (`tools/wlib.py`): lathe/revolve profiles, extruded 2D silhouettes with filleted corners, swept pipes, Picatinny/M-LOK generators and boolean cutters. Because the models are code, every dimension is real-world (metres) and every weapon can be regenerated or tweaked by editing a number.

Fictional manufacturer: **Jaking Armory** (a Jaking Company production). All names, markings and serial numbers are fictional.

## Shared conventions
| Item | Convention |
|---|---|
| Units | Metres, 1 Blender unit = 1 m (exports to Unreal centimetres via FBX scale) |
| Forward axis | +X = muzzle direction, +Z = up, -Y = right (ejection-port) side |
| Pivot | Weapon origin at the grip / receiver area (first-person hand pivot); minigun pivot on the rotor axis |
| Hierarchy | `WPN_<Name>` empty -> all parts; parts tagged with a `grp` property (body, mag, pump, barrels, belt, cell) |
| Naming | High-poly parts are named descriptively (`Bolt_Carrier`, `Heat_Shield`); game meshes use Unreal prefixes `SM_`, `UCX_`, `T_`, `M_` |

## 1. AR-7 "Vanguard" - assault rifle
Modern AR-pattern 5.56 rifle with a 14.5" barrel.
- Upper receiver with ejection port, **open dust cover showing the nickel-boron bolt carrier**, cam pin, extractor, forward assist, brass deflector, T-charging handle
- Lower receiver with flared magwell, recessed marking panel, takedown/hammer/trigger pins, ambidextrous selector with SAFE/SEMI/AUTO engraving, mag release + fence, bolt catch, trigger and guard
- Free-float octagonal handguard with **35 boolean-cut M-LOK slots**, full-length Picatinny rail with recoil slots, QD sling cup
- Flip-up rear aperture sight and hooded front post (functional sight picture)
- Three-port muzzle brake with **heat discolouration** gradient on barrel and brake
- Curved 30-round polymer magazine with grip panel and ribs, collapsible stock with cheek riser, lightening pockets, rubber butt pad, QD socket
- Angled foregrip and a rail-mounted weapon light with lens and reflector

## 2. SG-12 "Breacher" - pump-action combat shotgun
- Cerakote receiver with ejection port, **shell visible in the loading port**, bolt face, extractor
- 18.5" barrel with **perforated heat shield** (30 vent slots), clamp bands and screws
- Magazine tube, knurled magazine cap with sling loop, figure-eight barrel clamp
- Ribbed sliding pump forend with action bars
- **Breaching muzzle device** with crenellated teeth and vent ports
- Ghost-ring rear sight, **fibre-optic front sight** (emissive)
- Tactical stock with integrated pistol grip, rubber grip panel, grooved recoil pad
- Side-saddle (6 shells) and buttstock carrier (5 shells): every 12-gauge shell modeled with brass head, rim and crimped hull

## 3. JK-M6 "Tempest" - six-barrel rotary minigun
- Six barrels on a rotating cluster, three **flower-shaped barrel clamps** generated from a polar union of circles, bolt rotor drum, spindle
- **Fluted rotor housing** (14 cooling flutes, 2 grooves) with clamp rings
- Perforated top **heat shield** on stand-offs
- Electric drive motor with **16 cooling fins**, gearbox, power cabling
- Feeder/delinker with sprocket, cover plate and screws
- **Belt-fed 7.62x51 ammunition**: every cartridge and link placed along a Catmull-Rom spline from the feeder into an olive-drab ammo can with stencilling, lid, latch and handle
- Twin spade grips with fire buttons, arming switch box with status LEDs
- Pintle mount, Picatinny top rail and carry handle (multiple attachment points)

## 4. LR-9 "Helios" - directed-energy laser rifle
Sci-fi but engineered: every glowing part has a physical reason to exist.
- Gunmetal spine with **white painted armour shells**, panel seams and inset **cyan energy conduits**
- **Energy containment chamber**: glass cylinder, pulsing core, copper inner coil, tie rods and end caps
- Barrel with heat-sink fin stack, **copper induction coil**, coil collars, slotted emitter head with lens and glow ring, open protective cage
- Side **cooling vents** with angled fins over an orange heat glow
- **Removable power cell** (hex canister with windows onto the charge core) in a carbon-fibre bay
- Holographic optic with hood, glass and emissive reticle, charge-level indicator
- Warning labels, serials and branding

## 5. PX-3 "Nova" - heavy plasma cannon
- **Plasma reactor chamber**: glass vessel with a procedurally animated plasma core, four chrome **magnetic containment rings** with copper windings, tie rods and flanges
- Accelerator barrel with **five containment rings**, each with a dense copper coil, glass tube with glowing core, rails and side rods
- **Tri-prong energy emitter** with glowing tips and flared nozzle
- **Heat dissipation**: 12-fin top heat sink, side vents with fins over heat glow
- Twin coolant tanks with glass windows, straps, brackets and coolant lines
- Charge display (emissive screen), hazard striping, warning labels
- Pistol grip, vertical foregrip, carry handle and shoulder brace

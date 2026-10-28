# Design Notes

All twelve weapons were modeled **procedurally in Blender 5.2 with Python** (see `tools/`). Every part is built from a small hard-surface toolkit (`tools/wlib.py`): lathe/revolve profiles, extruded 2D silhouettes with filleted corners, swept pipes, Picatinny/M-LOK generators and boolean cutters. Because the models are code, every dimension is real-world (metres) and every weapon can be regenerated or tweaked by editing a number.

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

## 6. SR-338 "Longbow" - bolt-action precision rifle
.338 Lapua Magnum long-range rifle on an aluminium chassis.
- Round receiver with ejection port, recoil lug, **polished bolt with lug raceways**, bolt shroud with red cocking indicator, swept bolt handle and tactical knob
- Heavy barrel with **six flutes** cut by rotated boolean boxes, three-port muzzle brake with side and top ports, heat discolouration at the muzzle
- **5-25x56 scope**: lathed body with objective and ocular bells, coated glass, ribbed rubber magnification ring with numbers, **knurled elevation turret** (24 boolean grooves), windage and parallax turrets, two rings with clamp screws
- Chassis with integral magwell, flat-face trigger, trigger guard, safety, mag release; detachable 5-round magazine
- Octagonal M-LOK forend (45 slots), top rail, QD cup; **bipod folded forward** with extension tubes, locks and rubber feet
- Skeletonized folding stock (boolean windows) with hinge, adjustable cheek riser on posts, rear monopod, recoil pad

## 7. RL-84 "Hammerfall" - shoulder-fired rocket launcher
- 84 mm launch tube in olive drab with a **carbon-fibre centre wrap**, four clamp bands with screws, sling swivels
- Flared rear venturi with throat, flow cone and three struts
- **HEAT round loaded in the muzzle**: ogive warhead with yellow HE band, stand-off fuze probe, brass tip, stencil
- Left-mounted optical sight: body, glass front and rear, rubber eyecup, knurled range dial; backup flip-up front post and rear peep
- Fire-control housing, pistol grip, trigger and guard, cocking lever with pivot, red safety, vertical foregrip, rubber shoulder rest
- Stencils: name, serial, red BACKBLAST warning with arrows

## 8. VX-45 "Viper" - suppressed submachine gun
- Machined upper with ejection port (chrome bolt and extractor visible), side flutes, charging slot and knob, end cap
- Polymer lower with integral magwell and trigger guard, rubber pistol grip, ambidextrous S-1-F selector, mag release, pins, engraved markings
- Straight 25-round .45 magazine with witness holes, ribs and baseplate
- Octagonal M-LOK handguard, threaded barrel and a **suppressor with turned grooves and wrench flats**
- **Mini reflex sight** with hood, amber-tinted glass and an emissive red dot; flip-up irons
- Collapsing chrome rod stock, cheek rest, butt plate and rubber pad, QD sling cup

## 9. P-9 "Warden" - striker-fired service pistol
- Nitride slide with **angled front and rear serrations**, top chamfers, ejection port, optics cut with cover plate and screws, extractor, striker back plate
- **Gold TiN barrel**: visible hood in the port and crown at the muzzle
- Night sights with **green tritium inserts**
- Polymer frame: accessory rail slots, beavertail, trigger guard opening cut by a profile cutter, stippled rubber grip panel, trigger with safety blade, slide stop, takedown levers, pins, mag release
- Magazine with extended baseplate

## 10. CK-7 "Fang" - fixed-blade combat knife
- Blade built with the new `wlib.loft` helper from **60 cross-sections**: flat grind down to a true edge, ricasso, distal taper and clip point all come from three profile curves (spine, edge, thickness)
- Fuller and thumb jimping cut with booleans; DLC coating worn to bright steel on the edges
- Black-oxide guard and ferrule; textured OD G10 scales with finger grooves on a full tang, Torx scale bolts, lined lanyard hole
- Glass-breaker pommel with crossed slots

## 11. KT-1 "Raijin" - katana
- Blade lofted along a parabolic **sori** (1.8 cm), each cross-section rotated to the curve: peaked mune, shinogi ridge, edge, rounded kissaki
- Custom steel shader: **hamon** temper line computed in object space (distance from the curved edge plus a wave and noise), frosty hamon vs. dark polished jigane, stretched forging grain
- Brass habaki and seppa, iron tsuba with sukashi openings and a raised rim
- Samegawa handle core, **two counter-wound flat silk ribbons** (lofted rectangles following a helix frame) forming the diamond pattern
- Gold thunderbolt menuki (Raijin is the thunder god), gold fuchi and kashira, bamboo mekugi

## 12. OX-1 "Zenith" - orbital satellite laser cannon
A 3.4 m strike satellite: the "weapon" is the whole spacecraft. Rendered on a floorless black backdrop.
- Hexagonal bus wrapped in **gold multi-layer insulation**: custom shader with noise crinkles and Voronoi creases in the bump
- Laser cannon: collar, stepped barrel, **13-fin cooling stack** (one lathe profile), four capacitor banks with glowing bands and clamps, copper energy conduits, emissive strips, emitter lens behind a focusing crystal, muzzle glow ring
- Two solar wings with booms, yokes, hinges and six panels using a **procedural solar-cell grid** (Brick texture)
- Power module with glow rings, two radiators with heat pipes, four main engine nozzles, four RCS blocks
- Gimballed high-gain dish (parabolic lathe) with feed horn and struts, star trackers, targeting sensor ball

# The van kit: models made to fit a Sprinter

Names, sizes and conventions of the fitted furniture and gear. `BRIEF.md` (Models, Shared texture sets) holds for all of them; here is what a van changes. Blender sources: `assets-src/van/`. All names start with `v_`.

**The space.** Lower walls are upright up to 1.00 m above the finished floor, 0.84 to 0.87 m either side of the middle. Above that they lean in by **10 degrees** (0.176 m per metre) up to a flat ceiling at 1.55 m (standard roof), 1.92 m (high) or 2.17 m (super high). So everything that stands against a wall and is taller than 1.00 m has a back that follows the lean: at height y the back lies at z = (y - 1.00) x 0.176. Wall cupboards have the same leaning back; their origin is the middle of the lower back edge.
A van moves: worktops have a low rim, shelves a rail, drawers and doors push-button or finger-hole latches, no loose glass. It is all light work: 12 to 15 mm birch plywood with a visible edge or laminate fronts, aluminium profile, webbing, slim black fittings. Look at good real conversions, not at house kitchens cut short.

**Axes.** Back against the wall at z = 0, the front faces +Z, centred in x, from the floor up (as the kitchen modules). Beds, tables, seats: centre of the footprint. Sizes below are x by z by y in metres.
**Tints.** `@a` fronts, `@b` worktop or second colour, `@c` cushions and cloth (seats, mattress cover) or handles where there is no cloth. Wood that is not tinted: `lib_plywood_birch`, `lib_oak_light`, `lib_walnut`, `lib_butcher_block`. Every model gets a `tints` entry in its sidecar.
**Budget.** 3k to 14k triangles, small things under 3k, at most 6 materials. Soft things (cushions, mattress, duvet) really soft: use `Model.cushion` and the cloth of `assets-src/soft`.

## A. Fitted furniture (`assets-src/van/fit.py`)
| Name | Size | What it is |
|---|---|---|
| v_galley_90 | .90 x .50 x .90 | small galley: round lidded sink, slim tap, one induction plate set in, two drawers and a cupboard |
| v_galley_120 | 1.20 x .50 x .90 | sink with folding tap, two-burner glass cooktop, three deep drawers, cupboard, towel bar, low rim |
| v_galley_160 | 1.60 x .52 x .90 | the same with a 12 V drawer fridge, oven-size drawer stack, a tiled or wooden upstand 80 mm high |
| v_base_60 | .60 x .50 x .90 | drawers only, worktop as the galleys |
| v_fridge_55 | .55 x .52 x .90 | worktop with a front-loading 12 V fridge under it (dark door, vent slots) |
| v_tall_fridge_60 | .60 x .55 x 1.90 | tall unit: 140 L fridge below, cupboard above, leaning back |
| v_pantry_45 | .45 x .50 x 1.90 | tall pull-out pantry with railed shelves, food in jars and tins behind a slatted or half open front |
| v_wardrobe_60 | .60 x .50 x 1.90 | hanging space above, two drawers below, both doors shut |
| v_over_60, v_over_90, v_over_120 | w x .30 x .34 | overhead cupboards, wall anchor, leaning back, lift-up doors with finger holes, a light strip under the front edge (lamp in the sidecar, 250 lm, 2900 K, spot downwards) |
| v_over_open_90 | .90 x .26 x .34 | the same as an open shelf with a rail and folded blankets, books, a basket |
| v_bed_cross_135 | 1.35 (x, along the van) x 1.70 (z, wall to wall) x .98 | rear bed over a garage: aluminium frame, plywood slats, 12 cm mattress with its top at .98, duvet, two pillows at the -Z end, a plywood front at the +X end with two cubbies, open towards -X so that the garage under it (.78 high) is seen from the rear doors |
| v_bed_cross_135_low | same x .62 | the same low, with drawers in the +X end |
| v_bed_side_70 | 1.90 (x) x .70 (z) x .62 | lengthwise single bed against a wall, back at z = 0, drawers in the front, cushion, blanket and pillow at the -X end |
| v_bed_side_64 | 1.90 (x) x .64 (z) x .62 | the same for the narrow vans of 2003 to 2006 and for two beds side by side |
| v_bunks_70 | 1.80 (x) x .70 (z) x 1.75 | two bunks against a wall, leaning back, rail, ladder rungs at one end, reading lights |
| v_sofa_bed_120 | 1.20 (x) x 1.60 (z) x .78 | bench across the back that pulls out to a bed, shown as a sofa: seat top .45, back cushions |
| v_bench_belt | .90 x .58 x 1.18 | two-seat bench with headrests and three-point belts on a steel frame, storage door below; front +Z |
| v_bench_side_180 | 1.80 x .55 x .82 | sofa bench along a wall: seat top .46, back cushions, lids and one drawer |
| v_seat_cab | .54 x .60 x 1.20 | captain's chair on a swivel base, arm rests, head rest; cloth @c; front +Z; seat top .52 |
| v_table_lagun | .62 x .50 x .72 | table on a swing arm: the post stands at z = 0 against a cabinet, the top reaches out to +Z |
| v_table_lagun_38 | .38 x .54 x .72 | the same, narrow, where the way past the bench would be under 0.43 m |
| v_table_post | .70 x .62 x .72 | table on a round floor post |
| v_bath_80 | .80 x .66 x 1.90 | wet bath: closed box with leaning back, door side +Z with a tambour door across the whole front that slides away to the side (nodes `hinge_tambour`, `hinge_bar`), white or tinted @a panels, shower head on a rail, small corner basin, toilet, wooden floor grate, a light in its ceiling |
| v_toilet_box | .46 x .44 x .46 | wooden box seat with a lid, a separating toilet inside, lid up |
| v_desk_110 | 1.10 x .46 x .74 | folding desk against a wall with a monitor on an arm, keyboard, lamp |
| v_bench_work_150 | 1.50 x .50 x .92 | workbench: butcher block, vice, drawers, bins |
| v_curtain_cab | 1.55 (x) x .08 x 1.45 | insulated curtain between cab and living space, drawn to both sides, on a ceiling track; origin at the floor in the middle; the opening in the middle 1.0 wide |

## B. Gear and outside (`assets-src/van/gear.py`)
| Name | Size | What it is |
|---|---|---|
| v_step_2 | .62 (x) x .52 (z, +Z outwards) x .487 | two aluminium treads under a sliding door, back at z = 0: tops at .243 and .487, each .25 deep, folding frame, grip surface. `treads` in the sidecar as the stairs have them |
| v_step_3 | .62 x .78 x .61 | the same with three treads for a high van: .203, .407, .61 |
| v_fan | .42 x .42 | roof fan seen from below: trim ring, ten blades, insect screen; ceiling anchor, flush |
| v_fan_out | .60 x .48 x .20 | its dome on the roof, lid half open; floor anchor (stands on the roof) |
| v_rack_300, v_rack_400 | l (x) x 1.36 (z) x .16 | low roof rack: side rails, slim cross bars every .45, fairing at the +X end, feet |
| v_solar_175 | 1.48 x .67 x .035 | 175 W panel for a rack |
| v_deck_120 | 1.20 x 1.30 x .03 | walk-on slatted deck panel for a rack |
| v_ac_roof | .98 x .66 x .23 | low roof air conditioner |
| v_dish_flat | .59 x .38 x .04 | flat satellite antenna |
| v_awning_300 | 3.00 x 2.30 out x .14 | awning rolled out: cassette at the wall (origin: middle of its lower back edge), striped or plain cloth @c sloping down 12 degrees, two arms, thin legs to the ground 1.95 below at its front |
| v_awning_case_300 | 3.00 x .13 x .14 | the same closed |
| v_ladder_rear | .36 x .10 x 1.75 | ladder on a rear door, wall anchor |
| v_carrier_box | .80 x .36 x .62 | aluminium box on a rear door carrier, wall anchor, bracket behind |
| v_carrier_bike | 1.75 x .50 x 1.05 | one mountain bike on a rear rack (use the existing bike as a base if it helps), wall anchor |
| v_electric_80 | .80 x .42 x .62 | electrical cabinet, front of clear sheet with a plywood frame: two lithium batteries, inverter, charge controller, bus bars, fuses, tidy cables in loom |
| v_tank_80 | .90 x .36 x .42 | fresh water tank of white plastic with strap, pump, filter, hoses |
| v_garage_slide | 1.15 x 1.05 x .34 | pull-out tray on rails with two crates, a tool bag, a rolled mat |
| v_heater_vent | .12 x .05 x .12 | round warm-air outlet in a cabinet, wall anchor |
| v_gear_net_90 | .90 x .06 x .60 | stretch net on a wall with a rope, helmet, water bottle; leaning back |
| v_surfboards | 2.10 x .55 x .30 | two boards in a ceiling sling (ceiling anchor) |
| v_skis | 1.80 x .30 x .30 | two pairs of skis and poles strapped together (floor anchor, lying) |
| v_dog_bed_80 | .80 x .55 x .22 | dog's bunk with bowl and leash hook |
| v_lantern_puck | .07 | recessed 12 V ceiling light, ceiling anchor, 180 lm at 2900 K, spot 100 degrees |
| v_camp_set | 1.6 x 1.2 | two folding camp chairs and a roll-top table with two mugs |
| v_outdoor_shower | .20 x .12 x .30 | shower fitting in an outside box with hose, wall anchor |
| v_platform_187 | 1.72 x 1.07 (1.87 open) x .90 | platform from wall to wall, sofa by day; leaf folds up onto legs, back cushions fill the bed |
| v_shower_rain | .80 x .80 | rain head flush in the ceiling with taps, curtain track, curtain, falling water; ceiling anchor |
| v_basin_80 | .80 x .80 | shallow shower basin let into the floor (`van.basin` cuts the hole) |
| v_water_box | .80 x .46 x .28 | 45 l tank, pump and 12 V heater in a box under the bed |
| van_wheel_road, _steel, _trail, _mud | | wheels; the van's own data say where they go and which it has as designed |

**Moving parts.** `m.hinge(name, x, y, z)` ... `m.endhinge()` puts everything between into a node `hinge_<name>` with its pivot there. `src/house/moves.ts` (SPECS) says how each node turns or slides for each state, what the state is called, and where one sits. The van bodies list their doors themselves (`doors` in the model's data).

## C. Cut parts (`vans/cuts.json`)
The building plans show how every piece of furniture is cut from sheets (asked for by the owner on 2026-12-26). The same helpers that make a model's panels write its cut parts: outline in millimetres, holes, thickness, material, grain, count, plus hardware and building steps, by model name. The plans (`src/plans/cuts.ts`) scale them with the item's own scale, lay them out on 1220 x 2440 mm sheets and print the parts list.

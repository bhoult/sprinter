# sprinter

Walk through camper builds in every Sprinter panel van, in the browser, in real time: **https://sprinter.hoult.co**

![Full Time, a camper in a 170 in high-roof van of 2014 to 2018](docs/sprinter.jpg)

There are 34 campers in 32 factory bodies: all three generations, from the short low van of 2003 to the longest one with the super high roof of today, with rear, front and four-wheel drive, twin rear wheels, and the electric one. Every body has its maker's own measurements for its years; `docs/VANS.md` names the sheet behind each number. The campers differ as people do: a walker's van with one bed, a kitchen on wheels, an office for two, bunks for a family, a workshop, vans for snow, bikes and boards, one to live in for good, and the **Minimalist**: floor, walls, a bed that is a couch by day, a desk that folds down from the wall, cloth bins, a bean bag, a rain shower at the sliding door, and a ready-made power station under two house-size solar panels. Its sister has a platform from wall to wall instead, a sofa by day and a bed lengthwise when its leaf is folded up.

## Start it on your own computer

```
npm install
npm start
```

Then open http://localhost:4190. The first start fetches the models and textures (about 425 MB) and builds the program, later ones build only when something has changed. It runs on this computer only; nothing about you is sent anywhere.

- `npm start -- --lan` also lets phones, tablets and televisions on the home network open it. The address is printed.
- `npm start -- --no-build` starts at once with the last build.

It needs a browser with WebGL 2 and a graphics card. Chrome is what it was tested with.

## What you can do

- **Vans**: filter by generation, length, roof, purpose and budget, compare vans side by side, mark the ones either of you likes, and write notes (About this van). Likes and notes stay in the browser; "Send picks" under Favourites makes a link that brings one person's to the other's phone.
- **Building plans** (under About this van), 23 to 48 pages to print or save as a PDF: the maker's figures, where to cut the skin for windows and fan and how far from which edge, insulation and lining layer by layer, what stands on the roof and what it may weigh, wiring with every wire's size and fuse, water, gas and heat, weights against what the axles may carry, and a shopping list.
- **Cut drawings for the furniture**, in the same plans: each piece with its parts, every part with its measurements and cut-outs, how it goes together, and how all parts lie on the boards you buy.
- **What it might cost**: an estimate counted from the same cut lists, built by yourselves, with a shop's help, or by a shop. `docs/COSTS.md` has every price and where it comes from.
- **On paper**: "Print the plans" gives a page of facts, questions to ask, the floor plan and the four sides to scale.
- **Place**: pine forest, mountain creek, desert, meadow, lake, the Arkansas Ozarks, a river bluff in Arkansas, Colorado aspens and Colorado red rocks.
- **Season, weather, hour**: summer or winter; clear, cloudy, or rain (snow in winter); morning, midday, evening, dusk or night. A slider makes sky and sun darker or brighter than the hour gives.
- **People for scale**: two people of 5 ft 4 in and 6 ft 1 in and a black Labrador of 110 lb, outside or inside the van. They have these sizes exactly and are never made to fit: who cannot stand up straight inside sits down. "About this van" and sheet A4 of the plans say how much room is left above their heads and in bed.
- **Christmas lights**: warm white or colours, in three levels.
- **Walk everywhere**: in at the sliding door, along the van and between the front seats, in every camper; under a low roof one stoops. The narrowest way past the furniture is 20 in, 19 in the narrower body of 1995 to 2006. Between the front seats it is 17 in, as the factory leaves it.
- **Open, fold and turn**: click a door, bed, sofa, table, desk or front seat and it opens, folds or turns; a label at the pointer says what a click will do, and `R` uses what is straight ahead. The list behind the chair button (`B`) has all of them, the shower's curtain and water too.
- **Sit down**: look round from the driver's or passenger's seat, the sofa, the bed, a bench, the bean bag or the hammock.
- **Colours and materials**: repaint the van; choose wheels for the road, plain steel ones, or 4x4 wheels with all-terrain or mud tires; change the walls (paint, shiplap, wood, cloth), floor, ceiling, fronts and cushions while you walk through it. Your choice is remembered for each van and travels in the link.
- **Photo or wireframe**: `V` switches. The wireframe shows structure, windows, furniture, lamps and plants in their own colours.
- **Camera**: take it at any moment by dragging or with `W A S D`. The tour waits, and `Space` goes on with it.

| Key | |
|---|---|
| Space | Play or pause the tour |
| Drag | Look around |
| W A S D | Move |
| Q E | Down and up, when flying |
| Double-click | Walk to that spot; in orbit: the whole van again |
| Shift | Move faster |
| G | Hold to pass through walls |
| R | Open, fold or turn what is straight ahead |
| 1 2 3 4 | Tour, walk, orbit, fly (3 again: the whole van) |
| V | Photo or wireframe |
| M | Floor plan |
| T | Tape measure: a tap shows the way to the opposite wall or the ceiling, a second one the way between two points |
| P | Place and weather |
| B | Seats, beds and doors |
| C | Colours and materials |
| L | Lamps on or off |
| I | About this van |
| K | Save a picture |
| F | Full screen |
| [ ] | Previous or next van |
| Esc | Close a panel, or back to all vans |
| ? | The list of keys |

## The plans are ideas, not approved drawings

The bodies follow the maker's sheets, and beds, doors and aisles were checked against common sizes. The sums behind wires, weights and gas are simple ones that anybody can follow, and no engineer or inspector has seen them. Measure your own van before you cut: vans of one kind differ. Have windows, gas and seats with belts done, or at least checked, by people who do it for a living. `docs/PLANS.md` says how the sizes were found and what was left out.

This is a hobby project. It has nothing to do with Mercedes-Benz, Dodge or Freightliner, and nobody paid for a mention. "Sprinter" names the van the plans are for. The models carry no star, no badges and no lettering.

## How it is made

| Part | Where |
|---|---|
| The bodies: one row each, from the maker's sheets | `vans/bodies.json`, written by `tools/bodies.py`, sources in `docs/VANS.md` |
| The campers, one text file each | `designs/`, written by `tools/vans.mts` from `tools/builds.mts` |
| Lining, openings, plan checks (Rust, runs in the browser as WebAssembly) | `crates/core` |
| Light inside, calculated ahead of time (Rust) | `crates/bake` |
| Picture, light, streaming of textures (three.js) | `src/engine`, `src/house` |
| Places, sky, rain and snow | `src/world` |
| Tour, walking, collision | `src/camera` |
| Cut lists of the furniture, nesting on boards, wires, weights | `vans/cuts.json`, `src/plans` |
| Gallery, controls, estimate | `src/ui` |
| Models of the vans, the furniture and the rest (Blender, Python) | `assets-src`, `tools`, `docs/VAN-KIT.md` |

After changing a camper, `npm start` calculates its light again, about a minute for each. `target/release/bake --check` tells whether a plan holds together, `target/release/bake --foot-check` whether one gets to everything on foot, `target/release/bake --tour-check` whether the camera bumps into anything, `tools/run.sh build 6G cargo test --release` runs the tests.

`public/assets` (models, textures, light, gallery pictures) is not in git but in the release `assets-2` of this repository; `tools/get-assets.sh` fetches it. After changing a van, a model or a texture, store a new version (the script says how): making everything again takes hours and needs Blender 5.3.

Building needs Linux with systemd, Node 24, Rust 1.90 with the `wasm32-unknown-unknown` target, and wasm-bindgen 0.2.130 in `~/.local/opt/wasm-bindgen`.

## Publishing

```
node tools/web.mjs && npx wrangler deploy
```

This builds `dist-web/` and sends it to sprinter.hoult.co, a Cloudflare Worker with static files only (`wrangler.jsonc`). `tools/web-check.mjs` then visits the site like a person and reports errors, missing files and how much is downloaded.

The engine was made for [container](https://github.com/bhoult/container), a program about homes built from shipping containers. Some of its parts are still named after that.

## Licence

The program is free software under the GNU General Public License, version 3 (`LICENSE`). Photographs and models from others are CC0 and listed in `docs/CREDITS.md`.

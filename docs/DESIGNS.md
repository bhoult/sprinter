# A camper as a text file

`designs/<id>.json` holds one camper. Most of them are written by a script: `node tools/vans.mts [ids]` reads `tools/builds.mts` (name, use, layout, colours, where it stands in its picture) and places the furniture for the body. A file may also be changed by hand; the script overwrites it when it runs again.

| Field | What it says |
|---|---|
| `id`, `name`, `tagline`, `description`, `use`, `sleeps`, `seats`, `order` | what the gallery shows |
| `van.body` | a row of `vans/bodies.json`: everything about size follows from it |
| `van.paint`, `van.trim` | colour of the van, colour of the frames inside |
| `van.windows` | windows cut into the living space: `side` (`south` is the side with the sliding door), `span` along the van, `y` above the finished floor, in metres |
| `van.door_glass`, `rear_glass`, `rear_open` | a window in the sliding door, windows in the rear doors, rear doors standing open |
| `van.basin` | a hole in the floor for a shower basin: least x, least z, greatest x, greatest z, in metres |
| `palette` | walls, floor, ceiling, fronts, cushions |
| `rooms` | the living space (or living and sleeping), and the cab |
| `items` | furniture and gear: `m` the model, `p` its place in metres, `r` its turn in degrees, `tint` colours |
| `hero` | where the picture is taken from |

**Directions.** The nose points to +x, the sliding door to +z, the middle of the van stands over 0. Height 0 of an item is the finished floor.

**Checks.** `target/release/bake --check [ids]` finds what stands in walls, wheel arches or doors, what hangs too low, and ways too narrow: from the sliding door to every bed, seat, bath and kitchen at least 0.52 m (20.5 in) must stay free, 0.48 m in the narrower body of 1995 to 2006 and before a desk that folds away, and 0.43 m between the front seats, which stand as the factory sets them. `--foot-check` walks there in the finished models without turning sideways. A seat for two beside a kitchen can never pass: use `seat_belt`, one person wide. `--tour-check` looks for things too near the camera. `node tools/vans.mts` writes the files, `tools/vans.sh [ids]` makes the skins of the vans in Blender with the windows cut in, `tools/prep.sh` calculates the light, `tools/thumbs.sh [ids]` takes the pictures.

**New furniture** needs a model (`docs/VAN-KIT.md`) and its parts in `vans/cuts.json`: outlines in millimetres, material, holes, fittings and the order of work. The plans, the weights and the estimate take it from there.

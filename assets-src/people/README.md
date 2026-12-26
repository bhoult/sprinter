# People and dog for scale

| Model | Size | Checked how |
|---|---|---|
| `p_short` | 5 ft 4 in = 1.6256 m, crown to bare sole | body mesh at rest, without hair and shoes (`shape.py` prints it) |
| `p_tall` | 6 ft 1 in = 1.8542 m | the same |
| `p_lab` | 110 lb = 49.9 kg, 25 in = 0.635 m at the withers | volume of the mesh, 50 litres at 1 kg per litre (`dog.py` prints it) |

The breed standard wants 22 1/2 to 24 1/2 in and 65 to 80 lb for a male, so a Labrador of 110 lb is a big, heavy one. His height is our choice, his weight was given.

```
assets-src/people/get.sh                                   # MakeHuman's data, CC0, into assets-src/cache/mh
python3 assets-src/people/shape.py                         # bodies, poses, textures
tools/blender.sh assets-src/people/people.py               # the models (the dog is modelled here)
assets-src/exterior/pack.sh p_short p_tall p_lab && node tools/index-assets.mjs
python3 assets-src/people/outline.py                       # outlines for the plans: vans/figures.json
```

Each file holds one node per pose: `stand` and `sit` for the people (feet, or the seat, at height 0), `stand` and `down` for the dog. `src/extras/people.ts` finds the places, `src/figures.ts` has the numbers and what they mean for a van.

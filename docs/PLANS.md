# The building plans: how the numbers are found

The plans are drawn from the same design file you walk through, each time you open them. Nothing in them is typed in twice.

## The sheets

| Sheet | What is on it |
|---|---|
| G1 | The van from its door side, all sheets, order of work, what is dangerous |
| A1 to A3 | Floor plan, inside views of both sides, the maker's figures of this body |
| A4 | Who fits: people of 5 ft 4 in and 6 ft 1 in under the ceiling and in the longest bed, a 110 lb Labrador on the floor |
| H1 to H3 | Holes in the skin: side windows, roof, floor and doors, each with its place from the rear edge; one list of all |
| B1 | Floor, walls and roof layer by layer |
| R1 | What stands on the roof, where, and its weight against what the roof may carry |
| F0, F1 and on | The furniture: list of pieces, then for each its parts drawn to scale with measurements and holes, fittings and steps |
| N1 and on | All parts laid out on real boards |
| E1 to E3 | Wires on the plan, the diagram, every wire with its length, size, fuse and loss; an ordinary day's power |
| W1, W2 | Water, gas and heat. Left out where a van has none |
| M1 | Weights: axles, sides, and what is left for people and things |
| M2 to M4 | Shopping list and cost |

## The furniture

`vans/cuts.json` and `vans/more-cuts.json` hold every fitted piece as parts to be cut: outline, thickness, material, holes, edges to band, fittings, steps. For a lower or narrower van the parts that give way are cut shorter (`src/plans/parts.ts` says which). Sizes are finished sizes.

Boards are filled by a small program: 4 mm for the saw, 10 mm trimmed from the edges, grain kept along the board where a part has one. It tries 45 orders and keeps the one with the fewest boards.

## The sums

- **Power**: each thing's watts times the hours of an ordinary day away from a plug. The battery holds that day and a reserve; the solar panels are counted by what lies on the roof.
- **Wires**: length there and back along the walls, at most 3 % loss, the next size up; the fuse at 1.25 times the current and never above what the wire may carry.
- **Water**: by the tank or cans in the design.
- **Weights**: boards by their area and thickness, other things from makers' data sheets; people, water and luggage come on top. The axles by the lever rule. Six of the 34 vans come out too heavy with everybody and everything on board: Full Time, Side by Side, Off the Map, Reading Room, Big Dipper and Grand Tour. Sheet M1 says so and what to do about it. The last three are bodies of the British sheet at 3,500 kg; the [same brochure](https://globalvans.co.uk/avm/images/vans/MESV/Mercedes%20Sprinter%20Brochure%202023.pdf) offers 4,100 kg as an option, which is enough for them.
- **Roof loads**: the maker allows 300 kg on a standard roof and 150 kg on a high one, spread evenly.

## What is left out

Crash tests, gas inspection, local rules for registering a camper, warranty conditions, airbags and sensors in the walls, and everything about your van that differs from its maker's sheet. Seats with belts are to be bought with their test papers. **No engineer has checked these plans.**

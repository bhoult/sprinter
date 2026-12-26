# The van bodies: where the measurements come from

`vans/bodies.json` holds 32 factory panel-van bodies, one row each, in millimetres and kilograms. `tools/bodies.py` writes it, with the inches of the American sheets turned into millimetres there. The walls you walk between, the model of the body, the floor plan, the cut lists and the estimate all read this one file.

## Rules

- **One row, one sheet.** Every row comes from one of the maker's own sheets. Numbers of two markets are never mixed: the same van stands up to 110 mm higher in one market's sheet than in another's, because they measure it with different loads and springs.
- **What a sheet leaves out** is measured from its scale drawing or carried over from the sister body, and is named in the row (`about`) and in the last column below. Everything else is as printed.
- **What must fit together is checked** each time the file is written: roof thickness, floor against sill, where the load floor begins, the overhang behind the axle.

## Sheets

| Short name | Sheet | Years it stands for here |
|---|---|---|
| `us2006` | [Dodge Sprinter specification sheet, 2006](https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/2006sprinterspecs.pdf) | 2003 to 2006 |
| `uk2011` | [Sprinter Panel Van brochure, Great Britain, 2011](https://xr793.com/wp-content/uploads/2022/12/2011-Mercedes-Benz-Sprinter-Panel-Van-UK.pdf) | 2006 to 2013 |
| `us2016` | [Sprinter Cargo Van brochure, United States, model year 2016](https://assets.mbvans.com/Mercedes-Benz-Vans/Brochures/Mercedes-Benz-Sprinter-Cargo-Van.pdf) | 2014 to 2018 |
| `us2021` | [Sprinter Vans brochure, United States, 2021](https://www.mbvans.com/content/dam/mb-vans/us/brochures/2021-Mercedes-Benz-Sprinter-Vans-Brochure.pdf) | 2019 to 2022 |
| `uk2023` | [Sprinter brochure, Great Britain, 2023](https://globalvans.co.uk/avm/images/vans/MESV/Mercedes%20Sprinter%20Brochure%202023.pdf) | 2018 to today |

Weights and roof loads in the building plans come from the maker's [Body and Equipment Guideline for 2014 to 2018](https://www.mbvans.com/content/dam/mb-vans/us/upfitter/MY2014%E2%80%93MY2018-beg.pdf), the [guideline for the third generation](https://www.mbvans.com/content/dam/mb-vans/us/upfitter/09112024_BEG_Sprinter_907.pdf) and the [bulletin on the largest weight of a finished van](https://www.mbvans.com/content/dam/mb-vans/us/upfitter/bulletins/my19/sprinter-uvw.pdf) (January 2022).

## Bodies

Length, wheelbase, height and cargo length and height inside, in millimetres. Inside height is from bare floor to bare roof; the finished camper has 65 mm less.

| Body | Years | Size and roof | Length | Wheelbase | Height | Inside length | Inside height | Gross kg | Drive | Sheet | Measured or carried over | Camper |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `t1n-118-s` | 2003 to 2006 | 118, standard | 5004 | 2997 | 2365 | 2515 | 1631 | 3878 | rear | `us2006` | inside height, front overhang, inside width, width over the mirrors, rear door opening, sliding door opening | Matchbox |
| `t1n-118-h` | 2003 to 2006 | 118, high | 5004 | 2997 | 2591 | 2515 | 1854 | 3878 | rear | `us2006` | inside height, front overhang, inside width, width over the mirrors, rear door opening, sliding door opening | Thimble |
| `t1n-140-s` | 2003 to 2006 | 140, standard | 5715 | 3556 | 2405 | 3266 | 1631 | 3878 | rear | `us2006` | inside height, front overhang, inside width, width over the mirrors, rear door opening, sliding door opening | Postcard |
| `t1n-140-h` | 2003 to 2006 | 140, high | 5715 | 3556 | 2631 | 3266 | 1854 | 3878 | rear | `us2006` | inside height, front overhang, inside width, width over the mirrors, rear door opening, sliding door opening | Classic |
| `t1n-158-h` | 2003 to 2006 | 158, high | 6680 | 4013 | 2631 | 4214 | 1854 | 3878 | rear | `us2006` | inside height, front overhang, inside width, width over the mirrors, rear door opening, sliding door opening | Long Weekend |
| `t1n-158-hd` | 2003 to 2006 | 158, high, twin rear wheels | 6680 | 4013 | 2609 | 4214 | 1854 | 4531 | rear | `us2006` | inside height, front overhang, inside width, width over the mirrors, rear door opening, sliding door opening | Toolbox |
| `ncv3-128-s` | 2006 to 2013 | 128, standard | 5245 | 3250 | 2435 | 2600 | 1650 | 3500 | rear | `uk2011` | track | Dog Days |
| `ncv3-128-h` | 2006 to 2013 | 128, high | 5245 | 3250 | 2720 | 2600 | 1940 | 3500 | rear | `uk2011` | track | Snug |
| `ncv3-144-sx` | 2006 to 2013 | 144, super high | 5910 | 3665 | 3050 | 3265 | 2140 | 3500 | rear | `uk2011` | track | Headroom |
| `ncv3-144-s` | 2014 to 2018 | 144, standard | 5926 | 3665 | 2446 | 3266 | 1651 | 3878 | rear | `us2016` | width over the mirrors, track, outside width | Low Profile |
| `ncv3-144-h` | 2014 to 2018 | 144, high | 5926 | 3665 | 2730 | 3266 | 1986 | 3878 | rear | `us2016` | width over the mirrors, track, outside width | Weekender |
| `ncv3-144-h4` | 2015 to 2018 | 144, high | 5926 | 3665 | 2758 | 3266 | 1986 | 3878 | all | `us2016` | width over the mirrors, sill height, track, outside width | First Tracks |
| `ncv3-170-h` | 2014 to 2018 | 170, high | 6965 | 4326 | 2730 | 4300 | 1986 | 3878 | rear | `us2016` | width over the mirrors, track, outside width | Full Time |
| `ncv3-170-x` | 2014 to 2018 | 170, super high | 6965 | 4326 | 2960 | 4300 | 2141 | 3878 | rear | `us2016` | outside height, width over the mirrors, track, outside width | Two Desks |
| `ncv3-170e-h` | 2014 to 2018 | 170 extended, high | 7361 | 4326 | 2730 | 4702 | 1986 | 3878 | rear | `us2016` | width over the mirrors, track, outside width | Side by Side |
| `ncv3-170e-xd` | 2014 to 2018 | 170 extended, super high, twin rear wheels | 7361 | 4326 | 3051 | 4702 | 2141 | 5003 | rear | `us2016` | width over the mirrors, track, outside width | Bunkhouse |
| `vs30-144-s` | 2019 to 2022 | 144, standard | 5931 | 3665 | 2446 | 3376 | 1720 | 4105 | rear | `us2021` | nothing | City Quiet |
| `vs30-144-s4` | 2019 to 2022 | 144, standard | 5931 | 3665 | 2543 | 3376 | 1720 | 4105 | all | `us2021` | nothing | Dawn Patrol |
| `vs30-144-h` | 2019 to 2022 | 144, high | 5931 | 3665 | 2730 | 3376 | 2009 | 4105 | rear | `us2021` | nothing | Basecamp, Minimalist |
| `vs30-144-h4` | 2019 to 2022 | 144, high | 5931 | 3665 | 2827 | 3376 | 2009 | 4105 | all | `us2021` | nothing | Trailhead |
| `vs30-170-h` | 2019 to 2022 | 170, high | 6967 | 4326 | 2725 | 4409 | 2009 | 4105 | rear | `us2021` | nothing | The Long Way |
| `vs30-170-h4` | 2019 to 2022 | 170, high | 6967 | 4326 | 2817 | 4409 | 2009 | 4105 | all | `us2021` | nothing | Snow Line |
| `vs30-170e-h` | 2019 to 2022 | 170 extended, high | 7366 | 4326 | 2718 | 4811 | 2009 | 4105 | rear | `us2021` | nothing | Field Trip |
| `vs30-170e-h4` | 2019 to 2022 | 170 extended, high | 7366 | 4326 | 2807 | 4811 | 2009 | 4105 | all | `us2021` | nothing | Off the Map |
| `vs30-170e-hd` | 2019 to 2022 | 170 extended, high, twin rear wheels | 7366 | 4326 | 2753 | 4811 | 2009 | 4491 | rear | `us2021` | nothing | Workshop |
| `vs30-170-e` | 2023 to today | 170, high | 6967 | 4326 | 2725 | 4409 | 2009 | 4250 | electric | `us2021` | gross weight, outside height, sill height | Quiet Current |
| `vs30-128-s` | 2018 to today | 128, standard | 5267 | 3259 | 2356 | 2732 | 1789 | 3500 | front | `uk2023` | nothing | Pocket |
| `vs30-154-s` | 2018 to today | 154, standard | 5932 | 3924 | 2351 | 3397 | 1789 | 3500 | front | `uk2023` | nothing | Sunday Drive |
| `vs30-154-h` | 2018 to today | 154, high | 5932 | 3924 | 2638 | 3397 | 2079 | 3500 | front | `uk2023` | nothing | Cook's Van |
| `vs30-170-x` | 2018 to today | 170, super high | 6967 | 4325 | 2831 | 4410 | 2243 | 3500 | rear | `uk2023` | nothing | Reading Room |
| `vs30-170-x4` | 2018 to today | 170, super high | 6967 | 4325 | 2995 | 4410 | 2243 | 3500 | all | `uk2023` | nothing | Big Dipper |
| `vs30-170e-x` | 2018 to today | 170 extended, super high | 7367 | 4325 | 2825 | 4810 | 2243 | 3500 | rear | `uk2023` | nothing | Grand Tour |

## What is close, not exact

- **The shape of the skin.** Length, wheelbase, height, width, door openings and wheel arches are the numbers above. The curves of nose, roof, lamps and grille were drawn over the maker's side, front and rear views (`vans/shape.json`); expect them to be a few centimetres off in places. The vans carry no star and no lettering.
- **How the walls lean.** Taken from the front and rear views: upright to 0.70 m above the floor, then 15 cm inwards for each metre of height. The ribs and hollows of the bare metal are not modelled; the lining stands in front of them.
- **Your van.** Pressings differ by a few millimetres, and years within a generation differ too. Measure your own van before you cut anything.

## Which vans are in it, and which are not

All factory panel vans of the three generations that these sheets list: short, medium, long and extra long; standard, high and super high roof; driven by the rear wheels, the front wheels, all four, or by electricity; with single and twin rear wheels where the inside differs. The sheet for the first generation is American and starts in 2003; the vans sold in Europe from 1995 have the same three lengths and roofs in other weights.

Not in it: chassis cabs, crew and passenger vans with factory windows and seats, and the first generation's four-wheel-drive conversions. The 4500 and 5-tonne vans share the body of the 3500 shown here and differ in weight.

# Independent review: mechanics and simulation, round 4

Reviewed: commit bb65d81.

Own work in a temporary copy (`Temp/x1clite-review-mech4`, scripts in `my/`, `sim/` and `cad/`): a plate model of the steel sheet that also bends from side to side and rests on the ledges by contact, the author's contact model with a sagging rear tab and a softer joint at the strip, three real changes in a row, single solids moved. No printer, board or outside service was contacted. Everything is CALCULATED or SIMULATED, nothing is measured.

I found 1 and 2 from the drawings before I opened the earlier reports. I read `mechanics_3.md` before I had simulated them, so the first pass was not completely blind.

**0 MUST, 3 SHOULD, 2 COULD.** The repairs of round 4 hold, and I found nothing serious. What is left has the same cause as in the rounds before: something is drawn flat or in its ideal place and really lies elsewhere. This time it is the steel sheet between its two ledges, and the row of finished plates.

## SHOULD

**1. The leading edge of a blank passes the front bar with only 0.2 to 0.5 mm of air, and meets a square edge if it does not**
`cad/parts.py` `front_bar` (middle block, x 63 to 195, top z -1.4), `cad/check.py` stage `feed`, `sim/plant.py` (front bar and rear tab)
- A blank rests on the lower ledges by 4 mm at each side. Its middle sags. Its rear tab (x 93 to 165) goes first into the printer and has to pass over the middle block of the front bar.
- `check.py` moves the blank flat and with its underside 4.4 mm above the ledges. In reality only the strip stands that high; the rear lies on the ledges. In `plant.py` the sheet cannot bend sideways, so the tab is at 0. VERIFICATION names this simplification, but not this consequence.

| Sheet, 0.5 mm steel | Middle of the tab, strip tipped by 1.1 degrees | Strip tipped by 2.3 degrees | Air over the bar |
|---|---|---|---|
| 285 g | -0.94 | -1.17 | 0.46 to 0.23 mm |
| 330 g | -1.06 | -1.30 | 0.34 to 0.10 mm |
| 380 g (round 1 found a plate listed so) | -1.20 | -1.44 | 0.20 to -0.04 mm |

- Contact model with the tab lowered: 1.2 mm passes with a push of 13 N. **1.6 mm and 1.7 mm: the blank stops at y -284, the ladder pushes with 80 N, "feed: blocked".**
- So one error of about half a millimetre ends it: a plate that has been flexed to get prints off and stayed bent by 0.5 mm, the 0.2 mm of play of the bar's screws, a blob. It stops safely, but it would stop with that plate every time.
- **Smallest repair:** lower the middle block to z -6. It loses nothing: the hook rib leans, so only its lowest edge (z -13.4) touches the block; at z -6 the rib is 4.3 mm away from it. Slant the outer upper edges of the switch trays (top z -2.0) as well. In `check.py` a stage "a blank whose leading edge hangs 3 mm below the ledges passes the bar".
- Not a MUST, because a flat plate passes by the numbers. Do it before the bar is printed: it costs nothing.

**2. The switch `full` is not reached by a full track**
`cad/parts.py` `FULL_Y`, `cad/params.py` `FINISHED`, `cad/check.py` stage `row`, `sim/swap.py` (does not look at `full` at the end)
- Drawn: finished plates stand 306 mm apart, the next strip against the rear **tab** of the plate before. In the author's own simulation they do not. The strip slides over the rear tab until its two tabs meet the rear edge of the plate's **body**, 8 mm further. The distance is 298 mm. A tab that sags makes this more certain, not less.
- Three real changes in a row, prints of 250 g:

| | Outer face of the strip, y |
|---|---|
| first place | -361.1 |
| second place | -659.2 |
| third place | **-957.4** |
| contact point of `full` | **-964.0** |

- The strip ends 6.6 mm short, and the model shows `full` open. On the real switch the strip then presses only near the hinge of the lever: by the drawn lever its tip is at about 1.7 mm and clicks at 1.8. So it may click or not, by 0.1 mm. With 5 places it is about 22 mm short and will not click.
- What it does: the queue counts, so normally it only says "the switch at the last place feels no plate ... check that switch" whenever the track is full, and the owner looks for a fault that is not there. But the switch is there for **one wrong count** (`rail 2` typed while three stand). Then the next change pushes the outermost plate on by 298 mm. The ledges end at y -991, so it falls off the track with its print.
- **Smallest repair:** `FULL_Y = EXIT_Y - (FINISHED-8)*(SLOTS-1)`, that is -948. The strip's end is 30 mm long and covers that point at a distance of 298 and of 306 mm (3 places). Draw the row in `check.py` at 298 as well, and let `swap.py` ask for `full` after a third change. A line in TEST_PLAN 7: "`full` clicks when the third finished plate has arrived".

**3. The sag test in MEASURE C now measures the tape, and can say "no go" to a good plate**
`docs/MEASURE.md`, part C, "Sag first"; changed in this round from thin tape to soft mounting tape of 1 mm
- The plate is held by the ends of the strip, so its whole weight hangs on the joint under the lip, with a lever of 13 cm (about 370 Nmm). The joint is only 5 mm wide.

| What bends, sheet of 285 g | Rear edge lower by |
|---|---|
| the sheet itself | 11 mm |
| the strip, twisted between its ears and the hook rib | 4 mm |
| joint, foam tape with E = 1.0 / 0.6 / 0.3 N/mm2 (ASSUMED) | 7 / 11 / 22 mm |
| joint, silicone with E = 1.5 to 5 | 4 to 1 mm |

- Sum with foam tape 22 to 37 mm, the page expects 15 and stops the project at more than 25. The clips hardly help: they press in the middle of the same 5 mm.
- **Smallest repair:** measure the sheet alone. Lay the plate on the table with the front lip and the first 10 mm at the table's edge under a weighted batten, the rest hanging free, and read how far the rear is below the table top: by calculation 11 mm for 285 g, 15 mm for 380 g. No go above 16 mm.
- That limit is safe: I gave the model a joint and strip that are too soft (3 degrees extra) and a sheet of 380 g, together about 26 mm of sag. The plate landed well (see "The rear edge").

## COULD

**4. BUILD 5.2: "press until the rim of the pocket touches the lip" goes against "the tops are level"**
`docs/BUILD.md` section 5, `cad/parts.py` `strip`
- With both tops level on the table there is 0.1 mm of air between rim and lip (tongue top -0.1). Pressing until they touch bends the tongue, or lifts the strip's top to 0.1 mm above the printing side, which is just the limit of the test below. Say: "press until the strip lies flat on the paper; about 0.1 mm stays between rim and lip".

**5. BUILD 3.3 describes a foot that does not exist**
`docs/BUILD.md` section 3, step 3
- "The straight face looks into the printer, the long slope outward." The foot has two straight faces and no slope. The face that is completely flat, over the hub as well, is the **outer** one; on the inner side the hub stands out by 0.2 mm. So the text leads to the wrong way round.
- It does no harm in the machine: turned round, the hub meets the stop on the rail (42 to 118 mm3 of overlap in every position), so the foot cannot be put in. But the builder may file the stop away. Say: "the side that is flat over its whole length, hub included, looks outward and leans on the stop. If the foot does not go in, turn it round".

## Do the repairs after round 3 hold?
| Repair | Holds? |
|---|---|
| Strip without its ridge | **yes.** Highest point of a waiting blank 5.0, tipped 5.6; bars at 6.4 when the ladder lies |
| Bars higher, lower edges slanted | **yes.** My estimate for the sag of a brace by its weight is up to 0.8 mm (hinged ends), so its middle may lie at 5.6 and come lower after months. Then it slides over the strip's slanted edges with less than its weight of 23 g. The tabs of finished plates still pass above (10.4 against 9.8) |
| Ribs on both rails | **yes.** A blank pushes the ladder's inner end up with 14 N (285 g) to 20 N (380 g). The way of the force is short: ear, lug, rail, rib, upper ledge. The crossbars do not carry it |
| Pocket and holes for silicone | **yes** for heat and pull. The shear lag formula is right in form, and the rest is tested at 80 C and 100 N on the first plate. New property, not in `glue.py`: the joint is a soft hinge, see below |
| Stage "wait" | **yes**, it moves what nobody had moved. The blanks in it are flat or tipped as one piece; that is enough there |
| Loose ladder in `plant.py` | **yes.** Limits of pitch and roll agree with the ribs as drawn |
| Tests 3.4, 4.5, 4.6 | **yes**, can be done as written: clamps, books at 102 mm (drawn 102.0 to 102.4), way back for the drive |
| Section 5 | yes, except for finding 4 |

**The rear edge over the bed.** DESIGN says that it stays about 12 mm above the bed at the end of "feed". The strip twists by about 0.9 degrees and the silicone gives by 0.3 to 1.0, and the chain of nine pieces in `plant.py` bends 2 mm less than the beam formula. Together that uses up about 7 to 11 of the 12 mm, and with a heavier sheet all. In the model with 2.2 to 3 degrees more, **the rear edge touches the bed**. It does no harm there:

| Sheet, extra, magnets | Push | Landing (y) |
|---|---|---|
| 285 g, 2.2 degrees | 19 N | -0.88 |
| 330 g, 2.2 degrees | 19 N | -0.93 |
| 330 g, 2.2 degrees, magnets 1.4 times as strong, 1.5 times the reach | 22 N | -1.19 |
| 380 g, 3 degrees | 17 N | -1.32 |

All four passed every proof. Only the text should change: "may touch the bed in the last part; that did no harm". Look at it in TEST_PLAN 5.

## Good enough, looked at
- **Teeth under a loaded finished plate.** When the ladder goes back in, its teeth (top 1.9 mm below the upper ledges) pass under the sagging sheet. Bare sheet: 1.9 mm of air or more. 500 g in the middle: 0.4 mm. A 400 g tower at the rear: the sheet would hang 0.1 to 0.4 mm lower than the teeth, so they lift it a little, with some newtons at most. The teeth are slanted on that side. The plate stays.
- **Pull on the leaning teeth** would lift the thin puller, but the arms come to lie under the hook rib after about 1.3 mm. The force closes between tooth and arm.
- **Sag of a finished strip** between its ledges: about 0.2 mm at its tabs. It does not reach the bars.
- **Gear 0.6 mm lower than drawn** (it lies on the bracket), rail 0.4 mm lower: the collar of the gear stays 0.3 mm below the rail.
- **Three changes in a row** with a real row: no plate climbs onto the sheet of the one before, yaw at most 0.2 degrees, sideways at most 1.1 mm. Pull 17 to 21 N.
- **Order of BUILD:** possible as written, with the early test on one wall.
- I did not repeat the long sets, and `spread.md` and `swap_55N.txt` are left out as asked.

## For the list of measurements
- How flat is a used plate? Lay it on two rulers at its side edges: how far does the middle of the rear tab hang below them (finding 1)?
- Weight of the plates that are really bought.
- After three changes: distance from strip to strip in the finished row (298 or 306).
- How far does the strip turn against the lip when the glued plate hangs by the ends of its strip?

## Too complicated?
No. Finding 1 makes a part smaller, finding 2 moves one window.

## Verdict
- **(a) Measuring: go**, with the sag test of finding 3 changed first, or it may stop the project for the wrong reason.
- **(b) Buying and printing after a "go": go.** Lower the block of the front bar and move the switch `full` before `front_bar` and `wall_right_full` are printed (for 3 places these are the only two printed parts that change). No bought part changes.
- **(c) Supervised tests: go.** Until finding 2 is repaired, count the finished plates yourself before each `rail N`.

# Independent review: mechanics and simulation, round 2

Reviewed: commit fb62f38. First pass without `mechanics_1.md`, then its repairs were checked. Own work in a temporary copy (`Temp/x1clite-review-mech2`, scripts in `calc/` and `sim/`): beam model of the ladder, plate model of the walls, the author's contact model with a ladder that is not rigid, solids for the assembly order. No printer, board or outside service was contacted. Everything here is CALCULATED or SIMULATED, nothing is measured.

**2 MUST, 2 SHOULD, 1 COULD.** Both MUST have one cause: **drawing check and simulation treat ladder and walls as perfectly stiff.** They are thin prints, driven at one side only. VERIFICATION names this ("Track, ladder and strip are rigid"), but nobody had put a number on it. The principle can stay; three kinds of printed parts have to change.

## MUST

**1. The ladder racks: its left side stays behind, and the new plate arrives crooked or not at all**
`cad/parts.py:197` (`rail`), `:230` (`rung`), `:236` (`puller`); hidden by `sim/plant.py:50` (one rigid body)
- The motor pushes only the right rail. The left feet, the left tooth and the bump for `in`, `park` and `out` are on the left rail. The two are joined by four flat bars (10 x 3.4 and 14 x 3.9 mm, 246 mm free) without a diagonal, so the frame gives way like a parallelogram.
- Stiffness at the left foot, solid PETG with E = 1900 N/mm2: **1.1 N/mm** (beam model with the play of 0.4 mm at the walls). An upper bound by hand, with all joints and both rails perfectly stiff: sum of 12 E I / L^3 = **2.7 N/mm**. Real joints with screws are softer.
- Feeding takes 8 to 14 N in the author's model, about half of it on the left. The left foot is then 3 to 6 mm behind. When the right end of the hook rib reaches the front bar, the plate turns about that point and pushes the left foot back further.
- I changed one thing in the author's model: the left side of the ladder hangs on the right one by a spring. Rigid, it gives his result again (y -0.82, 0.00 degrees). Ways end as on the board, 3 mm after the click. Rear corners of the plate rounded by 7 mm as drawn.

| Stiffness, N/mm | Result of "feed", three blanks |
|---|---|
| 1.0 and 1.1 | never reaches `in`: 340 mm used up, plate turned by 2.3 degrees |
| 1.1, friction 0.15 instead of 0.25 | `in` pressed, **`left` open**, 0.9 degrees |
| 1.5 | `in` after 339 mm, `left` open, 1.2 degrees |
| 2.0 | `in` pressed, `left` open, 0.9 degrees |
| 3.0 | passes, but the plate lies 0.35 degrees crooked on the bed (1.6 mm over its width) |
| 5.0 | passes, 0.19 degrees |
| rigid | passes, 0.00 degrees |

- So the queue would stop at "feed" in **every** change ("the new plate is crooked: the switch left is open"). It stops safely, nothing breaks. Moving front bar or switch does not cure it. The way out is not affected: with 1.1 N/mm "plain" and "block" both came out.
- **Smallest repair:** one flat diagonal between two neighbouring bars, in the height of the rungs (z 6.2 to 9.6: above the blanks, below the tabs of the finished plates at 10.4). By the same beam model one diagonal in the first bay gives 5.6 N/mm, two (first and second bay) 11.9. Take two: they are only 3.4 mm high, and one of them is pressed, not pulled, when the ladder feeds. A diagonal is about 310 mm long and fits diagonally on the 256 mm bed. Then `check.py` with them, and the simulation with the spring instead of a rigid ladder.
- Cheap test, to be added to BUILD 3.3: hold the right rail, pull at the left foot with 10 N. It may move by 2 mm at most.

**2. Nothing holds the rack at the gear: the teeth come apart long before 80 N**
`cad/parts.py:173` and `:197` (right rail), `:89` to `:97` (wheel and window), `:149` (`tie`); `docs/BUILD.md:74`; `cad/check.py:155` turns the gear with the rack in its perfect place
- Teeth with 20 degrees push rack and wheel apart with 0.36 of the pull: 29 N at 80 N. The rail can only lean on the **left** wall, 270 mm away. On the side away from the wheel it has nothing.
- The teeth reach 2.85 mm into each other. This is used up by three things together:
  - play of the ladder: 0.4 mm;
  - the right rail bends between its bars (226 mm free). When the pull begins, the wheel stands at y -385, almost in the middle between the bars at -251 and -476, the worst place. With the play included: 1.6 mm at 25 N, 2.5 mm at 45 N, 4.1 mm at 80 N (teeth counted as making the rail 1.6 times stiffer; without them 2.1, 3.5, 5.6);
  - the walls lean outward: they are held only near the table, by ties that bend. 2.2 mm on each side at 80 N, if the plastic were solid. With 3 walls and 20 % infill about a quarter more.
- Sum of play, rail and right wall alone: **the teeth lose each other at about 25 to 32 N.** Already from about 10 N less than one pair of teeth is in contact, and the ladder moves in jerks. With perfectly stiff walls it is about 50 N, with a perfectly stiff rail 42 to 48 N. No single one of them saves the 80 N.
- What happens: ordinary prints (13 to 29 N) run at the edge. A mixed row, a plate-size block or a tall print at the rear (44 to 68 N) make the gear jump. The counted way is then wrong, and the queue stops. **BUILD 6.9 cannot be passed:** at 85 N the gear jumps before the motor slips. The text ("less than 55 N: motor or driver is not what was ordered") sends the owner to the wrong part. The 4 : 1 gears repaired the torque, not the way to the rack.
- **Smallest repair:** close the force at the wheel itself, inside the right wall: a low rib along the top of the right rail (free space from z 17.2 to 22.5), and at the wheel a lip that hangs down from the upper ledge on the rail's inner side, x 257 to 255, 0.3 mm of air, some 60 mm long. By the drawing, lugs (top 17.2), feet and the tabs of the plates (from x 212 inward) pass below or beside it. Leave the lip open at both ends with a lead-in, because the ladder is pushed in from outside. Then the wheel can only push the rail against its own wall. Walls and ties need no change.
- After that the check should turn the gear once more with the rack 0.3 mm (the lip's play) away from it and ask for at least one pair of teeth in contact.
- How checked: rail in the beam model of finding 1. By hand, for the rail between two bars: 1.3 N/mm with hinged ends, 5 with clamped ends. Walls with plate elements (test strip equal to the beam formula, a mesh one third finer changes the sum from 4.22 to 4.11 mm). E of printed PETG is the weak number: 20 % more moves the limits by about 20 %, not to 80 N.

## SHOULD

**3. The drive cannot be put together in the order that BUILD gives**
`docs/BUILD.md:38`
- "`axle` into the bracket. Bracket to the wall. `gear` onto the axle." The big wheel lies in a slot of the wall that is 12 mm high, and the axle reaches 46 mm above it. To slide down onto the axle, the wheel would have to pass through the wall (overlap 360 mm3 at 3 mm above its place, 5878 mm3 at 20 mm). Putting the axle in last, from above, fails as well: the wall above z 28.5 is in the way by 1.75 mm.
- **It works in this order, without a change to any part:** motor and pinion on the bracket, axle into the bracket, gear onto the axle, then the whole unit sideways into the wall's window, 4 screws, then the cap. Tried in steps from 40 mm outside to its place: no overlap with wall or rack. The pinion's teeth have to find the gaps of the rack, so move the ladder a little by hand.
- `check.py` looks only at the finished state ("key" included). The same kind of question (can it get there?) was asked for the screws, not for the parts.

**4. The posts follow `BED_SIDE`, but keep only 0.5 mm of air**
`cad/parts.py:113`, `cad/check.py:138`, `docs/MEASURE.md:40`, `cad/spread.py:6`
- With `BED_SIDE` = 0 there are 2 mm between bed and post. From 1.5 mm on only **0.5 mm** is left, and up to 4 mm counts as "go". But the track is set by eye ("1 mm of air at each ear"), the ring of the anchor has 0.5 mm of play, and the plate that serves as the gauge may itself lie 1 mm to the side on the bed. The bed then comes down on the top of a post, with the force of its own drive.
- The check moves the bed only exactly in the middle, and `spread.py` tries no other `BED_SIDE`.
- Repair: `POST_X = -(BED_SIDE + 2)`, "no go" above 2.5 mm (then 3.5 mm of the strip's ear still meets the post), the bed 1.5 mm to each side in the stage `static`, one line with `BED_SIDE=2.5` in `spread.py`, and in BUILD 7.4: look at the air between bed and posts, not only at the ears. No change if your bed measures 0.

## COULD

**5. Pinion height.** BUILD asks for 0.5 mm of air above the bracket, the drawing has 0.2 (`motor_pinion`: z -27.4, bracket -27.6). On many motors of this kind the flat begins only some 7 mm above the flange (ASSUMED, look at yours), so the pinion may stop about 2 mm higher. That does no harm: 6 of 8 mm of the big wheel still mesh. Say so, or somebody drives it on with a hammer.

## The repairs after round 1
| Finding of `mechanics_1.md` | Holds? |
|---|---|
| 1 foot screws, 2 pawl block screws | yes: 12 and 10 mm in BUILD, BOM and the check |
| 3 bracket screws behind the motor | yes, all four are free with the motor in place. But see finding 3 above for the order |
| 4 motor force | torque: yes, the arithmetic is right (111 N at 1.2 A without losses). The larger wheel fits. **At the rack: no, finding 2.** The author's 80 N results are valid only for a gear that cannot come apart |
| 5 landing near the stops | yes, the text now asks for 1.2 to 1.5 mm and no value under 0.7 |
| 6 bed in the check | half: it is there, but only in the exact middle (finding 4) |
| 7 pawl with tape, 8 seats for the heads, 9 to 11 text | yes |

- **All screws and the key room:** list and count agree with BUILD and BOM (43, 4, 66, 2, 2 = 117).
- **Switch `in`, turned:** the drawing is right, the lever is met from its free end. Holder, screws (tip 1 mm short of the inner face) and plug are clear. Stage "click" looks at the ladder without sideways play. 0.4 mm of play moves the click by about 1 mm; the 3 mm behind it cover that.
- The way out still works with a racking ladder (21 N and 43 N, `exit` and `out` pressed).

## For the list of measurements (nothing I can decide here)
- Stiffness of the printed ladder and walls: finding 1's test with 10 N, and at the wheel: how far does the rail move away when the scale pulls with 25 N?
- Strip after gluing, on a **warm** bed: PETG grows about five times as much as the steel lip. My estimate is 0.5 to 1 mm of lift at the strip's ends; the head has 1.5 mm. MEASURE D uses tape, which gives way, and does not show it. After the first gluing: bed at 60 C, ten minutes, straight edge over plate and strip.
- The real switch boards: height of plug and cable. Try one board in one holder before printing all five.

## Good enough, looked at
- Strength: bars of the ladder 26 N/mm2 at 80 N, 7 at 25 N; axle about 13, hub of the gear 2 (shear). The problem is stiffness, not breaking.
- Layers run the right way in hook rib, strip and gear teeth. The ladder can be slid in from the outer end with everything on it.
- Leaning teeth lift the ladder by at most 1.5 mm, until their tips touch the strip. The wheel still has about 6.5 mm of the rack's height then.
- Peeling, pawls, ledges and hand-overs of the plate: no new error found. I did not repeat the full sets, and I did not look at the queue.

## Too complicated?
No. The one-sided drive is a fair saving, but it needs the diagonal and the lip. A second gear on the left would be the expensive answer to the same question.

## Verdict
- **(a) Measuring: go.** Nothing above changes MEASURE A to D, except the limit for `BED_SIDE` (finding 4).
- **(b) Buying and printing after a "go": not yet.** 1 and 2 change the ladder, the right rail and a right wall. The bought parts stay the same. After the repair: print the ladder and the wall with the drive first and do the two tests with the scale before the other 1.5 kg.
- **(c) Supervised tests: go after that.** Without the repair TEST_PLAN stops at step 2 or 3, on the table, without danger to hands or printer.

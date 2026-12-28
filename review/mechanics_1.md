# Independent review: mechanics and simulation, round 1

Reviewed: commit 5e39a40. While I worked, the author changed the documents and added a tie at the outer end; the lines of `cad/parts.py` that are named here had not changed in the last diff I read. Own runs: in a temporary copy, one simulated change at a time (5 changes), collision checks with one process. No printer or service was contacted.

**3 MUST, 4 SHOULD, 4 COULD.** The three MUST have one cause: **no screw is in the drawing check.** `cad/check.py` knows parts, switches, motor and printer, but not the 114 screws of BUILD. I put every screw (3.0 mm shaft, 5.5 x 3 mm head, lengths from BUILD) into the assembly and moved it. All three are cheap to repair, and nothing about the principle has to change.

## MUST

**1. The 16 mm screws of the outer feet press the switch `out` far too early and run into the pinion**
`docs/BUILD.md:31`, `cad/parts.py` (`FT`, `rail`, `RACK`)
- A foot on a rail reaches out to x = 7.4. A 16 mm screw under its head ends at x = -8.5. At the height of the pivot (z 13.4) the rail ends at x = -5.4, so the tip stands out by 3.1 mm.
- *Left rail:* the lever of `out` clicks when something pushes it to x = -7.95. The tip of foot 1 (y -359.4) reaches the lever (y -439) after **79.6 mm** instead of 324. The board takes that for the end of the way and stops about 3 mm later. The queue refuses it ("clicked after ... mm instead of 318"). **Every change would stop at "out" with the plate a quarter of the way out.**
- *Right rail:* the same screw stands in the gap between two teeth of the rack (rack: y -399 to -47). It meets the pinion when the ladder is 25.6 mm outside of `in`: 13.9 mm3 of steel inside the pinion's tooth. The gear jams or breaks there on every way, in and out.
- Repair: **12 mm** screws for the feet on the rails (tip at x = -4.5, 5.5 mm of thread). Tried: no click, no overlap with the pinion. The two on the puller keep 16 mm (tip at x = -2.6). BOM: 2 x 16 mm, 4 more of 12 mm.
- Checked: solid overlap with the turning gear in steps of 0.4 mm; screw against the drawn free lever: overlap 2.7 mm3.

**2. The 12 mm screws of the pawl blocks stand in the way of every blank, and of the front bar**
`docs/BUILD.md:23`, `cad/parts.py` (`pawl_block`, `PB`)
- The head sits 5 mm above the wall's outer face, and block and wall together are 10 mm thick there. So 12 mm come out **2 mm inside** the wall, at x = -7.
- Upper screw (y -15.5, z 4): exactly at the height of a blank's strip (z 0 to 5), whose end is at x = -8. Free width between the two tips: 272 mm. The strip is 274 mm wide. A blank stops about 6 mm before its place, always. A plate that goes up with the bed would scrape there too (up to 14 mm3).
- Lower screw (y -26, z -9): runs 2 mm into the solid end block of the front bar, which has no hole there. It pushes the bar out of place.
- Repair: **10 mm** screws (flush with the inner face). Tried: 0 overlap with blank and bar.

**3. Two of the four screws of the drive bracket are behind the motor: it cannot be put on as BUILD says**
`docs/BUILD.md:37-38`, `cad/parts.py` (`BR_Y`, `BR_Z`, `drive_bracket`)
- Motor body: x 278.3 to 320.7, y -432.1 to -389.7, z -72.6 to -32.6. The screws at y -429 (z -43 and -58) lie on an axis that goes through it. A key cannot reach them.
- The other order (bracket first, motor after) fails too: their heads end at x 280, 1.7 mm inside the motor. The chamfer of a real NEMA17 corner gives back about 1 mm at most, and not over the whole head.
- With only the two screws at y -361, the motor (centre 50 mm away) hangs on one edge, and the gears are pushed apart just when it pulls hard.
- Repair: move these two screws beyond the motor (y about -440, shelf and foot of the bracket longer by some 12 mm), or put them above the shelf where a key can get in; then check the wall's window. Afterwards run the check with screws and a 20 mm long key in front of each head.

**For all three:** add the screws, with heads, to `check.py` (stages static, ladder, feed, rise, row), also for more places: there every further foot has the same screw. My script is about 40 lines of positions that already stand in `parts.py`.

## SHOULD

**4. The motor will probably slip at 50 to 75 N, not at 80, and BUILD then tells the owner to give up**
`docs/VERIFICATION.md:23`, `docs/BUILD.md` 6.9, `docs/TEST_PLAN.md` step 2, `sim/plant.py` (`pull=80`)
- 0.44 Nm is the holding torque with **both** coils at 1.5 A. In microsteps an A4988 set to 1.2 A gives 0.44 x 1.2 / (1.41 x 1.5) = 0.25 Nm. Times 3 / 9 mm: 83 N **without any loss**. With 90 % for the gears 75 N, with the 70 % that VERIFICATION names **58 N**. At 1.0 A: 48 to 62 N. The table's "80" and "65 to 70" need gears without losses. While the motor turns it gives less still.
- Consequences: (a) "if it slips below 65 N, stop: motor or driver is not what was ordered" can hit a machine that is quite all right, after the money is spent. (b) The simulation lets the ladder pull with 80 N. In the new `swap.txt` a tower at the rear needs 57 N, a plate-size block 52 N, 1 kg 61 N. These pass in the model and may slip in reality. Ordinary prints need 13 to 30 N, a mixed row 42 N: no problem.
- Repair: correct the number; set the simulation to 55 N and see what passes; let BUILD pass from about 50 N, with a smaller limit for heavy parts at the rear as long as it is below 65 N. MEASURE C ("more than 60 N: no go") should name the same number.
- CALCULATED; the real gear losses are unknown.

**5. A plate that lands on the rear stops is noticed only by the eye, and the test plan sets the machine close to it**
`docs/TEST_PLAN.md` step 6, `cad/parts.py` (`anchor`: ring with 0.5 mm of air, slots)
- Drawn, a plate lands about 1.0 mm in front of the stops (0.8 to 1.6 in 34 cases). I moved the stops toward it, as if the track stood too near. 1.0 mm: still good. **1.8 mm: the rear lies on the stops, 0.8 mm above its place. All switch proofs pass.** Only the witness is left, who has to see 0.8 mm at the far end in a camera picture. Then the head prints on a sheet that is hollow at the rear.
- Step 6 asks for a mean of 0.5 to 1.0 mm and allows a spread of 1 mm. That is 0 to 1.5 mm, although the text says "never 0". The rings give another +/- 0.5 mm, and whoever refills pushes the track toward the printer.
- Repair: mean 1.3 to 1.5 mm if MEASURE D passes 2.0 mm (otherwise as large as D allows); demand that the smallest single value is at least 0.7 mm; a mark on the table at the track's edge, looked at in the question "begin"; look at the gap at the rear again after the first refilling.

**6. The bed itself is not in the collision check, and MEASURE does not ask for its edges**
`cad/check.py` (`shapes`), `cad/parts.py` (`ref_printer`), `docs/MEASURE.md` part A
- The bed passes the posts, front bar and wall ends at every change, and it lies directly behind the strip's tongue. In the drawing there is only the plate, and the simulation begins the bed at y = 2. Air, if the bed is exactly as large as the plate: posts 2 mm to the side (and 0 mm in y), tongue 3 mm, front bar 12.5 mm.
- If the bed or its frame stands out more than 2 mm sideways at the front corners, it hits the posts with the force of its own drive. If its front edge stands out more than 3 mm, the strip does not fit under the lip.
- Repair: one row in MEASURE A: "how far do bed and bed frame stand out beyond the plate, at the front and at both front corners, over the upper 60 mm of their height?", a parameter, and the bed as a block in `check.py` (stages static with Z100 to Z245, rise, peel).

**7. TEST_PLAN 8 expects a stop that does not come: "a pawl held up with tape"**
`docs/TEST_PLAN.md` step 8, `sim/swap.py`
- Simulated with the left pawl held up at 70 degrees or more: the strip rests on the other pawl and on the ladder's teeth, the plate comes off, goes out (25 N), the new one lands well. Every proof that the program has is fulfilled. Only the model sees the pawl. This is good news for the design, but a careful tester would end here, because the step reads "it stops each time".
- Repair: write "may pass or stop; the plate must not fall and no print may start on it", and look at the pawls once per row of jobs, since no switch does.

## COULD

**8. Heads that do not find their seat.** The crossbars of `puller` and `rung_end` (top z 9.6) cover the lower edge of the screw heads at z 11.2 by 1.15 mm, 2 screws each. Cut a pocket there or raise the holes. The head of the inner foot's screw (to x = 16.5) can touch the tab of a finished plate that stands 1 mm to the side (x = 16.0) when the ladder goes back in: a flatter head, or this foot 1 mm nearer to the wall, solves it. `cad/parts.py` (`lug_screws`, `FOOT_IN`).

**9. Numbers in the text.** The plate tilts more than "up to 12 degrees" (`OPERATION.md`, `VERIFICATION.md`): in my run with the tall tower at the rear 18 degrees under the print and 23 at the front. Its top leans 31 mm toward the rear, to y = 271; with the allowed 160 mm and Y 250 about 283. "2 mm above the teeth" at `clear` is 1.6 mm (0.8 before rounding): `Z_CLEAR` in `params.py` does not follow the shape of the tooth. "Nothing slides over the soft magnet sheet" (`DECISIONS.md`): the rear edge of the sheet slides about 15 mm on it while the tower goes out. Harmless, but look at the sheet in the test plan.

**10. Glue.** BUILD says to sand the lip, but not the strip's tongue. Epoxy holds badly on smooth PETG. One more word: sand both. The text also puts the strip "against the front edge of the body"; it stops at the front edge of the **lip**, 10 mm before the body.

**11. Glass door.** With the door at x = -34 there are 13 to 17 mm between it and the heads of the front bar and of the holders `in` and `park`, but step 6 of the test plan turns just these. Say: open the door further, or use the long end of a key with a ball head.

## For the list of measurements (nothing I can decide here)
- Edges of the bed and its frame (finding 6), height of the rear stops (drawn 1.0 mm; higher ones make finding 5 worse).
- Free room behind the bed at 180 to 260 mm above the table, up to y = 285: tall prints lean back.
- Sag of a real plate: hold it level by its strip, measure how far the rear hangs. Model: 15.5 mm with a sheet of 270 g; by hand 10.6 mm of bending plus 7 mm from play. A plate sold for this printer is listed with 380 g: about 22 mm, 8 mm of air left over the bed. The case `thin_sheet` (0.4 mm) has 0.3 mm left. Above 25 mm: no go.
- Pull of the motor and real loss of the gears.

## Good enough, looked at
- **Drawn printer:** plate (0 to 258, -10 to 266) equals Bambu's plate mesh. Sill 43.6, side opening and front beam (404 mm above the table, so nothing in the way of strip or print) agree with the published P1P frame.
- **Forces by hand.** Tipping: 80 N at 114 mm height = 9.1 Nm against 11.6 Nm (track and three blanks). Sliding: the printer's feet hold it, and friction in the track does not act on the table. Rack teeth 28 N/mm2 at 80 N, 9 in ordinary use. Pawl about 6 N/mm2 at 21 N. Strip, hook and lip are far from their limits. Layers run the right way in strip, pawl and walls.
- **Hand-overs.** First plate laid 1.5 mm to the side, 1.6 mm too far in and turned by 0.5 degrees: passes, and comes out straight. Bed 1.5 mm too high or low: passes in the author's cases, and by hand the hook clears the teeth by 0.1 mm at Z175. Ladder up to 1.2 mm short of `in`: the hook still comes down behind the teeth; beyond that it touches their tip and pushes the unpowered ladder in.
- **More places:** I ran `check.py` for 5 places (6 jobs) again (static, ladder, row, feet): no clashes. The bad lines for `SLOTS = 4` and `5` in `spread.md` are from the older state.
- **Parts:** all fit and print without support, wall joints and ties have the right screw length, raised feet touch nothing on the way out.
- **Simulation:** the new results without the false edges are believable (13 to 30 N, 42 N for a mixed row, 52 to 61 N for the hard cases). Open simplifications that matter most: no screws, 80 N of pull (4), the ladder cannot lift by the 1.5 mm that the leaning teeth allow, sheet stiff from left to right. `cosim.txt` and `jolt.txt` for this state were not finished when I ended; I did not judge them.

## Too complicated?
Hardly. One motor and one moving frame are close to the least for this job. What could go: six lengths of rail and walls with different names, if holes for all switches were in every wall. I would not touch it now.

## Verdict
- **(a) Measuring: go**, with the rows for the bed's edges, the room behind it and the sag added.
- **(b) Buying and printing after a "go": not before 1 to 3 are repaired** and the screws are part of `check.py`. Finding 3 changes a printed part, 1 and 2 only the lengths of screws.
- **(c) Supervised tests: go after that**, with 4, 5 and 7 corrected in the text. The path of the plate itself I could not break with single errors of up to 1.5 mm, except for the landing on the rear stops (5).

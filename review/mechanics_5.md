# Independent review: mechanics and simulation, round 5

Reviewed: commit 27764b9. (While I worked, a later commit appeared in the repository; it is not part of this review.)

Own work in a temporary copy (`Temp/x1clite-review-mech5`: `probe.py`, `marks.py`, `hand.py`, `sim/jolt2.py`, `sim/rowin.py`, `rowin2.py`, `rowin3.py`). No printer, board or outside service was contacted. Everything is CALCULATED or SIMULATED, nothing is measured. I made my own pass over drawings, simulation, BUILD, MEASURE and TEST_PLAN before I opened `astra/review_1.md`; HISTORY and DECISIONS, which name its findings, I had read earlier, as the brief asks.

**1 MUST, 1 SHOULD, 3 COULD.** The MUST is one sentence in OPERATION, no part has to change. The inner stop, the calibration at its gap, the marks, the door height and the heights that follow `PLATE_T` hold.

## MUST

**1. "Refilling" tells the person to push blanks "as far in as they go". A blank that stands more than about 50 mm too far in lies under the bed, no switch feels it, and the bed comes down on it**
`docs/OPERATION.md:53` against `docs/OPERATION.md:6` and `cad/params.py` (loading marks)
- "As far in as they go" is left over from the time before the marks. The same sentence says "as in step 1", where the marks are. The two contradict each other, and a person in a hurry follows the last words.
- Nothing gives a stop at the marks. A blank slides with 1 to 3 N, pushes the ones in front of it along, folds the feet of the parked ladder, and meets the first real stop at the front bar, 315 mm further in than blank 1 belongs. That happens above all when the lower level has run empty, which is when one refills.
- **Pushed in as far as it goes, it falls into the printer.** The middle ledge that holds a strip down ends 47 mm in front of the plate's body, and the ladder, which holds it in the last part of a feed, is parked. The middle of the plate's weight is then 140 mm behind the end of the ledge. In the model the blank tips by about 70 degrees, hangs with its hook rib on the front bar, its rear edge under the bed, **and `left` and `right` are both open** (`sim/rowin3.py`: 300 mm too far in still lies, 311 mm tips).
- **Anywhere between the marks and the bar both switches are open as well, and nothing tells.** Nobody asks "begin" during a row, the count is right, and the first look at the bed comes only after the bed has gone down.
- Contact model of the author, blank 1 moved inward by hand, `clear`, `hook`, `hang`, `grip`, `peel`:

| Blank 1 too far in by | Its rear edge | `left`, `right` | Bed's drive while it goes to `low` |
|---|---|---|---|
| 0 | 50 mm in front of the plate | open | nothing |
| 50 mm | at the plate's front edge | open | nothing |
| 70 mm | 20 mm over the bed's way | open | **pushes with 1380 N, from Z223 on** |
| 100 mm | 50 mm | open | **1190 N, from Z217 on** |
| 311 mm (as far as it goes) | tipped, hangs into the chamber | open | **2580 N**, over 300 N from Z238 on |

- The newtons are those of a stiff model with a bed drive that never gives way. They only say: the bed runs onto it with whatever its drive has. With 100 and with 220 mm I ran the whole change (`sim/rowin.py`): it stops only at "out: blocked", after the bed has done its work. The real bed also has a frame below its surface, so it can meet the blank earlier, perhaps while the last layers or the end code lower it.
- DESIGN says itself that nothing can stop the bed and that its drive is stronger than the track.
- **Smallest repair:** in line 53 replace "always as far in as they go" by "each to its own marks, **never further**: a blank that stands more than 50 mm too far in lies under the bed, and no switch feels it". The same half sentence belongs into the queue's text "no blanks are left. Put some on the track" (`control/x1cqueue/runner.py:271`) and into TEST_PLAN 6 ("push blanks in"). If you want a guard for nothing: when three blanks go in at once, only the third has to stand at its mark; it pushes the others to 677 and 371, inside of their marks.
- Checked by: simulation as above, positions from `params.py`.

## SHOULD

**2. The weight test of the silicone falls off the books as it is written**
`docs/BUILD.md:66`
- The strip is clamped to its two battens, and the battens lie on piles of books. The plate hangs out to the rear, its middle 128 mm behind the front of its body; the rear edge of the battens is 13 mm in front of that. A sheet of 285 g tips with 394 Nmm, one of 380 g with 526 Nmm. The batten is 22 mm wide: 36 to 48 N would have to hold it down at its middle. Its own weight is about 0.2 N.
- So strip, battens and plate fall backward together, with a plate just glued. Or the person supports the plate, and the test tests nothing. It is the only test of the load that Astra's finding 5 was about, and it comes twice.
- MEASURE C says "weigh the battens down or tape them"; tape is not enough here.
- **Smallest repair:** "Battens along the edge of a table, the plate hanging out over the floor, each clamp around strip, batten **and table top**." The two clamps of the BOM list do that if they open about 60 mm: say so there. The tabs and the hook rib hang 16 and 13 mm below the strip, in front of and between the battens of 20 mm, so nothing else touches.
- Checked by: hand calculation (`hand.py`).

## COULD

**3. After TEST_PLAN 6 the step "grip" no longer reaches the hook rib, although TEST_PLAN 5 demands it**
`cad/params.py:59` (`HOOK` 7.0), `firmware/changer/logic.h:15`, `docs/TEST_PLAN.md:17-18`
- Way from the ladder's place to the rib, by the drawing 6.3 mm for a plate that lies 0.8 mm in front of the stops:

| Gap at the inner stop | plate at 0.8 | at 1.5 (upper end of the wanted mean) | at 2.0 (largest single one) |
|---|---|---|---|
| 3.2 | 6.2 | 6.9 | 7.4 |
| 2.6 (drawn) | 6.8 | 7.5 | 8.0 |
| 2.0 | 7.4 | 8.1 | 8.6 |

- The board goes 7 mm out and reports "grips" in any case. So with the landing that the plan asks for, the teeth stand 0.5 to 1.6 mm away from the rib. A careful person who looks again after step 6 sees that step 5 now fails, and has nothing to turn.
- **It does no harm in the model:** 9 times peel and pull-out, the pull at real speed, with the plate at 1.5 mm, the ladder 0.6 mm further in, so 1 mm and more of air (tower, middle, wide, bare, block; random weights, friction, magnets): all came out, pulls of 9 to 63 N; the one that I compared with full contact needed the same 60 N. The plate creeps against the teeth by itself.
- Smallest repair: a sentence in TEST_PLAN 5, "at the hook rib or up to 2 mm behind it". Better, if the board is compiled anyway: 9 mm instead of 7 (`HOOK`, `GRIP_WAY` and the number in `change.py` together); the motor slips when it meets the rib earlier. Then run `jolt.py` once more.

**4. One day may be short for silicone that is shut in between steel and PETG**
`docs/BUILD.md:57,61`
- This kind of silicone hardens from the air inward, by a few millimetres in the first day (general knowledge, not looked up). Here air reaches it only through 11 holes, 3.75 mm deep above the pocket and 12 mm apart, and through a gap of 0.1 mm at the edges. The middle between two holes is about 8 mm from the air.
- Then weight, 100 N and 80 C would come while it is still soft: a good joint fails the test, or it creeps by some tenths.
- Smallest repair: in the trial (step 1) also look whether it is **hard in the middle between two holes**; if not, wait three days more, and give the plates the same time. It costs nothing but patience.

**5. The gauge of a bought plate leaves out what the glue needs**
`docs/BUILD.md:56`
- `LIP_OPEN` is measured on the owner's plate, before the others are bought. Whether the openings of the bought ones begin at the same place is not asked. If they begin further left, silicone comes up through them at the printing side.
- Smallest repair: add "the openings in the lip begin no further left than `LIP_OPEN`". Thickness needs no gauge: the strip is glued with its top and the printing side on the same table, so 0.5 to 0.75 mm all come out level; 0.8 mm lifts the strip by 0.05 mm, inside the 0.1 that is allowed.

## The findings of Astra that belong here

| # | Repaired? | How I checked it |
|---|---|---|
| 1 inner switch | **closed.** Clicks too early: `reach` stops the change before the bed comes down. Never clicks: the flag meets the block. Everything of the ladder then stands at least 4.4 mm in front of the bed (1.9 mm with `BED_FRONT` 2.5) | below |
| 5 silicone | **closed in the drawing and in the instructions**, but its new hanging test cannot be done as written (finding 2). Volume: pocket, gap and 11 holes need about 1.0 ml; a round bead of 4 mm gives 1.7, one of 5 mm 2.6. So 4 mm is enough; the rest leaves through the holes, which is wanted | `hand.py` |
| 6 waiting blanks | **closed.** The puller is left out of the check on purpose, with the reason in the code. Under rungs and braces 1.4 mm of air stay with the ladder on its ledge, so the 0.5 mm card has to pass. Tape beside every strip shows a blank that is dragged. The 5 mm card in TEST_PLAN 8 is gone | drawing, stage "wait" |
| 7 loading marks | **closed for the first loading**, not for refilling (finding 1). Marks for 3 places: 358 to 406, 673 to 721, 983 to 991. At both ends a foot stands or falls behind the strip with 4 to 6 mm to spare. If marks 2 and 3 are used at opposite ends, plate 3 pushes plate 2 along, inside its marks. The track ends at 991. The advice for two places is gone | `marks.py` |
| 9 simulation | **closed.** The front bar has its new height in the model, `three_changes` is in `sim/swap.txt`, `magnet_double` has to stop for the right reason. The 55 N set is older, and VERIFICATION says so | files |
| 10 door, landing, longer plates | **closed.** With 72 mm and Z240 `max_height` becomes 145. The formula leaves out the 0.65 mm of the plate; the 3 mm in reserve cover that. Each single landing now has limits, and `PLATE_L` is gauged | calculation |
| 11 cap of the drive | **closed.** Cap first, then bracket. The way up above the cap is free | drawing |
| 12 trials before buying | **closed** for the mechanical part: plate empty, clips and cards out; tape of 0.5 to 0.7 mm in the pocket of 0.5 plus 0.1 mm of air fits | MEASURE C, D |

## The inner stop in detail
- **Strength** at 85 N: flag 11 N/mm2 with the load in the middle, 20 if only its upper edge carries, across the layers (PETG stands about 25 to 35 there). It stands 6 mm long in the direction of the push, which is right. Block on the ledge 2.3 N/mm2 in shear, inside the layers. The blow of the motor's rotor and the ladder at 25 mm/s is far below 1 mJ: nothing.
- **Rail, gear, lip:** 85 N is what teeth, rail and lip carry anyway when the motor slips during "out". Push and stop are 16 mm apart sideways and 7 mm in height; over a rail of 0.7 m that is 1 to 2 N at the walls. The gear pushes the rail away with the same force as at 80 N in `sim/frame.py`.
- **Printing:** the wall lies on its outer face; the block grows out of the ledge at 45 degrees and its other faces stand. The flag stands upright on the puller. No support.
- **What the check does not move, and I did** (`probe.py`, with screws): the first right foot, which the stage leaves out, at the stop and swinging past the block from 0 to 80 degrees with 0.4 mm of play to both sides: clear, because foot and hub stay below the block. The front bar moved by up to 2.5 mm to both sides, against everything that stands still and against the ladder on its way: clear.
- When `in` fails on the way in **with a blank**, the feet press that blank against the front bar before the flag reaches the block. The bar holds that by the friction of four screws in slots, by hand about 100 to 300 N, against 85. Look at its place after such a stop.

## The ladder's place by the gap
- A gap of 2.0 to 3.2 is a ladder 1.1 mm inside to 0.1 outside of its drawn place; with the 1.2 mm of `reach` 2.3 inside to 1.3 outside. The check covers exactly that. I went further: plate 2.0 mm in front of the stops, ladder 1.4 outside, 2.4 and 3.1 inside, 1 mm to both sides: **teeth, arms and strip stay clear.** So even a ladder that stands at its stop is not hit.
- Feet: at the smallest gap they press a blank about 1 mm too far against the bar; ladder and motor give way there. At the largest they end 0.1 mm short, and the front switches click 1.5 mm before the end. Both good.
- Both `reach` and gap are read without a load; the left rail stays behind by up to some tenths when it pushes blanks. The 1.2 mm have room for that.
- The gap is easy to reach from above. Direction ("too large: `in` toward the printer") is right, and the holder can be moved by 1.5 mm.

## Heights that follow the plate
`PLATE_T = 0.8`: I ran all 13 stages with the repaired `parts.py`: **0 clashes**, a raised foot passes the strip with 1.3 mm. The old row in `spread.md` can be replaced.

## Silicone under load
Hanging out from its strip: 386 Nmm (285 g) and 514 (380 g), 0.26 and 0.34 N/mm2, as in `sim/glue.txt`. If it does not stick to the PETG at all and only the plugs in the holes hold: 0.9 and 1.2 N/mm2, against 1.8 from the data sheet that VERIFICATION names. That is enough for the half minute in each change, not for hours. It has to stick to the lip in any case, and only the tests can show that.

## Only a measurement can tell
- How thick the X1C's bed with its frame is, and so how early it would meet a blank that stands too far in.
- Whether silicone holds on the sanded underside of a lip that is coated with PEI, and how long it takes to harden.
- Spread of the landing, of `reach` and of the gap over some days.
- How strongly the front bar's screws hold after some weeks.

## Good enough
Peeling, grip, feed, landing, row, lip at the drive, braces, feet, marks, stop. I would not add a part. If something is to go: nothing in the mechanics; the calibration of `in` is the most laborious step, and it is needed.

## Verdict
- **(a) Measuring:** nothing stands in the way.
- **(b) Buying and printing after a "go":** nothing stands in the way. No drawing has to change. Correct finding 2 before the first plate is glued.
- **(c) Supervised tests:** yes on the table. **Before the first refilling in front of the printer (TEST_PLAN 6) the sentence of finding 1 has to be corrected**; it is one line. The rest can wait.
- Running without a person in the room: not claimed, and not released here.

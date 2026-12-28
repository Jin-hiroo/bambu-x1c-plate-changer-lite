# Independent review 10: mechanics and simulation

Reviewed: commit 658abe1, first the changes since e7ff824, then the rest of the part "Mechanics and simulation". Experiments in a temporary copy (`Temp/x1clite-review-mechanics10`: `cad/w.py`, `cad/mark.py`, `cad/cnt.py`, `sim/long.py`, `sim/push.py`, `sim/fr6.py`, `sim0/pullc.py`, `sim0/lastb.py`). No printer, no board, no outside service. Everything is CALCULATED or SIMULATED, nothing is measured.

**0 MUST, 2 SHOULD, 3 COULD.** No drawing has to change. The new windows are right. The long track carries its load. What I found are two places in the text where a careful person gets a wrong answer: one loading mark, and the print with which the pull is measured.

## SHOULD

**1. The pull test does not say which print, and that decides between 7 N and 70 N**
`docs/MEASURE.md:72` ("a real print on the plate: about 200 g, in the rear half, at most 70 mm high"), `:74-78`, `docs/OPERATION.md` ("Your own limits")
- The pull is not a number that grows slowly with the magnets. Either the rear edge has come off by itself when the bed is down (then 5 to 16 N of friction), or it still sticks (then 55 to 80 N). What tips it is how much of the rear a stiff print holds together. I ran the way of `swap.py` up to 45 mm out, at real speed, with the plate held by the ladder and also with nobody holding it, as in MEASURE C:

| Magnets (`p0`, `lam`) | bare | 200 g, 50 x 50 x 70 | 200 g, 120 x 80 x 70 | rear tower 150 mm |
|---|---|---|---|---|
| model (4000, 1.0) | 12.6 (`swap.txt`) | not run | 12 (9) | 56 (56) |
| 5000, 1.1 | 6 (16) | not run | **70 (68)** | 69 |
| 5700, 1.0 | 5 | **7 (12)** | **69 (67)** | 77 |
| 5000, 1.25 | 6 | 6 | **64 (63)** | 70 |
| 5700, 1.25 | 8 | 7 | **72 (80, blocked)** | 80, just out |

  In brackets: nobody holds. With a longer reach (5000, 1.5) the four are 32, 8, 77 and 73, with (4000, 1.5) they are 8, 8, 14 and 60. One run with a flat 8 mm sheet of a print became unstable and is not counted. Small part: centre at Y180, block: centre at Y195 (Y155 to 235). Both are "200 g, rear half, 70 mm high".
- So the same printer gives "go, no restriction" with a small part and "no go" with a wide one. With magnets 1.25 to 1.4 times as strong as the model (its own jolt runs go up to 1.3) the small part hides that a high tower needs all of the motor. Then a stiff print at the rear may block: the queue stops, a print is lost, nothing breaks.
- The other way round, the block as the only number is too strict: 64 to 72 N is a "no go" by the table, although in the same runs the plate came out at 80 N, and bare plates and small parts need under 20.
- Second gap in the same table: pull and motor are judged one by one. A pull of 58 N is a "go" (with restriction), a motor that slips at 56 N is "all right" (BUILD 6.9). Together the plate does not come.
- **Smallest repair, words only:**
  - C 4: "a block about **120 x 80 mm, 40 to 70 mm high, its middle at Y195**, 10 to 15 % infill", and bare plate as now. Its size matters, its weight hardly.
  - Table: the bare plate decides about go or no go (limits as now). The block decides about the restriction: more than 40 N means nothing high, stiff or heavy in the rear third. More than about 70 N with the block, or anything that moves the printer: no go.
  - OPERATION and BUILD 6.9: "the motor has to slip at least 15 N above the highest pull of the prints that you allow".
  - "a plate-size block about 45 N" is an old number: `swap.txt` says 54 now.
- What I am sure of: the model is bimodal, and the footprint tips it. What I am not sure of: where the real magnets stand.

**2. The last loading mark is measured from the wrong end: a normally shrunken print leaves nearly nothing of it, above all on the long track**
`docs/BUILD.md:22` ("in mm from the row's inner end"), `cad/params.py:81-83, 91`, `docs/TEST_PLAN.md:14`
- The mark is drawn with a ruler. The last pair of feet stands where the **printed** ladder and the **printed** walls (switch `out`) put it. PETG that cools from about 80 C to 20 C becomes 0.36 % shorter (6e-5 per degree, the value behind `sim/glue.py`); 0.2 to 0.5 % is usual unless the slicer makes up for it. Nothing in the project speaks of it.
- I moved the last feet of the drawing toward the printer and let them swing down behind the last blank, in steps of 0.5 mm:

| | 3 places | 6 places |
|---|---|---|
| Way from the posts to the last feet, ladder out | 0.99 m | 1.94 m |
| Too short at 0.36 % | 3.6 mm | **7.0 mm** |
| Mark at its outer end (988 / 1933) works up to | 0.25 % | **0.13 %** |
| Mark in the middle | 0.50 % | **0.26 %** |
| Mark at its inner end (983 / 1928) | 0.75 % | **0.39 %** |

- What happens then: the feet come down on the strip instead of behind it. In the simulation (3 places, feet 6 mm short) the last blank was only dragged along by friction, to 40 mm behind its next place. The next pair of feet (strip needed at 680 or nearer, it stands at 710) cannot get behind it either. The last job of the row gets no plate: "no new plate arrived". No harm, but on the long track it is the rule and not the exception, and the text gives no hint: "never further in" points away from the cure.
- TEST_PLAN 3 shows it on the table, if somebody looks at the last blank after the **first** way in.
- The other marks are 52 mm wide and do not care, except at their outer ends with 5 and 6 places.
- **Smallest repair:** draw the marks from the **outer end** of the row. `params.py` already prints these numbers (6 to 11 mm for the last blank), and there walls and ladder shrink together: at 0.36 % the error is 0.04 mm instead of 7. BUILD 2.2 and TEST_PLAN 3 need the word, `params.py` should print these numbers first. Even better for the last blank, no number at all: "ladder by hand to `out`, last pair of feet hanging down: the outer face of the strip stands 7 to 11 mm nearer to the printer than the side of the feet that looks to the printer" (by the drawing that side is at 995, the mark at 983 to 988).
- For TEST_PLAN 3, add: "If the last blank stays behind: its mark is too far out, set it 3 mm nearer to the printer."

## COULD

**3. The long track needs 3.6 m of free line to be put together as BUILD says**
`docs/BUILD.md:40`, `docs/BOM.md:33-42`
- "From the outer end slide the ladder into the track": with 6 places the ladder is 1.62 m long and the track 1.94 m. With 3 places it is 0.68 + 0.99 m. Nobody is told.
- A finished track that is made longer: the text does not say in which order. It works without taking the drive off: with the ladder at `out` its end stands at 1026 mm, the walls end at 994, so the screws of the last joint are free. First the new rails on the ladder, then the new walls from both sides.
- Then the marks, the card of 0.5 mm (3.5), the "one finger" test and TEST_PLAN 1 and 3 again.
- Room on the table: 1.97 m for the ladder at `out`, 1.95 is written. With 4 places the cable of `full` is just as long as its way (0.7 + 0.3 m against 0.85 m along the wall and about 0.12 m down): the extension belongs to the row "5 jobs" too.
- Repair: three sentences in BOM, "More plates".

**4. The luggage scale shows a peak badly**
`docs/MEASURE.md:71`, `docs/BUILD.md:96`
- The plate lets go within some hundredths of a second. Most cheap digital scales hold a value only when it is steady, so "write down the highest number" may give much too little.
- Repair: "pull in steps of about 5 N, hold each for two seconds; the last step that held, plus one, is the number. Or film the display." One person can do that: one hand at the scale, the phone on a stack of books.

**5. TEST_PLAN 2c says what has to be, not what to do if it is not**
`docs/TEST_PLAN.md:13`
- Less than the printed number (3.0) means: flag, block or puller are not where they should be. Add: "less: look for a loose screw at the puller, measure the block; go on only if `BED_FRONT` plus 1 mm is still smaller than what you read". The holder of `in` is not the cure here, and somebody who comes from 2b will try it.
- The numbers were tried for lips of 9 to 13 mm. A lip of 8 gets no NO GO, although only 3 mm of silicone are left. One more line in `params.py`: outside 9 to 13 "not tried".

## The questions of the order

**Windows from the measured lip.** I moved the meshes of puller, wall and strip myself, for lips of 9, 10, 11.5 and 13:

| Lip | Back of the teeth, drawn place (gap 3.06) | Printed window | Ladder meets its stop | Teeth behind the posts then | Printed limit | Bed in front allowed |
|---|---|---|---|---|---|---|
| 9 | 5.5 | 4.3 to 5.5 | 3.06 beyond | 2.44 | 2.0 | 1.45 |
| 10 | 6.5 | 5.3 to 6.5 | 3.06 | 3.44 | 3.0 | 2.45 |
| 11.5 | 8.0 | 6.8 to 8.0 | 3.06 | 4.94 | 4.5 | 2.5 (general limit) |
| 13 | 9.5 | 8.3 to 9.5 | 3.06 | 6.44 | 6.0 | 2.5 (general limit) |

- They follow the lip one to one, agree with `TOOTH_Y`, `STOP_IN` and the stages "peel" and "stop" of `check.py`, and with BUILD 7.4, TEST_PLAN 2b, 2c, 5 and 6. The NO GO comes at 1.45 with a lip of 9 and at 2.45 with 10, as MEASURE A 11 says (1.4 and 2.4). For lips above 10.05 the general limit of 2.5 is the stricter one.
- The height 106 to 115 mm lies on the upright face (z 9 to 20). A straight edge of 280 mm lies on both posts (276 mm over all).
- **Air between teeth and strip, all errors at once.** From the outermost allowed place (gap 3.0, first plate at its stops, ladder 0.4 lower) I find 2.2 to 2.4 mm, the same for every lip:

| Error | mm |
|---|---|
| track too far out | 0.5 |
| `reach` | 1.0 |
| plate shorter than the one used for setting | 0.3 |
| reading caliper and straight edge | 0.2 |
| play of the drive | 0, taken out before measuring |
| **Sum** | **2.0** |

  So yes: a machine that passes all windows has air, but only 0.2 to 0.4 mm in the very worst case, and 1 mm or more in any ordinary one. The tape test is therefore not a formality. It can be passed by every machine inside its windows (about 1.2 mm of air there, because `reach` is not used up at that moment, against 1 mm of tape), but not by much.
- **At the stop:** the worst allowed (2c at its limit, track 0.5 too near, bed at the NO GO limit) leaves 0.05 mm. Without 2c being at its limit 0.5. That is thin, but it needs a failed switch as well, and the queue stops before the bed moves.

**The track with 6 places.** I ran whole changes with 6 places in the model (ladder 0.62 kg, longer pivot, up to 5 finished or 6 waiting plates), which nobody had done: `spread.py` only looks at overlaps.

| | 3 places | 6 places |
|---|---|---|
| Stiffness, left foot against right | 8.2 N/mm | 8.4 |
| Rail goes away from the gear at 80 N | 0.45 mm | 0.48 |
| Left side behind the right one, all feet pushing | 0.9 to 1.0 mm | 1.0 to 1.2 at every foot |
| Pull with a full row of 250 g prints | 24.5 N | **30.7** |
| the same, all prints 500 g | not run | **36.9** |
| the same, tower at the very rear | 56 (no row) | **55.6** |
| Push with a full lower level, real speed | 18 (3 blanks) | **28 (5), 38 (6)** at the first touch, then 18 |
| New plate's rear edge above the bed | 11 to 12 mm | 10 to 12.6 |

- All five changes passed. The row does not add to the peak: the magnets have let go before the plate meets the row. "About 3 N for each finished plate" in BOM is right (3.0). For the push write 38 N instead of "10 to 24" in VERIFICATION for the long track. A motor that gives only 55 N moves all of it, as long as nothing stiff or high stands at the rear.
- No long bar is pushed: the drive sits near the inner end, so the outer part of the ladder is drawn along on the hard way (in, with blanks) and pushed only by its own friction on the way out. It cannot buckle. It lies on its ledge over the whole length, so it does not sag.
- Screws: 43, 59, 75, 91 of 8 mm and 78, 112, 146, 180 of 12 mm for 3 to 6 places. Pieces per extra place agree with BOM (4 short walls, 2 ties, 4 joint plates, 4 rails, 2 rungs, 2 feet).
- The switch `full` stays under the last strip also when the walls shrink by 0.5 % (it moves 9 mm, the strip is 30 wide and the lever starts 6.5 mm inside its outer face).

**MEASURE A 11, A 12.** A 11 can be done by one person, and the "upper 60 mm" are the right ones: when the ladder runs in, the bed stands at Z175 and the teeth are 19 to 39 mm below its surface. A 12 is simple and conservative. C apart from findings 1 and 4: height of the battens, place of the cord, stick at the height of the tape and the lines before and after are right; nothing in it needs a second pair of hands.

**OPERATION, "Your own limits".** Good: every number has its place and its consequence. Missing is only the comparison of finding 1.

## What is good enough
- Path of a plate, smallest margins: teeth beside the rib 2.2, strip beside the walls 1.0 at each ear, bed beside the posts 2.0, feet behind an ordinary blank 3, landing 0.7 to 1.5 in front of the stops.
- NO GO for more than 6 places is right: at 7 the holder of `full` sits on a joint plate.
- Shrinkage elsewhere does no harm: strip, ties, front bar and ladder shrink together, and the pitch of the feet (315) against the stroke (324) keeps its 9 mm.
- I would take nothing out, and add no part.

**Not run by me:** `check.py` and `spread.py` as a whole, `cosim.py`, `jolt.py`, the tests of the queue. The long runs are single cases without random errors, with the prints at the middle of the plate and with a ladder that has no play.

## Only a measurement can tell
- How much the printed walls and rails really shrink: measure one wall after printing (248.0 by the drawing) and write it down.
- Where the real magnets stand between the rows of finding 1.
- The play of the printed drive; whether a track of 1.94 m stays straight on a real table.
- The older lists: landing, silicone, firmware, sizes of the printer.

## Verdict
- **(a) Measuring:** yes for A, B and D as written. C needs the size of the print and the two sentences of findings 1 and 4 before its number is used for a "go".
- **(b) Buying and printing after a "go":** yes. The drawings of 658abe1 are ready to print, also for the longer track. Set the marks as in finding 2.
- **(c) Supervised tests:** yes, in the order of TEST_PLAN, with the last mark from the outer end before step 3. Running without a person in the room is not claimed, and not released here.

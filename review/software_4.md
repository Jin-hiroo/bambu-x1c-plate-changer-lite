# Independent review: software and procedures, round 4

State looked at: commit 5bdb63c. First pass without `software_1.md` to `software_3.md`; then their repairs (`git diff fb62f38 5bdb63c`). Then MEASURE, BUILD, TEST_PLAN and OPERATION once from top to bottom, as an owner who has only what is there at each step.
Own work in a temporary copy (`Temp/x1clite-review-soft4`): test world, the author's beam model `sim/frame.py`, the drawn parts, the contact model. Nothing real was contacted.

**0 MUST, 4 SHOULD, 2 COULD.** Nothing serious is left in the software: the three repairs hold. All findings are text. They are in the new steps of BUILD and in one test that did not follow the new height of "show".

## SHOULD

**1. BUILD 3.4: a good ladder cannot pass this test, held as the text says**
`docs/BUILD.md:35`
- "Hold the right rail with one hand, pull at the left rail near the innermost foot with 10 N. It may move by at most 2 mm (drawn: 1.2)". The 1.2 mm come from `frame.py`, where the ladder stands between its two walls and cannot turn. On the table nothing keeps it from turning: 10 N at 263 mm from the hand are 2.6 Nm, and the thin right rail bends in the hand.
- CALCULATED with the author's own frame, 10 N at the left foot, the held piece of the right rail taken as perfectly fixed (a real hand is softer):

| Right rail held | as drawn | without braces | plastic 1200 N/mm2 |
|---|---|---|---|
| one hand (100 mm) at the puller | **17.7 mm** | 32 | 28 |
| one hand at the first rung | **25.5 mm** | 52 | 40 |
| one hand at the second rung | **16.3 mm** | 56 | 25 |
| two clamps of 40 mm, at the puller's lug and the first rung | 0.8 mm | 16 | 1.2 |
| two clamps, at the puller's lug and the second rung | 0.5 mm | 14 | 0.7 |

- What happens: the owner reads many times the limit, looks for a loose screw, prints the braces again with 100 % infill, reads the same, and stops, because "only when both are passed the rest is worth its plastic" (`BUILD.md:14`). Nothing is damaged, and a person may notice that the whole ladder turns; that is why it is not a MUST.
- Repair: "Clamp the right rail to the table edge at two places, at the puller and at the first rung (something flat under it, so that the feet hang free). Pull at the left rail with 10 N, measure against a mark on the table: at most 1.5 mm (drawn 0.8; without braces it would be more than 10)". The two clamps are already in the list of tools in BOM.

**2. BUILD 4.5: what is to be looked at cannot be seen, and the number is smaller than the play**
`docs/BUILD.md:45`, `:14`
- "Look at it from above through the ledges": at the gear the right rail lies at x 257 to 266.6. The upper ledge covers everything from x 255 outward, the lip hangs in front of it (drawing, cut at the gear). From above neither the rail nor the gap can be seen.
- "May move away by at most 0.5 mm": the drawing gives the rail 0.4 mm of air to the wall and 0.4 mm to the lip. Depending on where it stood before, a perfect part moves by up to 0.8 mm (a little less where the teeth stop it first).
- With one single wall and the left rail on loose books, the pull in the middle of the puller turns the whole ladder: the puller goes 5 to 16 mm at 25 N and 9 to 30 mm at 50 N, and in about half of the positions the lip is not loaded at all, so the test says nothing about it (CALCULATED, same frame with the left wall taken away).
- Repair: pull at the **right end** of the puller, directly beside the rail. Then the ladder does not turn, the rail lies against the lip at every position with 0.41 to 0.43 mm (CALCULATED at 25 and 50 N), and the pull is that of the finished machine. Passed when **no tooth jumps at 50 N**; drop the 0.5 mm. Say the height of the books: the underside of the rungs is 102 mm above the table by the drawing.

**3. After the two early tests the drive has to come off again, and nobody says so**
`docs/BUILD.md:14`, `:36`, `:42`
- The new paragraph lets the owner do sections 3 and 4 with one wall. Then come section 2 (the whole track) and again 3.5: "from the outer end slide the ladder into the track".
- With the gear on the wall that is impossible. Only the toothed part of the right rail (352 mm) passes the gear. The rail's plain ends are full width below z 12.8. CALCULATED in plan view over all angles of the gear, rail pressed to the lip: free from +0 to -332 mm, blocked beyond about +12 and -336 mm. The inner end (22 mm without teeth) stops at the gear on its way in. For the same reason the ladder cannot be pulled out of the test wall while the drive is on it; lip and ledges hold it to the other sides.
- The owner is then told "if it is stiff, find the joint". Somebody who pushes harder breaks gear teeth or the lip. Also the limit of 5 N in 3.5 is meant for a ladder without motor and gears.
- Repair, one sentence after the tests: "Take the four screws of the bracket out, draw the drive out sideways as one unit, then the ladder out of the wall. Do section 2, then 3.5 (without the drive), then 4.2 again." Put the same warning into 3.5: "only while the drive is off". Four screws a second time are still "a few times".

**4. BUILD 5: the warm test of the strip allows more than the print head has, and forgets the two ledges**
`docs/BUILD.md:49`, `:52`; `cad/parts.py:282`; `gcodefile.py:9`
- The strip has two low ledges on its upper side (x 122 to 173 and 193 to 246, y -11 to -7). They stand **0.8 mm above the printing side** (measured in the drawing). The head has 1.5 mm there, and MEASURE A 9 accepts a printer with 1.0. The first line of every print is drawn at Y1, X120 to 235, Z0.3: the parts 8 to 11 mm in front of the nozzle pass exactly above these ledges.
- The test allows ends 1.0 mm high. If the ends rise in a curve, the outer end of the ledge rises by 0.7 of that: 0.8 + 0.7 = 1.5 mm, all the air there is. With `HEAD_FREE` = 1.0 even the ends themselves touch.
- The test is made at 60 C, the queue lets files with a bed of 80 C pass (PETG). The strip's growth goes with the difference to the room: from 20 C to 80 it is 1.5 times that at 60. A strip that passes with 1.0 mm stands 1.5 mm high in a PETG print, its ledges 1.9 mm (CALCULATED; the size of the bow itself is ASSUMED by the author, 0.5 to 1 mm).
- MEASURE D does not show it: the strip is only taped there, and the print is PLA.
- Also: "the strip's top may stand at most 0.1 mm above the printing side. Sand it down if it does" is wrong at the ledges. Who follows it word for word sands away what holds the lip from above. And a straight edge laid over the ledges does not touch the ends.
- Repair: bed at **80 C** (or at the hottest bed that will ever be used), ten minutes. Straight edge in front of the ledges, on the smooth part of the strip, 15 to 30 mm in front of the plate: the ends at most `HEAD_FREE` minus 1.0 mm higher than the middle, so 0.5 mm with 1.5 (with a head that has only 1.0, nothing is left: then the ledges have to become lower). "Except for the two ledges, which stand 0.8 mm high" in the line about sanding. If a strip fails only at 80: the limit `bed` in `config.json` ("limits") can be set lower.
- Say **before** "For each plate" that the first plate is glued and tested alone. "Do not glue the others" stands at the end of a list that starts with gluing all of them, 24 hours too late.

## COULD

**5. TEST_PLAN 12 does not say at which height the pictures are taken**
`docs/TEST_PLAN.md:24`
- "Show" now stops at 175, so Astra judges "bare" on a bed that is 75 mm further from the camera. Step 11 was changed for that, step 12 was not. It is the gate before Astra may answer alone. Who takes all pictures at 100 has tested "bare" at a height at which it is never asked.
- Repair: "bare bed, loose part on the bed, finished plate still on the bed, lamp off: at `clear`. Clean plate, filament, crooked, two plates, lamp off: at `hold`." With a high part on the bed `bed 175` comes first anyway.

**6. Small places**
- `BUILD.md:14`: "about 400 g" are 477 g by the print list (ladder 263, wall 163, bracket 45, cap 6).
- `BUILD.md:27`: "try with a bare plate and its strip (section 5)": at that point only the plate of MEASURE with its taped strip exists. Say so.
- `BUILD.md:52`: the printer has printed parts for days and was perhaps switched off; `bed 100` then says that Z is not homed. "Home it first at its screen" belongs there and in 7.4.
- `MEASURE.md:44`: `python build.py` and `check.py` need more packages than the "Set-up" that MEASURE names (cadquery and others). They stand only in the README under "Checks". One link is enough.
- `OPERATION.md:79`: "every 100: the force of the motor as in TEST_PLAN step 2". That step uses `ladder ... --alone`, which is allowed only with the track away from the printer. Say that the track is drawn away first.

## Do the repairs of round 3 hold?
| Round 3 | Replayed or read | Result |
|---|---|---|
| 1 "show" at `clear` | `exchange` and `exchange --steps` with a 160 mm print remembered: "show" sent to 175.0 both times, and to 168.0 when `clear` is 168. Three late answers one after the other: the bed stays at 175 | holds |
| 1 `tall` cleared later | program killed at the beginning of each of the 12 steps and at the question "bare", a 150 mm print remembered: `tall` is still 150 up to and including "low", 0 from "feed" on, which is after the word of the witness. Then, with the ladder parked by hand: `bed 100` refused in 13 of 13 stopped changes, `bed 175` accepted in all | holds |
| 2 `bed Z --empty` | works in all these states, with and without a board, also as `bed 110 5 --empty`; without a number it explains itself. It does not forget the stopped change, so the next `bed 100` without the word is refused again: good. The message names the command that helps | holds |
| 3 MEASURE C 4 | 70 mm, `trial`, clips, stand beside it: all there. `bed 100` for the next round is then allowed (70 + 5) | holds |
| 4, 5, 6 numbers and TEST_PLAN 4 | read; two rounds, "take the plate off" in its place | hold |

- TEST_PLAN 4 lets the plate be peeled with the ladder parked, so nothing holds it when the magnets let go. I ran that in the contact model at real speed (bed 10 mm/s), also with strong magnets: the plate jumps about 6 mm inward against the posts, comes to rest on the pawls, and presses no switch. "And stays" is right.
- Firmware: unchanged since fb62f38. The change in the G-code is one height.

## The way through the documents, step by step
- **MEASURE:** every command exists and does what is written; the order B 1 to 3, A, B 4 to 7, C, D is possible with what is there. Battens (122 mm, or 118 without the pads; 13 to 35 mm in front, at most 55 mm inward) agree with the drawing: hook rib from 62 mm, tabs 16 mm down.
- **BUILD 1:** the small parts first, with one switch board in its holder: possible, they are bought by then. **2:** possible. **3.1 to 3.3:** possible, the direction of `brace_1` to `brace_3` is as drawn. **3.4, 4.5:** findings 1 and 2. **3.5 and 4.1 to 4.4:** possible in the normal order (ladder in, then the drive as one unit). **5:** finding 4; `bed 100` works, because `board` is not set yet. **6:** possible. **7:** possible; the look at the air between bed and posts is a good addition.
- **TEST_PLAN and OPERATION:** no other step that cannot be done where it stands. The way back works after a stop at each step.
- **Screws:** 43, 4, 78, 2, 2 of 8, 10, 12, 16, 20 mm = 129, counted from the drawing; BOM and VERIFICATION say the same. `python params.py` gives the numbers of `config_example.json`, DESIGN and end code. BOM: 94.65, 5.35 left, 98.85 without an UNO, about 16,100 yen: right.

## Only a measurement can answer
- How far the ends of a **glued** strip rise at 60 and at 80 C. This is the largest open point of my part, because the author's own estimate already uses most of the air under the head.
- Whether the camera sees the whole bed at 175 (TEST_PLAN 11).
- What force the ladder needs by hand with motor and gears on it.

## What is good enough
- **One fault, one dirty plate:** I found no single switch, message, restart or second user that starts a print on a dirty, crooked or missing plate or moves the ladder against bed or plate.
- **Heights:** wherever a high print may still stand, the bed stays low until a witness or a person has said that it is gone.
- The idea of testing 480 g of plastic before the other 1.5 kg is right. Only its wording has to be repaired.

## Simpler?
Findings 1 and 2 could become one test on the finished track ("pull 10 N at the left foot, 50 N at the puller"), but then after all the plastic. I would keep the early tests. In the software I would take nothing out. The request is met on paper.

## Verdict
- **(a) Measuring: yes, now.**
- **(b) Buying and printing after a "go": yes.** Correct the text of findings 1 to 3 before the ladder is tested, and 4 before the first strip is glued with epoxy. No part has to be changed.
- **(c) Supervised tests: yes.** Finding 5 before Astra answers alone.

Tests run in my copy: `test_cli`, `test_numbers`, `test_change`, `test_answers`, `test_queue`, `test_start`, `test_no`, `test_disk`: 361 passed, none failed. Not run: the other files (board, files, guard, lost, any moment, printer, UNO). Guard, lost and any moment do run whole changes, so they also pass through the new height of "show"; I replayed that part with my own cases instead.

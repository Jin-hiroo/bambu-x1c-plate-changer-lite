# Review 7, software and procedures (commit f701938)

**0 MUST, 3 SHOULD, 4 COULD.** Nothing serious. No single fault that I tried starts a print on a dirty, crooked or missing plate, and the seven repairs since round 6 do what they should. What I add are three things that all tests and all documents take for granted about the printer, and that MEASURE never asks. Together they cost about half an hour, before money is spent.

Own pass first (`control/x1cqueue`, `firmware`, `gcode`, all documents, `control/tests/world.py`), then the older reports. Experiments in a temporary copy (`Temp/x1clite-review-soft7/control/tests/test_soft7.py`, `test_soft7b.py`). No printer, no board, no service.

## SHOULD

### 1. The printer's own plate check is counted on everywhere, but nobody switches it on or shows that it works. MEASURE D can say "go" with the check switched off
`docs/MEASURE.md:75-85`, `docs/TEST_PLAN.md:24` (step 10), `README.md:35`, `docs/DESIGN.md:57`, `docs/VERIFICATION.md:55`

- README, DESIGN step 14 and VERIFICATION name "the printer's own marker check" as the last look. For the one accepted gap (a plate that vanishes between look and start) it is "only" what is left.
- It is a setting of the printer. `research/market.md` C, after Bambu: the X1 stops "when detection is enabled". No document says where to switch it on. The start order (`printer.py:131`) says nothing about it, and the queue cannot see whether it is on.
- MEASURE D asks "Does the marker check pass?" and step 10 "marker check never complains". Both are also true when the check is off. Then D has not answered its own question ("what does the printer accept?"). The person buys the parts, switches the check on later, or a firmware update does, and the changer's landings of 0.8 to 1.5 mm have never been tried against it.
- **Smallest repair, before D 1:** "At the printer's screen switch the detection of the build plate **on**, and leave it on. Prove it once: paper tape over the marker, `trial FILE`. The printer has to stop with a message about the plate before it draws its first line. If it prints: cancel, find the setting, again. Never try this without a plate: the nozzle touches the bed before the check." (In the stock start code `G28 Z` and the wiping come before `M972`.)
- Checked by: search for "marker", "detection" in all documents and reports; reading the start code and `Printer.start`.

### 2. What the printer does after a cancelled print is assumed, and never measured
`control/x1cqueue/printer.py:193-203`, `control/tests/world.py:47`, `docs/OPERATION.md:20, 59, 93`

- "Cancel it at the printer's screen" is the only way to stop a print that has just started, and the advice after every message about the plate. No step of MEASURE or TEST_PLAN ever cancels a print. The tests assume two things:
  - **The error number.** After a cancelled print the queue accepts two numbers (`0300400C`, `0500400E`, "reported by others"). Replayed with another one, which stays in the status:

| Number after the cancel | `bed 175` | `run --clean` |
|---|---|---|
| 0300400C, 0500400E | ok | goes on |
| any other, for example 0300400D | refused: "the printer shows error ... Clear it there first" | refused, the same |

    If the X1C keeps such a number until its next print, "The way back" ends at step 4, and the queue itself can never start that next print. After a message about the plate a number of the plate check may well be the one that stays.
  - **The height of the bed.** The made-up printer leaves the bed where it is. Whether the X1C's firmware lowers it after a cancel is written nowhere. Below Z188 the pawls take the plate off while it is hot, with the person standing right there. "The way back" copes with it (step 2: "at whatever height the bed stands"), so it is no danger to the next print, but one has to know it.
- **Smallest repair:** one more use of the trial with the taped marker of finding 1: "Cancel it at the screen. Write down where the bed goes (deeper than your `file`: then keep hands away after every cancel, the plate may hang on the pawls). Then `bed 100`. If it says that the printer shows an error, clear the message at the screen and try again. If it still refuses, write the number down: it has to go into `CANCELLED` in `control/x1cqueue/printer.py`." Once more with a print cancelled in its second layer.
- Checked by: replay through the real commands with four numbers; reading.

### 3. "The printer does not know its height" is only ever tested in one direction
`docs/MEASURE.md:17-20`, `control/x1cqueue/printer.py:204-209`

- After a power cut this one bit of `home_flag` is what keeps `bed`, `exchange` and the first job of `run` from moving a bed whose height nobody knows. (In the middle of a change marker and job name help as well; before a first move they do not, because every start begins with a new marker.)
- MEASURE B 2 homes first and then asks whether the program works. That shows that the bit can be **set**. Nothing shows that it is **clear** after the printer was switched on. All tests set it to "not homed" by hand. With the bit still set the program moves at once (replayed: `bed 100` after a power cycle, "ok").
- If the firmware kept the bit, `bed 100` would be 100 mm from a zero that is somewhere: down past the pawls or against the lower end, or up into the head. `research/market.md` C: soft end stops are said not to hold for moves from the network. I think it is likely that the bit is right (Bambu's own program uses it in the same way), but the test costs two minutes.
- TEST_PLAN 8 has "the printer switched off and on while a question is open". There the lost job name can stop the queue first, so it does not show it either.
- **Smallest repair, at the start of B 2:** "Printer switched off and on, nothing on or under the bed, bed about in the middle, one finger at the power switch. **Do not home it.** `bed 100` has to refuse: "Z is not homed". If the bed moves: switch off. **No go** until that is solved. Then home it at its screen ..."
- Checked by: replay, reading of `moves`, `still`, `resting`, `homed`, and of every place in the tests that touches `home_flag`.

## COULD

### 4. After homing, the bed stands right under the head: a plate does not go in
`docs/OPERATION.md:7`. The new sentence says: home first, "before a plate is on the bed. Then one clean plate ... straight on the bed". MEASURE B 2 itself says that homing brings the bed up. Between the two belongs `bed 100` (`bed 100 --empty`, if the queue still remembers a high print of the last row: it then refuses the plain one and says so). MEASURE B 2 and BUILD 7.4 home with a plate on the bed; both ways are all right, as long as no print stands there.

### 5. "Hands off the track from the end of a print until the next one runs", and then the window asks for hands on the track
`docs/OPERATION.md:52, 53, 55`, `control/x1cqueue/runner.py:274, 275`. When the track is full or the blanks have run out, the queue says so only **after** the end of the print: "Take finished plates off, then say how many are left". The page now forbids just that. The program is right: replayed with a full track, nothing moves until the count has come and `begin` was answered. Add to line 55: "This is the one exception: now you may take plates off and refill. Nothing moves before you have said the number and answered `begin`."

### 6. TEST_PLAN 7: "it changes no plate" is true only after an `exchange`
`docs/TEST_PLAN.md:20, 22`. Whoever makes two or three printed plates in advance (step 9 invites to it: "a printed plate can be used again") runs one job, takes the plate off by hand, and runs the next. Replayed: the second single `run` remembers the first print and asks `begin`, `bare`, `clean`, that is a whole change with the ladder. The question tells the way out ("say no, then run --clean"), so nothing breaks. Add: "If you have taken the last print off by hand: `run --clean`."

### 7. Small places left behind by the repairs
- `control/x1cqueue/eyes.py:2` ("two questions are asked in every change"), `__main__.py:4` ("Before it moves anything for the first time", this is the help text that people read) and `runner.py:5` (when a person is asked): since round 8 a person is asked `begin` before every change.
- An order of another program while the bed cools, with a person as the witness: `begin` is asked, answered, and then asked a second time ("a person has to look first"), although the person has looked after that order. Harmless. Doing the check once more directly before `_begin` would save it.
- `exchange` and the first job of a row still forget such an order (`change.py:108`), as every change did before round 8. Replayed with a bed that was moved to Z20, 210 and 245 while `begin` was open: 245 stops at `left`, the two others go through, nothing "BAD". `OPERATION.md:33` promises a little more ("it stops at once"). For commands with a person beside the machine that is good enough.

## The repairs since round 6
| Repair | Holds? | How I checked |
|---|---|---|
| `begin` before every change (`s.eyes is person`) | **yes**. Row of three: `begin`, `clean`, then `begin`, `bare`, `clean` twice, after the bed has cooled. Full track, no blanks, a count said in between: one `begin` after it | replayed, all texts read in their situation |
| Astra as witness, a person takes over one question | **yes**: the next change still begins by itself, as OPERATION says | read, `test_answers.py` |
| `foreign` looked at before a change, wiped when a print has ended | **yes**: during the print it does not count, from the end on it does | replayed, `test_queue.py` |
| Restart in the middle, second window, `run --clean`, `no` at `begin` | the sentences are true. The text about "the old plate with its print" comes only when the queue does not know the bed | replayed, read |
| `dry` text of `exchange` | **yes**, also with `--steps`; after `bare` one more question follows there, so "AT ONCE" errs on the safe side | replayed, 12 steps |
| Texts after `blanks N`, new loading marks | **yes**: 354 to 406, 669 to 721, 983 to 991 in `params.py`; a last blank at its marks pushes the others to 677 to 685 and 371 to 379, inside theirs | calculated |
| TEST_PLAN 2, 2b, 2c, 3 | every command accepted at its place: 56.5, 7.0, 318.1, 325.1, 57.1 mm; five equal `reach`; "blocked" without `in`; three blanks one after the other, `left` and `right` pressed in `switches 5` | replayed, the UNO restarted for every command |
| TEST_PLAN 4, 5, 7, 9 | as written. A 150 mm part with Bambu's end code is refused with the right advice; with ours `run`, `bed 175`, `exchange` go through | replayed |
| OPERATION, "Taking it away" | **yes** | read |

## What all tests assume about printer and board
| Assumption in `world.py` | Asked before money or movement? |
|---|---|
| marker 200 to 205 appears, and stays for minutes | yes, MEASURE B 2 and B 6 |
| moves without a new homing after a print | yes, B 6 |
| job name and FINISH stay after a print | yes, `trial` and B 6 |
| file arrives, start by the network, twice in a row, door open | yes, B 5 and B 7 |
| an order of another program shows | yes, B 6; nothing relies on it alone |
| "not homed" after switching on | **no**: 3 |
| number and place of the bed after a cancel | **no**: 2 |
| the plate check exists and is on | **no**: 1 |
| temperature of the bed is in the status | not in MEASURE, but `exchange` then only waits and stops |
| switches, motor, `reach` | TEST_PLAN 1 to 3, on the table, before the bed is near |

**Tests in my copy:** 852 passed, no failure (every file of `control/tests` but one). **Not run:** `test_uno.py` (compiled firmware; nothing in `firmware/` has changed since round 6) and the long simulations.

## Only a measurement can tell
- Whether homing and marker survive a rest of hours, not only five minutes: a person may answer `begin` the next morning. If not, the queue stops, no more.
- How many minutes the bed needs to 45 C with the door open.
- Whether homing on the bare magnet sheet leaves a mark, and by how much the height then differs (about the 0.65 mm of the plate, inside the 1.5 mm that the simulation bears).

## What is good enough
The order of the steps, the proofs, the numbers with each question, "The way back", the file check, the stop of the ladder, the texts on the screen. BOM: 95.23, 129 screws, right. `end_x1c_lite.gcode` differs from Bambu's end code only in the heights. I would add nothing to the program: the three SHOULD are sentences in MEASURE. The request is met on paper: under $100, more plates without new electronics, Astra as witness, somebody in the room.

## Verdict
- **(a) Measuring: yes.** Put findings 1 to 3 into MEASURE first, because they belong to the same evening.
- **(b) Buying and printing after a "go": yes, I consider it ready to print.** No finding changes a part. "Go" should include that the plate check is on.
- **(c) Supervised tests: yes**, in the order of TEST_PLAN. Running unattended is not released, and that is right.

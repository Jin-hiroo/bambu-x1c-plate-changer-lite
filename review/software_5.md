# Review 5, software and procedures (commit f3c1ae6)

**1 MUST, 2 SHOULD, 2 COULD.** The repairs of round 6 close what they were made for. The MUST is a fault that one of them brought: the text after the last `ok` tells the person to do something that no longer helps.

Own pass first (`control/x1cqueue`, `firmware/changer`, `gcode/change.gcode`, all documents), then `astra/review_1.md`. All probes ran in a temporary copy with `world.py` and `kit.py`. No printer, no board, no service.

## MUST

### 1. After the last "ok", "no" does not stop the print, but the question says that it does, and the program may then answer "no job is running"
`control/x1cqueue/eyes.py:19` (PERSON, "clean"), `control/x1cqueue/printer.py:181-188` (`hands`), `control/x1cqueue/runner.py:131, 282-297`, `docs/OPERATION.md:50, 58, 89`

- The question says: "with your ok the print starts AT ONCE ... Keep looking until the print has begun; **if anything changes, say no.**" Before round 6 ten seconds of warning followed the `ok`, and in them a `no` helped. Now the start order goes out within about a second. A `no` after that ends only the queue.
- Replayed: one job, person says a true `ok` to "clean", the plate slips 3 s later, the person types `no` 1 s after that, exactly as told. The print runs on the crooked plate (`x1c_p0 on crooked`), the job stays `printing`.
- What the person then reads depends on how long the printer needs from the order to `PREPARE`:

| Printer says PREPARE after | `now` and the note in `status` |
|---|---|
| 0 or 3 s | "HANDS OFF. Only the queue has stopped, the printer has not (PREPARE)" (right) |
| 10 or 30 s | **"The printer says that no job is running.** A move that it has begun may still go on: touch nothing before bed and ladder have stood still for a minute" |

  In the second case the queue has just sent a start order and knows it (job `printing`, `seen` false, written down before the order). The queue itself allows the printer 240 s to begin (`STARTS`). The note is never corrected: a minute later the printer was RUNNING and `status` still showed the old text. How long a real X1C takes is not known. A bed that only heats stands still, too, so "wait a minute" does not surely help.
- The person has just seen a crooked plate, so putting a hand in is the natural next move.
- Smallest repair, two texts:
  1. PERSON "clean", and the same sentence in OPERATION: "Before the ok: if anything is wrong, say no. **After the ok only the printer's own screen stops it: stay there and cancel at once if anything changes.**"
  2. `hands` gets to know whether a job is marked `printing`. If so, and the printer says IDLE, FINISH or FAILED: "HANDS OFF. A print has been ordered and may begin at any moment. Cancel it at the printer's screen, or wait until the screen shows that it is over." A test with a `World.start` that is 10 s late.
- The same holds for "bare" (the `low` step goes out at once), but there it does no harm: with a `no` 0 to 5 s after the `ok` the bed ended `low`, `feed` was never ordered, nothing "BAD".

## SHOULD

### 2. The calibration of `reach` accepts a switch `in` that stands 2 mm wrong, and TEST_PLAN 6 moves that switch when it can no longer be calibrated as written
`docs/TEST_PLAN.md:12, 13, 18`, `docs/OPERATION.md:115`, `control/x1cqueue/__main__.py:20, 149`, `cad/check.py:206-212`, `control/config_example.json:8`

`reach` says how far two switches are apart. It does not say where the ladder stands. `check.py`, "peel", proves that the strip passes the teeth with the ladder up to 1.2 mm off its **drawn** place. The queue allows 1.2 mm off the **measured** one.

**a. Step 2b takes 48 to 53** (drawn 50). If `in` clicks 1.5 mm too early, five equal numbers of 48.9 come out, the step is passed, and the ladder stands 1.5 mm too far out for ever (test world). The window of the queue comes on top. Overlap of the drawn teeth (2 x 10 mm wide, 0.4 mm low) with the strip that comes down, my calculation from `params.py` and `parts.py`:

| Ladder too far out by | first plate, laid by hand against the stops | plate laid as drawn (0.8 in front) |
|---|---|---|
| 1.2 | 0 | 0 |
| 1.5 | 0.8 mm3 | 0 |
| 1.9 | 5 mm3 | 0 |
| 2.4 | 15 mm3 | 2 mm3 |
| 3.1 (48 accepted, then 1.2 more) | 38 mm3 | 13 mm3 |

  The first plate of **every** run is laid against the stops. The lever's click point differs by a millimetre from make to make, so this is ordinary, not a rare fault. Too far inward does no harm up to 2.5 mm (teeth against strip only). The step also does not say what to do when the number is outside of 48 to 53.

**b. Step 6 moves the holder of `in`** by up to 1.5 mm, at the printer, together with the front bar. It does not mention 2b. With the old number in `config.json`: 0.5 and 0.8 mm went through unnoticed (that much of the 1.2 mm is then used up), 1.1 and 1.5 mm stopped at "hook" (test world). The message leads to 2b, and 2b uses `ladder ... --alone`, "only with the track on a table, away from the printer". So the track has to come out, and once it is back its place, and with it the landing that was just set, has changed: step 6 again. A careful person goes in a circle here.

- Smallest repair:
  1. 2b: after the last `ladder in`, measure the gap between the puller's flag and its block with the caliper. Drawn 3.0 mm, that is the absolute place of the ladder. Accept 2.5 to 4.0 and move the holder of `in` until it is so, then take `reach`.
  2. Step 6: "then 2b again, **here at the printer**: bed at `bed 100`, no plate on the lower level, `ladder in park in park in park --alone`". By the drawing that is harmless: at Z100 the bed is far above the ladder, higher than at the step "hook". Say so in the help text and in 2b as the one exception. Or say: take the new number from the message of the stop, once the holder has been moved on purpose.
  3. Step 6 should also say that whoever moves `in` outward gives up the same amount at the first plate of each run. Lay that one with the card of MEASURE D at the rear, as far in front as the mean of step 6, or move `in` by 0.5 mm at most.
  4. `config_example.json` holds `"reach": 50.0`, and MEASURE has it copied. The stop '"reach" is missing in config.json' can therefore never warn anybody who forgot 2b. Put `null` there (`config()` drops it already). DESIGN line 29 says 51 mm "by the drawing", code and example say 50.

### 3. "The way back" stops at step 4 after every "no" or Ctrl+C during a print
`docs/OPERATION.md:89-102`, `control/x1cqueue/__main__.py:153`

- Replayed: two jobs, `no` while the first one prints, the print ends by itself. The page then leads through steps 1 to 3 to step 4, `bed 175`. Answer: `job x1c_p0_... is still marked as printing`. Nothing says what to do. The hint (plain `run` once, then `no`) stands only at step 6 and speaks of `run --clean`. At that moment the finished plate has already been taken off by hand (step 2), so the question that comes with plain `run` ("the finished print has to lie on its plate") reads wrong as well.
- Smallest repair: move the hint up, as the last point before "The way back": "If the queue was stopped during a print: once the printer's screen says that it is over, plain `run` once, `no` to its question if one comes. Only then go on." And let the message itself say it: "... still marked as printing: plain `run` finds out what became of it, `remove N` gives it up".

## COULD

### 4. `Printer.foreign` knows six names of orders, and is not looked at while the bed moves
`control/x1cqueue/printer.py:23, 35, 53, 169-180`

- An answer to any other command counts as harmless. Fed into the real class: `back_to_center`, `xyz_ctrl` and `home` leave `foreign` empty. As far as I remember, newer versions of Bambu Studio use the first two for homing and moving on printers that offer it. I did not look it up (no outside service). If so, MEASURE B 6 shows "ok", and the owner concludes that the printer tells nothing, although it does. Safer the other way round: every answer to somebody else counts, except for a short list of harmless ones (`extrusion_cali_get`, `print_speed`, the filament settings). Or at least add the two names.
- A foreign order during `clear` or `show` overwrites our marker. The queue then waits 90 s and says "the printer did not report the end of its moves", although it has known the true reason since the first second. Ask for `foreign` in the loop of `moves` as well. Nothing worse happens: in all seven bed steps nothing was ordered afterwards, and after `up` the start is refused.
- Our numbers begin at `time % 100000`. If a foreign program uses a number that we have used in this run, its order is not seen (replayed). With numbers from 20000 on that is rare. Beginning at 1000000000 costs nothing.

### 5. The example pictures are kept without any look at them
`control/x1cqueue/__main__.py:166-173`, `docs/TEST_PLAN.md:25`

`photo keep clean` with a bare bed, or at the wrong height, is taken without a word (read in the code), and from then on the wrong picture is shown to Astra as "a person has checked this, the answer was yes". Smallest repair: the answer repeats the question of the kind (`ASK[kind]`) and "if that is not so, keep another one"; TEST_PLAN 11: open the kept file and look at it. No danger as long as a person has to pass step 12 afterwards.

## The repairs of round 6, one by one

| Astra 1 | Closed? | How I checked |
|---|---|---|
| 1. switch `in` | **yes, in the program.** 2 above is about the calibration, not the check | `in` closing for good at 45, 30, 12, 7, 4.4, 3.9, 0.8 mm and never, each at `hook` and at `feed`: 16 of 16 stop at that step, bed not moved, nothing "BAD". 3.5 mm (0.9 off) goes through, as it should. Never: the ladder stands at its stop. Parked by hand 2.4 mm to either side: no false stop |
| 2. recovery | **mostly.** Right after a stop during a print, a dead network, a failed change. Not in the seconds after a start order (1), and step 4 (3) | `no` during a print, after a print, after "bare", after "clean" |
| 3. change after the look | **yes, as far as it can be.** No wait after the look, start about a second after the `ok`; the rest is known and written down. The text did not follow (1) | plate gone, dirty, crooked 4 s after the question: the order had gone out on a clean plate |
| 4. second program | **yes for a program whose order is echoed** | orders at `hook`, `out`, `feed`, `park`, in every bed step, while each look is open: always a stop, never a start |
| 6. waiting blanks | yes | BUILD 3.5 leaves the puller out, TEST_PLAN 3 looks for drag with tape, step 8 plays one switch instead of the 5 mm card |
| 7. two places | yes | BOM says "start with 3"; marks are printed by `params.py` for every blank, counted from the end of the walls, which is y = 0 |
| 8. pictures | **yes** | replay C1 C2 B1 B2 C1 C2: refused, a person is asked. Without an example Astra is not asked at all. After a restart the list is empty, but the first picture is thrown away and a hanging camera is still caught |
| 10. door height | yes | BED_250 72, Z_LOW 240: `max_height` 145 instead of 160. Gauge for each plate and a limit for each single landing are there |
| 11. gear cap | yes | BUILD 4.6: cap, bracket, drive, ladder, and afterwards 4.2 and 4.3 again |
| 12. folder, D trials | yes | `"/"` gives the top folder; D begins with "Before each of the trials" |

There is no finding 13 in that review.

**Asked for in particular**
- *False stops by `reach` in ordinary use:* I found none, apart from 2b. The way does not depend on where the ladder was parked. "park" lets go at 21 mm/s from `park` and at 25 mm/s from `out`, which makes 0.06 mm of difference. The motor pushes in the same direction in both cases, so the play of the gears drops out.
- *Our own order taken for a foreign one:* no. The numbers are written down before they are sent and live as long as the program, also over a reconnect. Late and doubled answers stay ours (replayed). After a restart an answer to the old run could only count if it came after `forget`, and before that a person has to answer "begin".
- *A status that is asked for while the ladder moves* could block for 20 s and let the board stop the ladder after 3 s. It does not come to that: directly before each ladder order a complete status has arrived, and no way takes longer than 17 s.
- *Timer in `changer.ino`:* read line by line. A pulse that is due when the pace changes is neither lost nor doubled, the distance is never shorter than the new pace, `last` still ends everything. `ways0` and `ends_early` with the compiled firmware passed (the author's hex file; I did not compile it again).
- *Tests run here:* `test_start.py` (68), two selections of `test_change.py` (13 and 23), 10 of `test_answers.py`, the two groups of `test_uno.py`: all pass.

## Following the documents from top to bottom
MEASURE, BOM (sum 95.23 is right), BUILD and TEST_PLAN 1 to 5 can be followed; every command shown exists and does what is said. I got stuck at TEST_PLAN 6 (2b above) and at step 4 of the way back (3).

## Only a measurement can tell
- How long the X1C takes from the start order to `PREPARE` (decides how often the wrong text of 1 appears): note it at `trial`, MEASURE B 5.
- Which command names the printer echoes when Bambu Studio moves the bed: MEASURE B 6, write the name down, or that none came.
- How well `in` and `park` repeat after some hundred clicks (0.6 mm is asked for, 1.2 allowed).

## What is good enough
The order of steps, the proofs from the switches, `reach` with `in` having to let go at "grip", the stop on the wall, the stop of the ladder on a foreign order, no second try, no picture twice, one page for the way back. What could go: nothing that I would take out for safety's sake.

## Verdict
- **(a) Measuring:** nothing stands in the way.
- **(b) Buying and printing after a "go":** nothing in software or procedures stands in the way. The repairs above are texts and a few lines; no printed part changes.
- **(c) Supervised tests:** on the table (TEST_PLAN 1 to 3) yes, with the flag's gap measured at 2b. `exchange` at the printer (4 to 9) after 2 is repaired. **Printing (from step 10) only after 1 is repaired.**
- Running unattended is not claimed and not released.

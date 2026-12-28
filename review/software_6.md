# Review 6, software and procedures (commit c18321d)

**0 MUST, 5 SHOULD, 2 COULD.** I found nothing serious. No single fault that I tried starts a print on a dirty, crooked or missing plate. The repairs of rounds 6 and 7 hold. What is left are texts that do not say what the program does, and one order of a second program that is seen and then forgotten.

Own pass first (`control/x1cqueue`, `firmware`, `gcode`, MEASURE, BOM, BUILD, TEST_PLAN, OPERATION), then the older reports. Everything ran in a temporary copy (`Temp/x1clite-review-soft6`: `tests/test_walk.py`, `test_probe.py`, `test_probe2.py`, `test_probe3.py`, `sim/after.py`). No printer, no board, no service.

## SHOULD

### 1. Every change after a print begins by itself. OPERATION never says so, and the first question comes when the plate is already outside
`docs/OPERATION.md:18, 20, 24, 52, 53`, `control/x1cqueue/runner.py:253-262`

- The page says: "`run` asks before it moves anything for the first time, and later twice in every change", and `begin` comes "before the first movement, after every stop". Finished plates are taken off and blanks pushed in "while a print is going on (never during a change)". Nowhere does it say how a person at the track knows that a change is about to begin.
- Replayed, two jobs, times from the end of the first print (the test world cools from 60 to 45 C in 150 s, a real bed takes its own time):

| s after the end of the print | What happens |
|---|---|
| 0 to 153 | nothing moves, the bed cools. Looks like "the print is over, now I can refill" |
| 153 | one line in the window of `run`: "the machine moves in 10 s" |
| 163 to 221 | bed, ladder in, bed, ladder, bed to `low`, **ladder pulls the finished plate 318 mm out**, bed up |
| 221 | **first question** ("bare") |

- Refilling is done at the outer end, 1 m in front of the printer and perhaps not in front of the window. That is the end toward which the row of finished plates is pushed. A blank that is just being pushed in, and stands too far in at that moment, is the case of `mechanics_5.md`, 1: no switch feels it, and the bed goes down on it.
- When the track is full or the blanks have run out this cannot happen: then the queue waits and asks `begin` afterwards. It concerns refilling with one or two blanks left, which is what the page recommends.
- **Smallest repair, text only.** In OPERATION after "later twice in every change": "**The next change begins by itself**, without a question, as soon as the bed has cooled to 45 C after a print; ten seconds before, a line appears in the window. So take plates off and refill only while the printer is still **printing**, with at least ten minutes left on its screen. From the end of the print on, hands off until the next print runs." The same half sentence in lines 52 and 53.
- Checked by: replay `test_time_from_end_of_print_to_first_move`, and the list of questions of a row of four (`begin`, `clean`, then `bare`, `clean` three times).

### 2. After every ordinary change the waiting blanks stand 3 mm further in than their marks, and the program asks for "none further in"
`cad/params.py:84`, `docs/OPERATION.md:6, 53`, `control/x1cqueue/runner.py:210, 271`, `control/x1cqueue/__main__.py:86`

- The marks for three places: 358 to 406, 673 to 721, 983 to 991 mm. The feet put a blank exactly one step further, and that is outside of them. One change in the author's contact model with three blanks (`sim/after.py`):

| | outer face of the strip, mm from the inner end | its mark begins at |
|---|---|---|
| next blank, now at place 1 | **354.9** | 358 |
| the one behind it, place 2 | **669.9** | 673 |

- By `params.py` as well: the foot stands at 355.8 (`Y_BACK - STRIP_Y[0] + FEET`), the mark begins at that plus 2.
- These places are right: `three_changes` goes on from there without trouble. But at the next refilling the page says "look along the wall once more: every strip between its marks", in bold "**never further**", and `begin` wants "every blank between its own marks and none further in". A careful person sees that it is not so after every change. They answer `no`, or pull blanks back, or learn that this warning need not be taken literally. It is the one warning that protects against more than 1000 N.
- The harm of a blank that is really wrong begins at about 50 mm, so there is much room.
- **Smallest repair:** in `params.py` let the marks of all but the last blank begin at `a-2` instead of `a+2` (then 354 and 669). The case `blanks_near` in `sim/swap.txt` runs with blanks 1.5 mm further in than the drawn place and passes; run it once with 2. Or, without any number: "after a change they stand up to 4 mm inside the inner mark, that is right".

### 3. `exchange` says that a print starts. None does
`control/x1cqueue/eyes.py:19`, `control/x1cqueue/runner.py:233-238`, `docs/TEST_PLAN.md:17, 18, 20-22`

- `exchange` asks both questions with the words of `run`. At the end of each one: "with your ok **the print starts AT ONCE** ... AFTER THE OK ONLY THE PRINTER'S OWN SCREEN STOPS THE PRINT: **stay there until it has begun**, and cancel it there at once if anything changes."
- Replayed: `ok`, the program ends with `"ok": true`, 0 prints started. TEST_PLAN 5 to 9 asks for more than 40 such changes before the first real `run`. A new owner first waits for a print that never comes, and then learns over 40 times that this sentence, the most important one of the program, is not true. At step 10 it is.
- With `--steps` the question "bare" also promises that bed and ladder move "AT ONCE"; in truth another question ("Next step low") and ten seconds follow. Harmless.
- **Smallest repair:** a third text in PERSON for `test()`, for example: "Look at the bed: does one clean, empty plate lie straight and flat on it ...? No print starts now." `Runner._see` only has to be told which of the two it is.

### 4. TEST_PLAN 7 and 9 want plates with prints on them, and nothing says how to make these prints. The obvious way drives the bed past the pawls
`docs/TEST_PLAN.md:20, 22`, `docs/OPERATION.md:31, 99`, `control/x1cqueue/__main__.py:152`

- Needed: five times "a print of about 200 g on the plate", 20 changes "with changing prints, up to 500 g, and one tall narrow part of 150 mm". At that point the track stands in front of the printer and `board` is set. `trial` is refused ("only as long as no "board" is set"), `run` for printing comes at step 10.
- What a person does then is print from the slicer or from the printer's screen. With Bambu's own end code, followed through the queue's own file check:

| Height of the print | deepest bed, Bambu's end code | with ours |
|---|---|---|
| 70 mm | 170 | 170 |
| 80 mm | 180 (allowed 173) | 173 |
| **150 mm** | **250** | 173 |

- The pawls hold the strip from Z188.5 on. So the bed, still hot, tears the plate off under the 150 mm tower, with the ladder parked. Nothing then holds the strip in the moment for which the step "grip" was invented. OPERATION forbids orders from elsewhere only "while `run` works".
- **Smallest repair:** one line at TEST_PLAN 7: "Make these prints with `add` and `run`, **one job alone**: it changes no plate, only lays the bed at its height and asks you. Then `exchange`." Replayed with a print of 150 mm and our end code: the ladder gets no order, `bed 175` is allowed afterwards, `exchange` goes through. And in OPERATION, "Taking it away": "As long as the track stands there, print nothing that has not come through this queue: Bambu's end code lowers the bed past the pawls after every print higher than 73 mm."

### 5. An order of another program between the end of a print and the change is seen, forgotten, and the change begins without a question
`control/x1cqueue/change.py:108`, `control/x1cqueue/printer.py:126-128`, `control/x1cqueue/runner.py:253-262`, `docs/OPERATION.md:33`

- `Printer.foreign` is set by the first strange answer, at any time. But `Change` begins with `forget()`, which wipes it. OPERATION says: "it stops at once when another program has given an order".
- Replayed: another program moves the bed while the queue waits for 45 C, or in the ten seconds of warning. `foreign` was set for 160 s, or 10 s, then it was empty again:

| Bed moved to | What the queue did |
|---|---|
| 245 | the strip comes down in the made-up world and is felt by `left`: stop. On real pawls it would stay on the upper level, where no switch feels it (my reading of the drawing) |
| 210, past the pawls | no question. Bed up again, ladder in, whole change, next print |
| 20 | no question. Whole change, next print. With a tall print on the plate, the print has met the head by then |

- The end was right each time: no dirty plate, nothing "BAD", because all proofs follow. But the ladder goes in under a plate that has been off its magnets once, and nobody has been asked to look. It needs somebody who does what the page forbids, so it is not a MUST.
- **Smallest repair, two lines** (tried in my copy: `begin` was asked in all six cases, `test_queue.py` and `test_answers.py` still pass). In `_change`, after the second `_room()`: `if s.p.foreign: s.p.forget(); ended = None; continue`. In `_watch`, where the job is set to `printed`: `s.p.foreign = ''`, so that an order given during the print does not count.

## COULD

### 6. Commands that are refused when the text is followed to the letter
- **`docs/TEST_PLAN.md:12` (2b):** `ladder in --alone`, measure the gap, "Then the command above". If the gap is right the first time, the ladder stands at `in`, and the command is refused: "the board refuses to move the ladder: the ladder is not where this order begins". The words "ladder to park by hand" stand only in the branch for a wrong gap. Put them in front of "Then the command above". The same in step 6 (line 18), where the gap is measured at the printer.
- **`control/README.md:38`, `control/x1cqueue/__main__.py:20`:** the pattern `ladder in out park --alone` cannot be carried out. `park` is only allowed from `in`; the third way is refused and the ladder is left at its outer end. Write `ladder in out in park --alone`.
- **`docs/OPERATION.md:7`, a row of jobs:** nothing says that the printer has to be homed after it was switched on. `run` sends the whole file first and then stops: "Z is not homed. Home it at its screen first, never with a print on the bed". The row "Z is not homed" in the table leads out again, but by then blanks and first plate have been laid in and one plate has to come off again. One sentence at step 2: "If the printer was switched off: home it at its screen first, before a plate is on the bed."

### 7. Small places
- `docs/OPERATION.md:7`, second row of the same week: step 2 lays a clean plate on the bed, but the queue still remembers the last print of the row before. The question then tells the person to say `no` and to start `run --clean`. That works (replayed), and is only a detour. "From the second row on: `run --clean`, if you have taken the last print off" saves it.
- `docs/OPERATION.md:52, 53`: `rail N` or `blanks N` said **during a change** is answered as if it had been accepted (`{"blanks": 3, "look": ...}` in the second window), then thrown away; only the window of `run` says "Say it again". The queue then waits at the next change with "the track is full". Safe, but it costs a row in the night. Add: "say it only after the change".
- `docs/OPERATION.md:96, 99`: every 100 changes the track is drawn away. Nothing says that BUILD 7 and TEST_PLAN 6 (landing) come again when it is put back. The mark on the table is only at the outer end.

## First use from nothing, command by command
Replayed with every command as a program of its own, and the UNO restarted each time, as in reality.

| Where | Result |
|---|---|
| MEASURE B, A, C, D | each command exists and does what is said (read, and by the tests of `bed Z N` and `trial`); 70 mm of print still allow `bed 100` |
| BUILD 5, 6, 7 | as written; `ladder in` and `ladder out` one after the other work without a `reach` |
| TEST_PLAN 2 | 56.5, 7.0, 318.1, 325.1, 57.1 mm: as written |
| TEST_PLAN 2b | refused, see 6. With the ladder parked first: five equal numbers |
| TEST_PLAN 3, 4 | as written |
| TEST_PLAN 5 | 12 single steps, both looks, in the right order |
| TEST_PLAN 6, `reach` at the printer | as written, with the ladder parked |
| TEST_PLAN 7 to 9 | the changes as written, the faults of 8 by the tests; the prints for them: see 4; the last question: see 3 |
| OPERATION, first row of four | `begin`, `clean`, then `bare`, `clean` three times. Four prints, `rail 3`, `blanks 0` |
| the same, printer just switched on | stops, see 6 |
| stopped during a print, then the way back | "HANDS OFF", `bed 175` refused with the way out in the message, plain `run`, `no`, `bed 175`, `run --clean`: works as written now |

`python params.py` gives the heights, the 73 mm, 122 mm and 173/171 of the documents. BOM: the sum is 95.23, 4.77 left, 99.43 without an UNO, about 16,060 yen: right. 129 screws: right. I miss nothing in it.

## Older findings: closed in this state?
| Finding | Closed? | How I checked |
|---|---|---|
| software_5, 1: `no` after the last `ok`, "no job is running" | **yes** in `run`. The same text is now wrong in `exchange` (3 above) | replayed, `hands` with a job marked `printing` |
| software_5, 2: place of the ladder, `reach` | **yes**. Gap 2.6 agrees with 3 mm of stop and 0.4 past; `null` in the example; the way at the printer works. One word is missing (6) | replayed, read |
| software_5, 3: way back after a stop during a print | **yes** | replayed from the stop to the next row |
| software_5, 4: strange orders | **yes during a change**, also while the bed moves. Before it: 5 above | replayed, `test_printer.py` |
| software_5, 5: example pictures | **yes** | read, `test_cli.py` |
| mechanics_5, 1: "as far in as they go" | **yes**, no such sentence is left. The marks themselves are 3 mm off what the machine does (2) | searched all documents and texts |
| Astra 1, 2, 3, 4, 8, 12 | **yes**, as far as each was meant to be. 2 (hands in a running printer) also for the seconds after a start order | read and replayed |
| software_4, 1 to 6 | **yes**: clamps, right end of the puller, order of taking the drive off, 80 C, height of each picture, small places | read |
| software_1 to 3 | nothing seen that has come back | only skimmed, and the tests |

**Asked for in particular**
- `reach`: `park` that never lets go gives 0 and stops; letting go twice counts the last time; from `out` it takes the right passage. A wrong number in `config.json` can only stop, not pass. (Read in the code; the way from `out` replayed.)
- `alone()`: our own orders are written down before they are sent, so a quick answer is not taken for a strange one.
- `hands()`: true in all stops I replayed, also when the printer is silent and when no connection was ever made. In MEASURE, without a changer, it points to a page that does not fit there; harmless.
- The status that is asked for while the ladder moves cannot hold the program up: a complete one has arrived directly before, and no way takes 30 s.
- Text after `blanks N`: right, apart from the 3 mm of finding 2.

**Tests run in my copy**, no failure: cli, start, numbers, no, answers, board, printer, guard, files, disk, queue, lost, change, any_moment: 819 passed. **Not run:** `test_uno.py` (the compiled firmware) and the long sets; `logic.h` and its Python twin I only compared by reading.

## Only a measurement can tell
- How many minutes the bed needs to 45 C with the door open. That is the time in finding 1.
- Whether answers to other programs arrive at all, and under which names (MEASURE B 6). Without them finding 5 cannot be closed by any program.
- Whether marker and `home_flag` survive a print and five minutes of rest (MEASURE B 6).

## What is good enough
Order of the steps, proofs, numbers with each question, the lock between two windows, the way back, no second try, `tall`, the file check, the stop of the ladder. I would take nothing out. The program is not more complicated than the task; the calibration of `in` is laborious, but it is needed. On paper the request is met: about $95, more plates without new electronics, Astra as witness, somebody in the room.

## Verdict
- **(a) Measuring: yes.** Nothing stands in the way.
- **(b) Buying and printing after a "go": yes, ready to print.** No finding changes a part. 2 moves pencil marks only.
- **(c) Supervised tests: yes** on the table and for empty changes. Put in the text of 4 before step 7, and those of 1, 2 and 3 before the first row with refilling (steps 10 and 14). 5 is two lines and can come with them.
- Running unattended is not claimed and not released. That is right.

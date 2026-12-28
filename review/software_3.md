# Independent review: software and procedures, round 3

State looked at: commit fb62f38. Looked at: `control/x1cqueue/`, `firmware/`, `gcode/`, all documents, the test world. Not judged: the mechanics and the simulation results.
Replays: temporary copy, test world, the real command line program (`main`). Nothing real was contacted. `software_1.md` and `software_2.md` were read only after my own first pass.

**0 MUST, 3 SHOULD, 3 COULD.** I found no single fault that starts a print on a dirty, crooked or missing plate, or that moves the ladder against bed or plate. The repairs of round 2 hold. What is left are two gaps around high prints and one instruction that goes in a circle.

## SHOULD

**1. The bed is lifted to Z100 before anybody has looked whether a high part is still on it**
`control/x1cqueue/change.py`, `run()`: `gone()`, then `s._bed('show')`; `runner.py`, `exchange()`: `gone` sets `tall=0`; `gcode/change.gcode`, "show"
- `exit` proves that a **plate** has gone out. The queue takes that as proof that the **print** has gone, forgets its height, and brings the bed up to `hold` (100). Only there comes the question "bare". The question exists because a part can come loose, and OPERATION says so itself ("textured PEI lets cold parts go").
- Replay: print of 150 mm, end code ours, the part stays on the bed when its plate leaves. The bed goes from 245 to 100 with the part on it, `tall` is 0, and "bare" is asked at Z100, after the move. An upright part would then reach 50 mm above the height of the nozzle.
- Whether it hits anything depends on where the part lies. The end code parks the head at X100 Y265, so the rear is the bad place, and the plate leans to the rear while it is peeled. A part that has fallen flat, or stands in front, does no harm.
- It needs a loose part, 100 to 160 mm high, that stands or leans at the rear. That is why it is not a MUST. But it is one fault, no switch feels it, and with Astra as the witness nobody stands there.
- Smallest repair: let "show" stop at `clear` (175) instead of `hold`. No print of up to 160 mm reaches the head there, and no remembered height is needed. I tried it in a copy (one line in `run()`): the replay then asks at Z175, and 106 of 107 tests in `test_change.py` and `test_numbers.py` pass. The one that fails is `test_good_change`, which has the old height written in it. Whether the camera sees the whole bed at 175 is a question for TEST_PLAN 11. If it does not: `show` at height of the print + 5, at most `clear`.
- TEST_PLAN 9 (tall part of 150 mm, `exchange`) has the same move, and there the queue never knows the height. A repair that only uses `tall` would miss it.

**2. "Take it off, then run --clean" does not help when the queue is empty, and cannot be done before there is a board**
`runner.py`, `bed()` (text of the refusal), `run()`, `_plate()`; `__main__.py` (`run` needs `board`)
- `tall` is deleted only when a plate has gone out, or in `_plate()`, after the question "begin". `_plate()` is reached only if a job waits.
- Replay A: one job, 150 mm high, printed, queue empty, print taken off. `bed 100`: refused, "Take it off, then run --clean". `run --clean`: "queue is empty". `bed 100`: refused with the same words. Only `exchange`, or a new job, ends it.
- The same with the other refusal (`phase` left from a stopped change, "until the next run --clean"): with an empty queue `run --clean` ends without deleting it. After TEST_PLAN 8 `exchange` does it, so only the text is wrong there.
- Replay B, as in MEASURE, without `board`: `trial` with a print of 120 mm, print taken off. `bed 100` is refused, `run --clean` and `exchange` answer "missing in config.json: 'board'". No command leads out. (With the 70 mm of MEASURE B 4 it does not happen.)
- It fails to the safe side: the bed stays low. But a careful person follows the message and gets nowhere, and might edit `queue.json`.
- Repair: one way that says "the bed is empty" and works always, for example `bed Z --empty`, which sets `tall=0`; name it in the message. Or let `run --clean` ask "begin" also when no job waits. Add both replays to `test_cli.py`.

**3. MEASURE C 4: the "real print" has no greatest height, and is the first print with the strip on the plate**
`docs/MEASURE.md`, part C, step 4; part D, step 2
- "Once with a real print on the plate (about 200 g, in the rear half)". The round begins with `bed 100`. A print of 110 mm on the plate then stands 10 mm above the height of the nozzle, in the rear half, where the head is parked (CALCULATED). If it was sent from the slicer, the queue does not know it and refuses nothing. If it was sent with `trial`, `bed 100` is refused and finding 2 B follows.
- This print is made on the plate with the taped strip. The warning to stand beside it and watch whether the head passes the strip comes only in D 2, one part later.
- Repair: "at most 70 mm high, sent with `trial FILE`; stand beside it and watch the head pass the strip, as in D 2; clips on again when it is over".

## COULD

**4. Numbers that do not follow the measurement.** MEASURE A 1 may end with `Z_LOW` = 240 because the bed has no air at 245. B 6, C 2 and TEST_PLAN 4 still say `bed 245`, with the bed then going where A 1 has just forbidden it. Write "`bed 245` (your `low`)", as OPERATION does with "`bed 175` (your `clear`)".

**5. TEST_PLAN 4 contradicts itself.** "Ladder parked, bed empty. `bed 100`, `bed 245`, `bed 100` with a plate **with its strip** on it". Meant are probably two rounds: first empty, then with the plate. Say so, and put "take the plate off the pawls" before the last command, not in the column "Passed when".

**6. Small places where documents differ.** `control/README.md` sends the reader to MEASURE "A 11" for `max_height`; the row is now 13 (11 is the bed's edge). Its table of commands does not know `bed Z SECONDS`, nor that `bed` refuses heights after a high print. The landing is 0.8 to 1.7 mm in MEASURE D and 0.8 to 1.8 in VERIFICATION.

## Were the repairs of round 2 good?
| Round 2 | Replayed or calculated | Result |
|---|---|---|
| 1 clips before the print in D | text | holds; C 4 has it as well (but see 3) |
| 2 end code, third branch | written out for 14 heights from 20 to 250 mm, and through the file check | the bed never rises from 20 to 240 mm. Up to 162.9: 173, then 171. From 163: 250, then 248, and the queue refuses the file for its height, no longer with "give the slicer our end code". At 250 mm it rises by 0.5 mm, exactly as with Bambu's own code |
| 3 a, `tall` | failed print of 150 mm: `bed 100` refused, `bed 175` accepted. Stop at hook, peel, out, show, feed, up behind a print of 150 mm, ladder parked by hand: `bed 100` refused in all six | holds |
| 3 b, `phase` forgotten | `no` before "peel", `run --clean` with a wrong `ok`, "ladder not parked", ladder parked: `bed 100` still refused. Way back word for word, then `run --clean`: prints on a clean plate | holds |
| 4 `--steps` and the screen | bed moved during the pause before each of 11 steps, to 7 heights: nothing broken, no blank or plate pushed against the bed. Nine of 77 changes stopped, at "peel" or "up", with a reason | holds |
| `--steps`, long pauses | one hour before every step and question, UNO clock wrong by 0.5 %: a good change after 14.1 hours | holds |
| `bed Z SECONDS` | read, and its test: waits, asks anew, tells a marker that is gone. MEASURE B 6 uses it rightly | holds |
| full disk | every single write of a run with two jobs (not only each third, as in `test_disk.py`), once and for good: nothing starts or moves unwritten; the next run prints both jobs once each, on clean plates | holds |
| 5, 6, 7, 8, 9 texts | read again: 36 to 41 cm and 1 to 8 mm agree with `params.py` (355.8; 985.8 against 989.8), four ties, `photo ask`, track tied down | hold |

## Numbers compared
- **Steps:** 200 x 8 x 48 / 12 / (12 x pi x 1.5) = 113.18, the same in `logic.h`, `changer.py`, `board.py`, `world.py`, `uno.py`, `cosim.py`. At 25 mm/s that is 2829 steps a second; no number overflows in the UNO's types.
- **Heights and ways:** `python params.py` gives exactly `config_example.json`, DESIGN and the end code (173 three times, 171 once), 122 mm for the battens, 73 mm for Bambu's end code. 56, 7, 318, 324, 56 mm in TEST_PLAN 2 are what the code gives.
- **Screws:** 43, 4, 66, 2, 2 of 8, 10, 12, 16, 20 mm = 117, counted from `parts.py`; the lengths in BUILD, place by place, are the same.
- **Motor:** 85 N (80 to 90) in BUILD, DESIGN, MEASURE and TEST_PLAN; 1.0 to 1.3 A follows from the table in VERIFICATION; the simulation's 80 and 55 N are named as such. OPERATION, "Limits", agrees with VERIFICATION.
- **Switch `in` upside down:** the same in DESIGN, BUILD and DECISIONS and in the drawing. Adjustment 2.5 mm (front bar) and 1.5 mm (switches): the same in MEASURE and `parts.py`.
- **Costs:** 94.65, 5.35 left, 98.85 without an UNO, about 16,100 yen: right.

## Only a measurement can answer
- How long the marker stays, what it does when the screen is used, whether Z stays known after a print. MEASURE B 6 now asks all three before money is spent.
- Whether the camera sees the whole bed at 175 (finding 1).
- Where a loose part really ends up. TEST_PLAN 9 is the place to look.

## What is good enough
- **Start of a print**, lost and doubled messages, restarts, `no`: I found nothing new, and the tests pass.
- **`tall`** is set before the order goes out and survives a failed print, a `no` and a restart of the program. Where it errs, it errs to the low side, with the one exception of finding 1.
- **Procedures.** From MEASURE to OPERATION I found no other place where a careful person would be stuck. The way back works from each stop that I tried.

## Simpler?
"Show" at `clear` would make one more use of the remembered height unnecessary. Otherwise I would take nothing out. The request is met on paper.

## Verdict
- **(a) Measuring: yes, now.** Put the one line about the height into C 4 first (3).
- **(b) Buying and printing after a "go": yes.** Nothing in software or procedures stands in the way.
- **(c) Supervised tests: yes.** Repair finding 1 before the tall part of TEST_PLAN 9, and in any case before Astra answers alone. Finding 2 costs time, not safety.

Tests run in my copy, one file after another: 799 passed, none failed. Only `test_uno.py` was not run (no compiled firmware here); I read `logic.h` beside `changer.py` instead: same.

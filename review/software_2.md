# Independent review: software and procedures, round 2

State looked at: commit 5e39a40. Looked at: `control/x1cqueue/`, `firmware/`, `gcode/`, all documents, the test world. Not judged: `sim/swap.txt`, `sim/jolt.txt`, `sim/cosim.txt` (being rewritten).
Replays: temporary copy, test world, the real command line program (`main`). **Every command was a program of its own and restarted the made-up board.** Nothing real was contacted. `software_1.md` was read only after my own first pass.

**2 MUST, 6 SHOULD, 4 COULD.** I found no single fault that starts a print on a dirty, crooked or missing plate. Both MUST are about the time around the queue: one in a measuring step, one in the end code.

## MUST

**1. MEASURE D prints with two binder clips on the front lip**
`docs/MEASURE.md:53, 69-70`
- Part C holds the strip with two binder clips (19 mm) at the lip. Part D begins with "Strip still on the plate" and then orders `trial FILE`. No line says that the clips have to come off.
- The start code drives the nozzle along the whole front at Y 1.0 (`x1c_2025-10-31.start.gcode:282, 471, 473`: X 18 to 240, up to 300 mm/s, Z 0.3 to 0.8). MEASURE A9 itself says that the head has about 1.5 mm of free height up to 40 mm in front of the nozzle. The lip is 0 to 10 mm in front of the plate's body. A clip stands several millimetres above it (my estimate, 5 or more), so the head runs into it.
- A clip in X 72 to 118 also covers the marker, and part D would then say "no go" for the wrong reason.
- Repair: first sentence of D: "Take both clips off. The strip must hold by its tape alone, and nothing may stand above the printing side." The same words in C4 before the "real print", if it is printed on this plate.
- Checked: by reading and by the project's own numbers (CALCULATED).

**2. Our end code pushes the bed UP into the head after a print higher than 173 mm**
`gcode/end_x1c_lite.gcode`, the `{else}` branch (`G1 Z173`, `G1 Z171`); `docs/OPERATION.md:8`, `control/README.md:40`
- The documents tell the owner to put this text into the slicer as "Machine end G-code". It then stays in the printer profile, also for ordinary prints that never pass the queue. `else` means "everything from 73 mm up", without an upper end.
- Written out for a print of 200 mm: Z 200.5, then 173, then 171. The bed rises by 29.5 mm with the head parked at X100 Y265. 240 mm: it rises by 69.5 mm. Bambu's own code goes down to 250 and 248 in both cases.
- A tall part is pushed into the head or its beam (CALCULATED; Bambu's line `M17 Z0.4` before it makes the push weaker, not harmless). The queue refuses such files, but nothing protects the owner's other prints, and no document warns.
- Second trap: for a print of 180 mm that already has our end code, the queue says "Give the slicer our end code".
- Repair: a third branch: above about 170 mm use Bambu's own two lines (Z 250, 248). The queue refuses those files anyway (test it). Until then a warning in the head of the file and in OPERATION: only in a copy of the printer profile, only for the changer.
- Checked: wrote out both end codes for 150, 172, 180, 200, 240 mm and followed Z (`rev4.py` in my copy).

## SHOULD

**3. "The program refuses anything higher" is not true in two ordinary cases: `bed 100` with a tall print under the head**
`docs/OPERATION.md:57`, `control/x1cqueue/runner.py:353` (looks only at `phase`), `runner.py:205` (`phase=''`)
- (a) Replay: a print of 150 mm ends, `run` asks "begin", answer `no`. OPERATION, "When it stops", applies. `phase` is empty, because no change had begun. `bed 100` answers `"ok": true` and the bed goes to Z100, 50 mm too high. The queue knew better: `bed` named the job, its record said height 150, rest 171. A failed or cancelled print is the same (there `bed` is empty, but the job is in the list).
- (b) Replay: `exchange --steps`, `no` before "peel" (bed at 200, plate in the ladder's teeth). `bed 100` is refused, good. Then `run --clean`, `ok`: it stops with "the ladder is not parked", but `_begin` has already deleted `phase`. Ladder pushed to park, `bed 100`: accepted.
- (c) Replay: stop before "grip" (plate still on the pawls, bed at 200), ladder pushed to park, `run --clean`, one wrong `ok` to "begin": the bed goes to Z100 with the old print on it, and only there comes the question "clean". No dirty start, but a tall print meets the head after one wrong word. VERIFICATION, "Known and accepted", does not name this.
- Each case needs one wrong command or word. In (a) and (b) the document says that it is caught. That is why it is a SHOULD and not a MUST.
- Repair: (a) `bed` refuses every Z less than height + 5 of the job that is named in `bed`, or of the last job if it failed, until "begin" has been answered. (b) `_plate()` looks at `rest()` before it asks, or puts `phase` back when `first()` stops at `rest()`. (c) After a stop, ask in so many words: "Is the old print off the bed?" Add the replays to `test_cli.py`.

**4. The reason for not repairing "somebody moves the bed at the screen" does not hold for `exchange --steps`**
`review/HISTORY.md`, table "Known"; `runner.py:338-340`
- HISTORY says: a window of seconds. With `--steps` the pause before each step has no end, and it is made for standing there and looking closely.
- Replay, 10 minutes of pause, bed jogged, marker unchanged: before "feed" to Z185 gives `BAD: blank against the bed`, before "out" to Z200 gives `BAD: a plate is pulled while the bed still holds it`. Both changes end with `"ok": true`.
- Repair, only for `--steps`: after the person's `ok` and before a step of the ladder, send the height of the last bed step once more. Or say in the text of each step: "do not touch the printer's screen". Correct the reason in HISTORY.

**5. Fewer than three blanks: the text puts them where no foot fetches them**
`docs/OPERATION.md:6, 46`, `docs/TEST_PLAN.md:19`
- The feet stand at 412 and 727 mm in front of the plate when the ladder is parked (`parts.py:172`). The next blank to come has to lie behind the pair at 412, so it has to pass the pair at 727 **and** the pair at 412. OPERATION says only "until the falling feet have dropped behind the strip", and then describes the outermost place, which has no foot.
- One blank alone at the outermost place needs three changes to arrive (986, 671, 356, then the bed). The first change therefore stops with "no new plate arrived", after the finished plate is out. The same happens with a gap in the row after refilling. The count `blanks` cannot see it. Only a full set of three, pushed in as a train, comes to lie right by itself.
- Repair: "The first blank goes in until **two** pairs of feet have clicked behind it (outer face of its strip 356 to 412 mm in front of the plate), the next until one pair has, the third to the end of the ledge. Never leave an empty place toward the printer." For more places: one more pair each. A mark on the wall would do.
- Checked: CALCULATED from `params.py` and `parts.py`.

**6. BUILD asks for a tie that is not on the print list**
`docs/BUILD.md:21`, `cad/parts.py:305`, `cad/check.py:25`, `cad/out/print_list.md`
"A `tie` between them at each joint and at the outer end": three joints (250, 497 and 744 mm) and the outer end at 991 are four. Three are printed and drawn, all at joints. The builder is stuck, or leaves out a joint. Eight more 12 mm screws would be missing as well (BOM: 62). Repair: delete "and at the outer end", or add the fourth tie if the outer end needs it, which is a question for the mechanics.

**7. TEST_PLAN 12 cannot be done with the settings that OPERATION allows at that point**
`docs/TEST_PLAN.md:24`, `docs/OPERATION.md:29`, `control/x1cqueue/__main__.py:146`
`photo ask` with `"eyes": "person"` answers "there is nobody else to ask" (replayed). OPERATION says to set `"astra"` only after steps 11 to 13. A circle. Repair: let `photo ask` always ask Astra (it moves nothing), or write "set `eyes` to `astra` for this step, and back to `person` afterwards".

**8. BUILD 6.9: nobody holds the track**
`docs/BUILD.md:74`, `docs/TEST_PLAN.md:11`
The motor has to slip at 80 N while the scale holds the ladder. The track weighs about 2 kg with motor and lies loose on the table: it slides at roughly 5 to 10 N (CALCULATED, friction 0.25 to 0.5). One person holds the scale, starts the command and reads the number. Repair: tie the outer or inner end of the track to the table with a cord or clamp first, scale fixed to something as well, hands away from rack and gear.

## COULD

**9.** Two opposite instructions for homing: the program says "with a plate on the bed" (`printer.py:189`), OPERATION line 75 "take **every plate off** the bed". After a stop OPERATION is the safe one, because a print could stand there. Say in the message: "never with a print on the bed". TEST_PLAN 8 has the printer homed on the bare magnet sheet: decide whether that is wanted.

**10.** The queue never deletes its files on the printer (`printer.py`, `_send`). "The number of jobs has no limit" ends when the printer's storage is full, with "upload failed" for an hour. One sentence under Care is enough.

**11.** Finding 11 of round 1 is still open and HISTORY does not say so: tape, clips, battens, cord, card, clamps and the two jumpers for `M0` and `M1` stand on no list.

**12.** `run` asks "begin", waits 10 s and only then sees that the ladder is not parked. A look before the question saves a round and repairs 3 (b) as well.

## Were the repairs of round 1 good?
| Round 1 | Replayed with a board that restarts at every command | Result |
|---|---|---|
| 1 old note about the height | The note is gone, `bed` wants the ladder parked. Refused with the ladder at 0, 7, 120, 324 mm | holds |
| 2 "grip" forgotten | `ladder in grip out in park --alone`: 56.6, 7.0, 317.5, 325.1, 56.6 mm. `exchange --steps` to the end | holds |
| 3 way back | `no` before each of the 12 steps and at both questions, then the recipe word for word, then `exchange`: 14 of 14 end well, `bed 175` accepted, `bed 100` refused | holds as written; the promise around it does not always (3 above) |
| 4 bed moved at the screen | text corrected, not repaired on purpose | reason does not hold for `--steps` (4 above) |
| 5, 6, 8, 9, 10 texts | read again | hold |
| 7 cables | box place, crossing under the track, $2 for wire | holds |
| 11 small things | nothing found | open |
| clock of the UNO | test for 0.5 % passes, 2 % is refused | holds |

Round 1 wondered whether `codex` reads `-` as a second picture. It should not: `--cd` stands directly behind the picture's name. TEST_PLAN 12 shows it.

## Only a measurement can answer
- **How long the marker stays in `stg_cur`.** Every step needs the one before still to be there, up to a minute and more later, or as long as a person takes. If the firmware clears it after some seconds at rest, no change ever gets past the first question, and MEASURE B would not notice: `bed` waits for the marker once and ends. It would be found at TEST_PLAN 5, after the money is spent. Cheap answer: let `bed Z` look again after two minutes when asked to, and add that to MEASURE B 6.
- The same for `home_flag`: does Z stay homed while the printer rests for an hour? (`research/market.md` quotes a program that says Z is usually not referenced after a print. MEASURE B 6 asks this directly after a print, good.)
- What `stg_cur` does when somebody jogs or homes at the screen.

## What is good enough
- **Start of a print.** Two switches, witness, `unchanged`, `_still`, then the order. 60 stepwise changes with one accident each at a random moment (restart, cable, network, screen, homing, one switch bouncing): every one stopped or ended with a clean plate, nothing broken.
- **After a stop, with everything forgotten.** For 11 stops I left the plates where they were, had the ladder pushed to park, and let a person say `ok` without looking. A blank in front is felt by `left`. The other cases need the same person to be wrong twice ("begin" and "clean") before a print starts on nothing.
- **Firmware.** Read line by line beside its Python twin: same. Pulses end in the interrupt, the watchdog is on, a restart is seen by `boot`. `test_uno.py` was not run (no compiler here).
- **Tests.** In my copy: see the last line of this report.
- **Costs.** Sum 94.65, 98.85 without an UNO, about 16,100 yen: right. 44 screws of 8 mm, 6 of 16, 2 of 20: right for the print list.
- **Numbers.** Heights, 122 mm, 118 without pads, 73 mm, 140 mm (A 11), pins, jumpers: agree with `params.py` and the code.

## Simpler?
`exchange --steps` was the right cut: it uses the proven code and removed the memory of heights. I would take out nothing else. The queue's code is written very densely (lines of 200 to 400 characters); it works, but its owner will hardly be able to change it alone.
The request is met on paper: independent, just below $100, more plates by more track, Astra as an optional witness.

## Verdict
- **(a) Measuring: yes, after one sentence in part D (finding 1).** Parts A to C can begin now. The question about the marker should be added before money is spent.
- **(b) Buying and printing after a "go": yes.** Settle the fourth tie (6) before printing. Repair the end code (2) before anybody puts it into a slicer.
- **(c) Supervised tests: yes on the table, steps 1 to 3.** In front of the printer after findings 2, 3 and 5 are repaired. All are small.

Tests run in my copy: 785 passed, none failed. Only `test_uno.py` was not run.

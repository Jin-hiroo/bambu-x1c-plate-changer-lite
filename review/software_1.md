# Independent review: software and procedures, round 1

Looked at: `control/x1cqueue/`, `firmware/`, `gcode/`, all documents, the test world. Not judged: `sim/swap.txt`, `sim/cosim.txt`, `cad/out/spread.md` (being rewritten).
Replays ran in a temporary copy with the test world and the real command line program (`main`), nothing real was contacted. Where it matters, every command was a program of its own, which restarts the UNO, as `board.py:4` says it does. The existing CLI tests do not do that; this is why they miss finding 2.

**3 MUST, 5 SHOULD, 3 COULD.** All three MUST are in the single commands (`bed`, `ladder`) and the text around them. I found no single fault that starts a print on a dirty, crooked or missing plate.

## MUST

**1. After `exchange`, an old note about the bed's height lets the bed drive up into the ladder**
`control/x1cqueue/runner.py:335, 345-356`, `printer.py:158`
- `bed Z` stores its height with the marker number (`at`), and `known()` believes it as long as this number stands in the printer's status. Neither `exchange` nor `run` deletes the note, and the markers only alternate between 200 and 201. A single `bed` ends with 201 as a rule (with 200 only if 200 stood there before), and so do the steps clear, peel, low and up of a change.
- Replay A (TEST_PLAN 5 ends with `bed 100`, TEST_PLAN 8 has the crooked blank): `bed 100`, `exchange` with a crooked blank. It stops at "feed": bed at Z245, ladder inside. Then `bed 100`. The program believes that the bed stands at 100 already, the guard `now > z` is false, and it answers `"ok": true`. World: **`BAD: bed up against the ladder`**. Without the old note the same command is refused, as it should be.
- Replay B: `bed 245`, `exchange` (good, bed really at 100), `ladder in`, `ladder out`, `ladder in`: all accepted. World: **`BAD: blank against the bed (Z100)`**.
- Smallest repair: `at=None` in the `q.set(phase='begin', ...)` of `exchange()`, and the same in `_plate()` before `first()`. I tried the first one in the copy: both replays are then refused. Better in addition: let the markers go round through all six numbers. Add both replays to the tests.

**2. TEST_PLAN steps 2 and 6 cannot be done: the board forgets "grip" between two commands**
`firmware/changer.py:71-72`, `firmware/changer/logic.h:67-68`, `runner.py:354-355`, `docs/TEST_PLAN.md:11, 16`
- Each command opens the USB port, and that restarts the UNO. The board knows only from `end == 6`, in its memory, that the ladder stands at "grip". No switch is pressed there.
- Replay of step 2: `ladder in`, `ladder grip` pass; `ladder out`, `in`, `park` (`--alone`): "the ladder is not where this order begins".
- Replay of step 6: `bed 100`, `ladder in`, `bed 200`, `ladder grip` pass; `bed 245`: "nobody knows where the ladder is: push it by hand until park is pressed"; `ladder out`: "the bed is in the way (Z200). First bed 245". A circle, and the advice "push it by hand" comes while the ladder has hold of a plate that is still on its magnets.
- So the newest and riskiest step can never be tried slowly, and the test plan ends at its second line. `exchange` and `run` are not affected, they keep the port open.
- Smallest repair: one command that does the steps of a change in one process and waits for Enter before each, for TEST_PLAN 2 and 6. Or: let the board take `O` from any place where neither `park` nor `out`, `left`, `right` is pressed (the direction "out" is harmless, 340 mm is the limit anyway; `end == 6` can then go), and let `bed` go **down** from a known height of at least `hang` when no ladder switch is pressed. Make the made-up board restart at every command in `test_cli.py`.

**3. The way back after a stop leads in a circle, or moves the bed under a plate that is out of its place**
`docs/OPERATION.md:49-66`, `runner.py:355-356, 368`
- (a) *Pawls did not hold.* The table says "lift the plate out by hand after `bed 100`". Replay: `bed 100` and `bed 245` say "push it by hand until park"; `ladder park`, `in`, `out` say "First bed 245". No order works, and the table does not say that the ladder has to go to `park` by hand first.
- (b) If the ladder is then at `park`, `bed 100` with the finished plate on the bed is dangerous. At Z100 the nozzle is 100 mm above the plate; prints may be 160 mm high, so the top would be 60 mm **above** the nozzle. Bambu's end code leaves the head at X100 Y265, prints may reach Y250: a tall part at the rear is pushed into the head or its beam (CALCULATED). Nothing in `bed` warns.
- (c) *Stop at "hang"* (bed 200, ladder inside, finished plate on it). `bed 100` says "First ladder park"; `ladder park` says "First bed 245". Doing exactly that is accepted at each step: `bed 245` peels the plate without "grip", `ladder park` drags it 56 mm out by its hook, `bed 100` then comes up under it. End of the replay: every answer `"ok"`, the plate on the ladder's teeth, 56 mm out of its place, bed at Z100.
- (d) "After any stop: clean plate on the bed by hand, ladder to park, `run --clean`" does not say at which height. At Z200 to 245 the strip does not pass the pawls from above.
- Smallest repair: one recipe for all stops, in this order: 12 V plug out; take the finished plate out by hand; take any blank out of the front; ladder to `park` by hand; `bed 175` (your `clear`: 160 mm fit under the head, and the strip is above the pawls); clean plate; 12 V in; `run --clean`. Replace `bed 100` and `bed 245` in the table by it. After a stopped change (`phase` is set) `ladder` should refuse and name this recipe instead of "First bed 245".

## SHOULD

**4. "If somebody uses the screen, the queue notices" is not true for a simple move of the bed**
`docs/OPERATION.md:47`, `printer.py:115-119`
The only sign is the marker in `stg_cur`. The project's own research says that other programs jog with `G91 / G1 Z / G90` (`research/market.md:137`): nothing in that sets a marker. Replay with the bed moved and the marker unchanged: 60 mm up just before "feed" gives `BAD: blank against the bed (Z185)`, 45 mm up before "out" gives `BAD: a plate is pulled while the bed still holds it`; both changes then pass to the end. All tests of "screen" set `stg_cur = 0`, so they assume the answer. The window is short (a few seconds before each step of the ladder; steps of the bed are absolute and repair it). For the single commands it is as long as one waits.
Repair: before each order to the ladder send the same absolute height once more, with a new marker. It costs a second and changes nothing if all is well. Add to MEASURE B: `bed 100`, jog 10 mm at the screen, see whether `stg_cur` changes. Correct the sentence and say in TEST_PLAN 8 what "used" means.

**5. MEASURE B step 7 has the second print start on top of the first**
`docs/MEASURE.md:50`
"Again `trial FILE` with the same plate, without touching the screen in between." It does not say that the first print has to come off, and `trial` asks nothing. Followed to the letter, the head homes and levels into a part of up to 80 mm. Repair: "take the print off, put the same plate back, then ...". One question in `trial` ("is the plate empty?") would be better still.

**6. BUILD puts the track at the printer before the tests that need it on a table**
`docs/BUILD.md:74-83`, `docs/TEST_PLAN.md:9-12`
BUILD 7 sets the track up under the printer's feet, then says "Then TEST_PLAN, from step 1", whose steps 1 to 3 are "Track on a table, no printer". The reader takes it all apart again, or runs `--alone` (which looks at no bed) in front of the printer. Repair: end BUILD 6 with "now TEST_PLAN 1 to 3", BUILD 7 with "now TEST_PLAN 4".

**7. The 70 cm switch cables are as good as too short**
`docs/BOM.md:12`, `docs/BUILD.md:70`, `cad/parts.py:35`
The box is one place that both `in` (left wall, y -115) and `full` (right wall, y -964) must reach. Along the walls: 849 mm in length, 286 mm across, about 115 mm down to the table at each end = 1365 mm. Two cables have 1400 mm together, without ties, bends or the way inside the box. And "all cables along the outside of the walls" leaves no way for the five on the left to come to a box on the right. Repair: say where the box stands (y about -400) and that the left cables cross below the track, and put one set of extension wires (about $2) on the list, or take the switches with 1 m cable that the list names already. This uses up part of the $7.35 that are left.

**8. TEST_PLAN leaves out steps that one cannot guess**
`docs/TEST_PLAN.md:16, 20`
- Step 6 "ten times": the way back is missing. From `out` at Z245, without blanks: take the plate away, `ladder in`, `ladder park`, `bed 100`. (Replayed with a board that does not restart: works.)
- Step 9, part of 150 mm: after a change the bed stands at Z100, 215 mm above the table. With the part that is 365 mm, and the door opening ends at about 300. Say "`bed 175` first" (290 mm). `exchange` begins from there without trouble (replayed).
- BUILD 6.9: after the motor has slipped, the ladder stands somewhere in between, and the next `ladder out` is refused. Say "push it back to `in` by hand".

## COULD

**9.** `docs/MEASURE.md:45` allows a test part of up to 80 mm, but the check refuses everything above 73 mm with Bambu's end code (tried: 75 and 80 refused, 73 passes). Write "at most 70 mm".

**10.** `docs/OPERATION.md:49-64`: no word on what becomes of a job that failed. It is marked `failed` and never comes again by itself (right so); say "add it again". Rows are also missing for "something moved at the switches during the step ..." and "the printer did not report the end of its moves".

**11.** Things for MEASURE (tape, two binder clips, battens, card), clamps for the glue and the two jumpers of BUILD 6.2 stand on no list. "Buy nothing else before part D" and "you need: ..." should name them.

## Only a measurement can answer
- FTPS upload, `project_file`, `gcode_line` after a print, markers 200 to 205 in `stg_cur`, `home_flag` after a print (MEASURE B asks all of these).
- What `stg_cur` does when somebody jogs or homes at the screen (finding 4; not asked so far).
- Which contact of the bought switches is on `S` and `G` (BUILD 6.7 handles both).
- `codex exec`: `--image` takes several files, and `eyes.py` puts `-` directly behind it (`eyes.py`, `_call(...)`). It may be read as a second picture. I did not run it. Moving `--image` in front of `--cd` removes the doubt; TEST_PLAN 12 would show it.

## What is good enough
- **Start of a print.** Proof by switches, witness, `unchanged`, `_still` and `_order` directly behind it. I went through one lost, late or doubled message, a restart of board or program, one false or loose switch, and one wrong "yes". Each stops, or needs a second independent fault, as VERIFICATION says. `test_change`, `test_guard`, `test_lost`, `test_numbers` pass in my copy (263 tests).
- **"grip" and `H` inside `exchange` and `run`.** A lost order, a lost answer and a doubled one are harmless; `H` only starts from `in`; the pulses end by themselves in the interrupt; the motor is proven to be off before "peel"; missed teeth are found at "out" by `exit`. Nothing proves that the teeth hold, but the result is a stop, not a bad print. Python and C logic agree line by line.
- **Hanging, losing, repeating a job.** Not found. A start order is never sent twice, a job is written down before it.
- **File check**, and the agreement of the numbers between `params.py`, `config_example.json`, `change.py`, board, end code and documents: heights, ways, 122 mm, 287 mm, pin table, microstep jumpers, number of screws of 16 and 20 mm: right (8 and 12 mm not counted).
- **Costs.** Sum $92.65, $96.85 without an UNO, 16,061 yen: right. Tight, and said so.

## Simpler?
- The single commands need a memory of the bed (`at`), a memory of the board (`end == 6`), and rules for each pair of heights. That is where all three MUST come from. **One command that walks through the real change, one Enter per step**, would use the proven code of `change.py`, replace the sequences of TEST_PLAN 2, 5 and 6, and leave `bed` (ladder at `park` only) and `ladder --alone` as the only single moves. Less code and safer.
- The rest of the queue is dense, but each check has a reason that I could follow. I would take nothing else out.
- The request is met: independent, below $100 (just), more plates by more track, Astra as an optional witness. "Ease of assembly" is the weakest point: 57 printed pieces and about 114 screws.

## Verdict
- **(a) Measuring: yes, after a change of text** (finding 5, better also 4 and 9). There is no board and no ladder yet, so findings 1 to 3 cannot happen there.
- **(b) Buying and printing after a "go": nothing in the software stands in the way.** Settle the cables (7) before ordering. The repair of finding 2 may touch the firmware, not the parts.
- **(c) Supervised tests: no, not before findings 1, 2 and 3 are repaired** and replayed with a board that restarts at every command.

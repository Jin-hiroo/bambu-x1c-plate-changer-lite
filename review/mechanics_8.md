# Independent review 8: mechanics first, then software and procedures

Reviewed: commit e2c02d5. Own pass first (drawings, simulation, board, queue, all documents, the difference to f701938), then the older reports. Experiments in a temporary copy (`Temp/x1clite-review-8`: `feet.py`, `g.py`, `fr.py`, `off.sh`, `cadfoot/`, `x1c-lite/sim/r8.py`, `x1c-lite/control/r8.py`). No printer, no board, no outside service. Everything is CALCULATED or SIMULATED, nothing is measured.

**0 MUST, 3 SHOULD, 3 COULD.** The repairs of round 9 hold: the higher posts, the motor that holds, the 248 mm walls, the shorter cap and the new checks do what they should. What I found is mostly older: one measured number that no drawing uses, one size for which no limit is checked, one look at the wrong height. None of them changes the design.

## SHOULD

**1. The place of the right front foot is measured, written down, and used by nothing. The printer's right foot may not fit into its ring**
`cad/params.py:11` (`FOOT_X`), `cad/parts.py:175` (`anchor`), `:401` (`anchor_right` is the mirror picture), `docs/MEASURE.md` A 6, `docs/BUILD.md` 7.1, 7.2, 7.4
- `anchor()` reads only `FOOT_X[0]`. The right anchor is its mirror picture about the middle of the drawn plate, so its ring always stands at 258 minus the left number. A search through `cad/`, `sim/` and the tests finds no use of `FOOT_X[1]`.

| `FOOT_X` in `params.py` | Middle of the ring in `anchor_right.stl` | `params.py`, `check.py static screws` |
|---|---|---|
| -24, 282 | 282.0 | go |
| -24, 276 | 282.0, so 6 mm beside the foot | (ring only calculated) |
| -24, 288 | 282.0, so 6 mm beside the foot | no "NO GO", `unexpected clashes: 0` |

- The ring has 0.5 mm of play around the foot, and the ear of the anchor 0.3 mm to the wall. So the two numbers may differ from "sum = 258" by about 1.5 mm. More, and the right foot stands on the ring's rim or beside it. The owner did everything right, got a "go", and has printed 2 kg.
- The published P1P frame lets me expect symmetry: the plate, placed by the expected door gaps, sits in the middle of the frame. But a bed that is 1 mm off the middle already moves the sum by 2 mm.
- The same numbers decide where the track stands sideways. BUILD 7.4 says "shift the track, then tighten the anchors", but the slots of the anchors run only toward the printer. Sideways there are 0.8 mm (ring and ear), while the strip has 1.0 mm of air at each ear. A foot measured 2 mm wrong, under a printer, with a ruler, cannot be set right, and no document says what to do then.
- A small trap in the same row: the distances are taken from the plate's **left edge**. A plate of 257 mm (BUILD 5.3 knows them) begins 0.5 mm further in than the drawn one of 258. From the **middle** of the plate this error is gone.
- **Smallest repair:** `anchor()` gets the foot's own distance from the plate's middle, once for each side, and `anchor_right` uses the right one. In A 6: measure from the middle of the plate (or from both edges). In BUILD 7.4: "If the middle cannot be reached: correct `FOOT_X` by what is missing, print the two anchors again (36 g)."
- **Only the two anchors wait for this.** Everything else can be printed.
- Checked by: `feet.py` (ring for three pairs of numbers), `check.py` with 288 in `cadfoot/`, search for every measured name.

**2. The door opening is compared with the finished plate, but not with the strip while it prints: "300 mm or more" can be a false "go"**
`cad/params.py:24, 83, 88`, `docs/MEASURE.md` A 13, `cad/parts.py:170` (`ref_printer` has no upper beam)
- The strip stands out 40 mm in front of the plate's body, and the front of the printer is expected 6 mm in front of it. So the strip stands **in the door opening** while the bed is up.
- At Z0 the plate's upper side is at `BED_250` + 250 + `PLATE_T` = **315.7 mm** above the table. Rib and tabs hang down to 294.5.
- A 13 expects "300 mm or more", the drawing's own value is 300, and `params.py` answers `max_height: 160` without a "NO GO". With 300 the beam would be 15 mm below the strip's top: homing or the first layer would drive the strip into it.
- **How likely?** Not very. In Bambu's P1P frame the lowest point of the upper beam is 404 mm above the frame's foot, about 410 above the table on pads. But the X1C has its own front, with a door and a screen, row 13 also asks for "anything else that hangs lower", and only this one number stands between the strip and the beam. The first time that anybody would see it is the first print with a strip on (MEASURE C 4).
- **Smallest repair:** one more condition in the list of `params.py:88`: `DOOR_TOP >= BED_250+250+PLATE_T+4`, "the strip in front of the plate does not pass under the upper edge of the door when the bed is up". Expected value in the drawing and in A 13: 400, "less than 320: no go".
- Checked by: `params.py` with `DOOR_TOP` 299, 300, 310, 316, 340; the frame mesh cut at five x and nine y.

**3. The track is set sideways by eye at a height at which nothing is near to compare with**
`docs/BUILD.md` 7.4
- It says `bed 100`, look from above: the strip in the middle between the walls with 1 mm of air at each ear, and 2 mm between the bed and each post.
- At Z100 the bed's surface is 55 mm **above** the top of the posts (which is at Z155), and the strip's underside is 66 mm above the top of the walls. Whoever looks 10 degrees beside the vertical is wrong by 10 mm. (Low posts, before round 9: 77 mm. The fault is older, the new posts only make it easier to repair.)
- What follows if it is set wrong: an ear meets the wall at the first change, or the bed comes down on the flat top of a post with its own drive. TEST_PLAN 4 (`bed 245` with the empty bed) would show it, with a person beside it. With finding 1 repaired the anchors allow only 0.8 mm. That is why this is no MUST.
- **Smallest repair:** `bed 175` instead of `bed 100`. There the strip is just below the top of the walls (z 40 to 45, wall top 49), the posts stand 20 mm above the bed beside its edge, and the pawls are still 13 mm lower. A ruler or a card of 1 mm can then be held against both. Go there from 100 in two steps, `bed 150` first: that is 5 mm above the posts, so one sees whether the bed will pass.
- Checked by: `g.py` (all heights from `params.py`).

## COULD

**4. With `exchange --steps` the motor lets go before the plate does, if the person looks for longer than about 35 seconds**
`firmware/changer/logic.h:12` (`HOLDS`), `control/x1cqueue/runner.py` (`_person`, `_warn`, `exchange`), `docs/TEST_PLAN.md` 5
- After "grip" the 60 s run. In them the question for "peel" is shown and answered, ten seconds of warning pass, and the bed needs 9 s from Z200 to Z245. Replayed with the real queue and the board's logic:

| Answer to "peel" after | Motor at Z200 | at Z230 | at Z245 |
|---|---|---|---|
| no steps (`run`, `exchange`) | on | on | on |
| up to 35 s | on | on | on |
| 40 s | on | on | **off** |
| 45 s | on | **off** | off |
| 55 s | **off** | off | off |

- TEST_PLAN 5 says "Look closely before each one", so this will happen. DESIGN says "the motor holds the ladder (at most 60 s)", which is true, but the person at the machine does not learn it.
- Harm: none in step 5 itself. Its plate is empty, and with the motor off none of 8 empty plates was lost in my runs. With a stiff print off the middle it is the author's 2 of 40, and the queue stops. But a person who is there to see whether the plate jumps then watches another case than the real one.
- **Repair:** in the text of the step "peel" (`STEPS`): "answer within half a minute: after that the motor no longer holds the ladder". No change in the board.

**5. The posts now stand above the bed when a plate is put on by hand**
`docs/OPERATION.md` "The way back" 5, `docs/TEST_PLAN.md` 9
- Both put a plate on at `bed 175`. The old posts ended 2 mm below the bed there, the new ones end 20 mm above it. The body of the plate has to go between them (2 mm on each side), the ears of the strip have to stay in front of them. Nobody has to force anything, but whoever lets the strip down behind a post, or leans an ear on it, will not know why it does not lie flat.
- Repair, one sentence at both places: "rear edge first, between the two posts; the strip stays in front of them".

**6. Small places**
- `MARK_X` (A 8) and `HEAD_FREE` (A 9) are asked for and used by no program. `HEAD_FREE` has its "no go" in the text, but `params.py` with 0.5 says nothing. `MARK_X` has no limit anywhere. One condition for the first, one word ("for your notes") for the second.
- The cap of the gear is clear up to a lip of 13.0 mm. At 14 there is the old false "no go" again (72 mm3, "holder exit / gear cap"). Expected are 10, so this is only for the record.
- BUILD 6.9: "the current flows only for some seconds in each change". From "grip" to "out" it is now about half a minute at a stretch. Harmless, but the sentence is old.

## The five questions of the order

**1. Posts.**
- **The printer:** they reach 160 mm above the table (Z155), 9 mm away from the nearer side of the door, far below the head (nozzle at 315). The bed passes them with 2 mm + `BED_SIDE`. MEASURE A 11 asks for the upper 60 mm of the bed's edge. At Z245 its surface stands only 70 mm above the table, so that covers nearly all there is. No longer look is needed because the posts became higher: every part of the bed passes the same x and y as before. During prints above 155 mm the posts stand up to 18 mm above the bed's surface beside the front corners. There is no print (X from 10 on), and the strip is 7 mm in front.
- **Strength:** printed lying, so every bending runs along the layers. 40 N at the height where the strip can meet them: 7 to 9 N/mm2. 85 N at the very top: 31 to 41, about the limit, but nothing gets there.
- **Can a plate stand on them?** In my eight runs (five stiff prints with the motor holding, two towers, one stiff print without holding) the front jumped up to z 41, without holding to z 52. The posts end at 64.5. The strip's rear edge stayed at least 2.5 mm in front of the posts' face with the motor on, 1.1 mm without. So 12 mm of height are left in the worst case. Good.

**2. The motor that holds.** The pull **during** the peel was not written down before: 26 to 61 N in my runs (the highest: 150 x 110 mm, 0.4 kg, off the middle, strong magnets), below the 80 N of the motor. If it slips there, the ladder creeps as before. After a `no` at "peel" the motor has current for 55 s more. "The way back" begins with "12 V plug out", so nobody pushes against it. If the computer dies, it lets go by itself. The queue lost nothing with the old wait: before "peel" all switches are still compared. The queue's text "push it by hand ... (its motor has no current)" can be untrue for that minute if somebody types `bed` at once without having pulled the plug: the ladder is then only stiff, nobody is hurt.

**3. Sizes, files, lists.** 248 mm, five strips, brim, turned braces, notch, two ties: `params.py`, print list, BUILD, BOM and README agree. `match.py`: 0. 129 screws, 95.23 dollars: right. The corner check does what it says. The long parts that stand at 45 degrees miss the corner as well, the strip with its brim by 6 mm. New values that nobody had tried, stages static, screws, row, stop, click, feet:

| Tried | Result |
|---|---|
| LIP_OUT 8.5; LIP_OUT 10.7 with PLATE_L 275.4 | fits |
| PLATE_L 272; BED_250 75; DOOR_X -30 | fits |
| FACE_Y -12 with JAMB 24; FOOT_Y 35 with FOOT_D 28 | fits |
| LIP_OUT 14 | false "no go" (6) |

False "go": only findings 1 and 2.

**4. Documents read as a stranger.** MEASURE B 2 and B 8 can be done as written, the commands exist and answer as the text says (read in the code: `trial` works only without `board`, `bed 100` after a cancel names the error). OPERATION: the order "home, `bed 100`, plate" is right, and so is the one time when hands may be on the track (full track or no blanks: `begin` is always asked after it, also with Astra). TEST_PLAN 7 and 9 are clear. Stuck places: findings 3, 4, 5.

**5. Free search.** Repairs in the queue since round 8 (an order of another program is forgotten only after a person was asked) hold by reading. `test_board.py` and `test_numbers.py`: 39 passed. Firmware and its Python twin have the same line. End code: differs from Bambu's only in the heights, 173 three times and 171 once. I found no single fault that starts a print on a dirty, crooked or missing plate.

**Not run by me:** the long sets, `test_uno.py`, the other tests of the queue, `ladder`, `wait`, `peel`, `out` and `feed` for the new sizes.

## Only a measurement can tell
- `DOOR_TOP`, and both front feet from the middle of the plate.
- How high the front really jumps (TEST_PLAN 5, 7, 9), and whether both front corners stay between the posts.
- The older lists: magnets, landing, silicone, firmware.

## Too complicated?
No. Nothing to take out. Two measured numbers that nothing uses should either do something or go (6).

## Verdict
- **(a) Measuring:** yes. Put the limit for the door's upper edge (2) and the way to measure the feet (1) into MEASURE first, because they belong to the same evening.
- **(b) Buying and printing after a "go":** yes. **I consider e2c02d5 ready to print, except the two anchors.** They wait for the repair in finding 1, or may be printed as they are if the two numbers of `FOOT_X` add up to 258 within 1 mm.
- **(c) Supervised tests:** yes, in the order of TEST_PLAN, with BUILD 7.4 done at `bed 175`.
- Running without a person in the room is not claimed, and not released here.

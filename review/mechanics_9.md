# Independent review 9: mechanics and simulation

Reviewed: commit 8270a61, first the changes of round 11, then the whole machine. Experiments in a temporary copy (`Temp/x1clite-review-9/cad`: `g9.py`, `h9.py`, `k9.py`, `v9.py`). No printer, no board, no outside service. Everything is CALCULATED or SIMULATED, nothing is measured. The author's long sets for the new geometry were still running, so `sim/*.txt` say nothing about it yet.

**0 MUST, 1 SHOULD, 4 COULD.** The new place of the teeth is right and costs nothing that matters elsewhere. No drawing has to change.

## SHOULD

**1. The gap at the stop is measured with the ladder pulled the wrong way, and the tape test does not ask for the worst plate**
`docs/TEST_PLAN.md:12` (2b, "ladder pulled gently inward"), `:17` (step 5), `docs/DESIGN.md:38`, `cad/check.py:210`
- The motor pushes the rail inward and stops. Pulling the ladder further inward by hand takes up the play of the drive. So gap and teeth are read at the innermost place, while in a change the teeth can stand further out by that play, toward the hook rib. That is the dangerous direction, and no list of errors has it.
- Size of the play at the rail: 0.21 mm between rack and pinion as drawn, up to 0.50 when the rail uses the 0.4 mm of air at its lip, 0.06 from the first pair of wheels, and up to 0.4 from the gear on its axle (hole 8.4, axle 8.0). I count 0.4 mm.
- My own sum, with the meshes of strip and puller, first plate on its stops, ladder 0.4 mm lower. Air at the drawn place: **2.22 mm** (3.02 for a plate at -0.8), which agrees with the author's 2.3 and 3.0.

| Errors, all toward each other | mm | Left |
|---|---|---|
| as in `check.py`: track 0.5, gap 3.0 (0), `reach` 1.0 | 1.5 | 0.7 |
| + play of the drive | 0.4 | 0.3 |
| + this plate 0.3 shorter than the one used in BUILD 7.4 (BUILD 5.0 allows it) | 0.3 | 0.0 |
| + reading the caliper, strip not quite against the lip | 0.2 | **-0.2** |

- With the last row the meshes overlap by 0.99 mm3 at strip height 42.1, before the strip reaches the pawls: rib and tooth tip meet flat on flat, with the bed's drive behind them. With one of the four rows missing they do not.
- Errors I looked at that are small: plate turned by 0.1 degrees 0.10, ladder turned by 0.1 degrees 0.10 (BUILD 7.4 and the straight edge measure both sides, so most of this is already in), heat about 0.1, the silicone giving way under the strip's weight 0.05.
- **How likely?** Not very: all of them have to be at their limits at once, and only for the first plate of a row. The ladder usually stands 0.4 mm inside (gap 2.6). That is why this is no MUST. But the repair is a few words:
  - 2b: "ladder pushed gently **outward**, toward you, until the play is out" (for the gap and for the straight edge). Then the combination above is clear in the meshes.
  - Step 5: "plate with strip on the bed, **against both stops**". As written, a plate 0.8 mm in front of them passes the tape test with 0.8 mm that the first plate of every row does not have. With it, a clean tape proves 1 mm of air on the real machine, in the worst place of the plate.
  - 2b does not say what to do when the gap is right and the teeth are not: "move the holder of `in` toward the printer, as long as the gap stays at 2.0 or more; else look at puller and rail joints".

## COULD

**2. The anchor slots allow 4.5 mm to both sides, not 6**
`cad/parts.py:177`, `docs/BUILD.md:106`
- The slot is 12 mm long in all, the screw 3 mm thick. A 3.0 mm shaft moves freely from -4.5 to +4.5 in the drawing. 4.5 is enough for a foot measured 2 to 3 mm wrong. Whoever is 5 mm off will look for the fault in the wrong place.
- Repair: "4.5 mm" in BUILD and, if that is not enough, "correct `FOOT_Y` and print the anchors again". Or slots of `t-7.5` to `t+7.5` (they stay apart by 5 mm, and 4.5 mm of ear is left at the outer edge).

**3. `cad/out/check.txt`, `spread.md` and the pictures are older than the drawing**
- `check.txt` is of 05:06, `parts.py` and `check.py` of 05:31. It still shows 20428 pairs for "peel" and 834 for "feet"; the present check has 20844 and 1530. VERIFICATION names both files as the proof of the new stages.
- I ran all 13 stages on the committed state: **all clear**. For other sizes see below. So this is only paper: write the three again before the tag.

**4. The caliper needs a word about its jaws**
`docs/BUILD.md:106`
- It works, with everything in place (see the answers), but only from above and only with jaws of at least 25 mm: the strip's top lies 19.5 mm below the top of the post at Z175. Repair: "from above, jaws down, the caliper lies over the post; its jaws have to be 25 mm long (every 150 mm caliper)". Between strip and wall there are 7 mm for the outer jaw.

**5. MEASURE C: say which tape, and what the number leaves out**
`docs/MEASURE.md:63, 70`
- "Soft double-sided tape" can be foam that creeps at once. The joint needs 0.09 N/mm2 in shear at 60 N. Mounting tape with an acrylic foam core has several times that, soft PE foam not surely. One word in the text saves an evening with crept pencil lines.
- If the plate has already come off the bed completely in step 2, the scale shows only friction. That is a true "go" for the pull, but it should be written down as "came off by itself", because the changer holds the plate in that moment and this test does not.

## The questions of the order

**Teeth 1 mm further in: what did it cost?**

| Where | Result |
|---|---|
| Room to the bed at the stop | the ladder stops 3.05 beyond its place, teeth 3.45 in front of the plate's body. Bed 2.5 mm further out: 0.95. Track also 0.5 too near: **0.45**. No contact. It matters only after a failed `in`, and then the queue stops before the bed moves |
| Ordinary worst place inside (gap 2.0, `reach` +1.0, track +0.5) with `BED_FRONT` 2.5 | 1.5 mm to the bed |
| Stroke, exit, full, row | the finished row ends 1 mm nearer to the printer. `EXIT_Y`, `FULL_Y` and their windows follow. The rear tab of the last plate is 51 mm in front of the bed, its rear edge still on the raised part of the ledge. Track length is set by the blanks, so unchanged |
| Pull with a tilted plate | the same: once the teeth touch, plate and ladder stand to each other as before, the way begins 1 mm later |
| Strength | the tooth itself has not changed, its arm is 1 mm longer in about 48. Nothing |
| Grip 8 mm | usual landing: teeth end 0 to 0.3 mm short of the rib. Worst allowed: 2.0 short, as TEST_PLAN says. I ran one change with a stiff print off the middle and the grip shortened by 3.2 mm (motor holding): passed, pull 17 N, new plate at y -0.88 |

**Setting the track lengthwise.** Yes, the jaws reach. I put two jaws (3.5 mm wide, 14 deep behind the post, 6.9 deep in front of the strip) into the drawing at Z175 with bed, plate, wall, pawl block, printer and door. No contact for any place of the jaw between 8.5 and 5 mm beside the plate, tip 1 to 3.5 mm below the strip's top. Post and strip overlap sideways there by 3 mm, with `BED_SIDE` 2.5 still by 0.7, and the post's flat side goes on outward. Pressing the caliper pushes the plate against its stops, which is right.

**Straight edge in 2b.** Yes. The flat sides of both posts reach from 4.8 to 14 mm beside the plate and run down to the height of the teeth. Nothing of ladder, pawls or front bar stands beyond that line. It has to be 280 mm long. 6.1 by the drawing is right, and 5.3 to 6.5 fits the window of the gap.

**Marks and feet.** The last pair of feet swings down freely behind a strip at up to 990.5 mm, 990.0 when the way is 0.5 short, 989.0 when it is 1.5 short. The mark at 988 has 2 mm to spare. Good.

**MEASURE C, joint and room.**
- 40 N: 0.06 N/mm2 in shear over 133 x 5 mm. 60 N: 0.09, and 0.16 at the edge of the tape, because the cord pulls 1.5 mm below its plane. While the plate is peeled (42 N on the battens) 0.11 at the inner edge. A proper mounting tape holds that, and the pencil lines tell if it does not.
- Room: ears from 0 to 8 mm beside the plate, jambs from 23, door from 34, battens from 0 inward, the strip's tabs 1.5 mm in front of the battens and moving away from them, the bed 56 mm lower. Between strip and plate body there are 10 mm for the loop. Nothing meets.
- Does it measure what the changer will feel? The main part, yes: how hard the rear still sticks. The changer pulls 13 mm lower with leaning teeth (about a tenth more from friction), moves its own ladder (up to 5 N) and pushes the row (about 3 N for each plate). The limits of 40 and 60 N against 80 leave room for that.

**Other sizes.** `BED_SIDE` 2.5 with `BED_FRONT` 2.5, `LIP_OUT` 9.5, `PLATE_L` 274: stages peel, stop, static, feet all clear. `test_numbers.py`: 3 passed, so 8 mm, 1.0 mm and the heights agree between drawing, board and queue.

## The whole machine
- Path of a plate, smallest margins I find now: teeth beside the rib 2.2 (0.7 with the author's errors), strip beside the walls 1.0 at each ear, bed beside the posts 2.0, landing 0.7 to 1.5 in front of the stops. The first was the weak one and is now in line with the others.
- The simulations drive the same `HOOK`, teeth and posts as the drawing. What they cannot show is a slack drive: their ladder stands exactly where it was sent. That is finding 1.
- I found no new part that stands in the way, and nothing that is too complicated. The straight edge and the tape test are the two best additions of this round: they look at the thing itself and not at a switch.

**Not run by me:** the long sets, `cosim.py`, `jolt.py`, `spread.py` as a whole, the queue's other tests.

## Only a measurement can tell
- The real play of the printed drive (push and pull the ladder at `in`, look at the gap).
- Whether the bed's rear stops hold a plate to within some tenths, and how far bought plates differ.
- The older lists: magnets, landing, silicone, firmware, sizes of the printer.

## Verdict
- **(a) Measuring:** yes, nothing stands in the way. The tape of finding 5 is one word.
- **(b) Buying and printing after a "go":** yes. **I consider the drawings of 8270a61 ready to print**, on one condition: the author's running sets (`swap`, `jolt`, `cosim`) end as before with the new geometry.
- **(c) Supervised tests:** yes, in the order of TEST_PLAN, with the sentences of finding 1 changed before step 2b.
- Running without a person in the room is not claimed, and not released here.

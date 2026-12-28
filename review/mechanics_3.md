# Independent review: mechanics and simulation, round 3

Reviewed: commit 5bdb63c. Line numbers are those of that commit; the author was already changing `cad/parts.py` while I wrote.

Own work in a temporary copy (`Temp/x1clite-review-mech3`, scripts in `cad/t*.py` and `sim/*.py`): solids of the drawing moved in ways that `check.py` does not try, the author's contact model with parts added, beam model of the ladder. Findings 1 and 3 were found before I opened the two earlier reports, finding 2 while I read them. No printer, board or outside service was contacted. Everything is CALCULATED or SIMULATED, nothing is measured.

**1 MUST, 2 SHOULD, 2 COULD.** The three newest repairs (braces, rib with lip, first left foot) hold. What is left is one small ridge on the strip that no check and no simulation knows, and a ladder that lies loosely where the simulation holds it at a fixed height.

## MUST

**1. The ladder carries the waiting blanks out of the track: its bars have no air above the ridge of the strip**
`cad/parts.py:282` (ridge), `:250` (`RUNG_Z`), `:211` (`brace`), `:248` (`PULL_Z`); not seen by `cad/check.py:145` and `:186`, left out in `sim/plant.py:68`

The strip has a ridge that hooks over the lip: 0.8 mm above the plate, x 122 to 173 and 193 to 246. Its inner side is a square step of 0.7 mm. When the ladder goes out, puller, rungs and braces pass over the blanks that wait on the lower level.

| Height above the lower ledge, mm | Drawn | Ladder lying on its ledge |
|---|---|---|
| Top of the ridge of a waiting blank | 5.80 | 5.80 |
| Underside of rungs and braces | 6.20 | **5.80** |
| Underside of the puller's bar | **5.70** | **5.30** |

- The ladder is drawn 0.4 mm above the middle ledge on which it lies (rail 9.4, ledge 9.0), so in reality it is 0.4 mm lower. **By the drawing's own numbers nothing is left at rungs and braces, and the puller overlaps by 0.5 mm.**
- Solids: puller against the waiting blank, 34 mm3 as drawn (ladder at -258 to -277), 181 mm3 when it lies on its ledge. With 0.3 mm less at the bars, both rungs and all three braces clash too (29 to 105 mm3).
- The puller has a slanted lead-in. In the simulation it climbs over the ridge and the blank stays. **Rungs and braces have square edges**, and they meet the square side of the ridge.
- Under their own weight they hang through by 0.07 to 0.34 mm (rung) and 0.10 to 0.49 mm (brace), depending on how stiffly their ends are held; about twice as much after months of creep. Warping and blobs come on top.
- I added the ridge to `plant.py`, laid the ladder on its ledge and let the rungs hang through by 0.15 mm:

| | Ladder out | Ladder in again |
|---|---|---|
| No ridge (the author's model) | blank stays at y -316 | `left` and `right` pressed |
| Ridge, rungs 0.15 mm lower | first blank carried **258 mm outward**, second one 241 mm, 59 N | **no blank comes**, `left` and `right` open |

- A third blank would be pushed over the end of the track. The queue then stops at "feed", after every change in which one bar touches. Nothing breaks. The same edges meet when somebody pushes blanks in under the parked ladder.
- With luck a warped print has the 0.2 mm that is missing. The machine must not depend on that.
- `check.py` moves the ladder without blanks (`ladder`), with only the finished plate (`out`), and with blanks that move along (`feed`). The movement "ladder out over standing blanks" is in no stage.

**Smallest repair:** leave the ridge out (one line). The highest point is then the strip itself. The glue has to hold alone: about 1 N/mm2 at 80 N of pull (moment 80 x 16 mm on a tongue of 166 x 7 mm), and BUILD 5 already asks for a test with 100 N. If you want to keep the ridge as a hook: a pocket of 1 mm in the undersides of puller, rungs and braces over x 118 to 250, both edges slanted, and `frame.py` once more. In both cases:
- a new stage in `check.py`: ladder from 0 to -324 over blanks that stand still, 0.4 mm lower than drawn, and once 0.4 mm lower still;
- if a ridge stays, put it into `plant.py`.

**The text goes against the ridge as well.** BUILD 5 says "the strip's top may stand at most 0.1 mm above the printing side. Sand it down if it does", and MEASURE D 1 says that nothing may stand above the printing side. The part as drawn stands 0.8 mm above it, so a careful builder sands the ridge off or throws a good strip away. MEASURE A 9 lets a head with 1.0 mm of free height pass: 0.2 mm above the ridge, before any glue. Without the ridge all three sentences are right as they stand.

## SHOULD

**2. Only the ladder's weight holds the new blank down at the end of "feed", and it is eight times too light**
`cad/parts.py:248` (puller "keeps the strip of a blank down on the ledges"), `:220` (rib), `sim/plant.py:54` (ladder can only slide)
- In the last millimetres the strip leaves the middle ledge (it ends at y -47). The sheet hangs into the printer behind it and tips the strip about the end of the lower ledge. By hand: 0.27 kg at 142 mm, so **13 N** at the outer edge of the strip (19 N with a plate of 380 g). The ladder weighs 0.30 kg and gives **1.6 N** at its inner end. It lifts.
- The right rail stops after 1.1 mm, when its rib meets the upper ledge. The left rail has no rib, and 5.3 mm of air above the drawn place.
- `plant.py` holds the ladder's height by force. With the author's sheet and a ladder that may lift and roll:

| | Strip tilts by | Rear edge above the bed at `low` |
|---|---|---|
| Height held (author) | 1.7 degrees | 13.6 mm (`swap.txt`) |
| Ladder lies by its weight | **3.6 degrees** | **0.2 mm: it touches** (the same with 5 and with 9 pieces of the sheet) |
| The same, sheet of 380 g | 3.7 degrees | 0.2 mm |
| 380 g and friction 0.4 instead of 0.25 | 4.3 degrees | 0.1 mm, push of 54 N, ladder lifted by 2.2 mm on the left |
| 380 g, both rails stopped 0.1 mm above the drawn height | 2.3 degrees | 11 mm |

- The good news: the plate still landed flat in every run, with all switches as they should be: at y -0.80 to -0.82 and turned by at most 0.06 degrees, with much friction at y -1.12 and 0.28 degrees (the author's `rough`, ladder held: 0.19). So I do not call it a MUST. But the "14 mm" in `docs/DESIGN.md` (`low`) and the limit of 25 mm sag in MEASURE C do not exist, and the rear edge lies on the magnets while the ladder still pushes. How a real magnet sheet takes that, no run can say.
- **Smallest repair:** a rib on top of **both** rails, on the part that stands under the upper ledge of the front walls when the ladder is in (y -47 to about -110), top at z 22.2 instead of 21.8, with slanted ends. On the right it can be the same rib made higher there, if it still passes the lip. It must also pass the joints of the upper ledges (22.5) with the ladder on its ledge. Then a ladder that can lift in `plant.py`, at least in one case of `swap.py`.
- Do it together with finding 1. A ladder that is held down cannot climb over the ridge any more, so the ridge has to be gone or have its pocket first.

**3. The stiffness test in BUILD 3.4 fails with a perfect ladder**
`docs/BUILD.md:36`
- "Hold the right rail with one hand, pull at the left rail with 10 N. It may move by at most 2 mm." Nothing keeps the ladder from turning about the hand. In the machine the walls do that. By the beam model the left foot moves by **40 to 400 mm** against the right one, for a hand that resists turning with 100 to 2 Nm per radian. The stiffness of the ladder is lost in that.
- The builder then looks for loose screws, prints three braces again with 100 % infill, and fails again.
- **Smallest repair:** ladder flat on the table, the outer side of the right rail against a straight edge that cannot move (a clamped batten), pressed against it at both ends. Then pull. The model gives 0.7 mm as drawn, 1.0 mm with softer plastic (1200 N/mm2), 15 mm without braces. A limit of 1.5 mm tells good from bad. Correct "drawn: 1.2" to 0.7 for this set-up.

## COULD

**4. Results that belong to an older state**
- `sim/swap_55N.txt` has 35 cases and is from commit fb62f38, before braces and spring. `docs/VERIFICATION.md` says "37 changes ... 36 pass, 1 stops both times". True for 80 N only. Run it again when the ladder is final, or name the state.
- `sim/jolt.txt` has no line for `tower` at 55 N, but VERIFICATION and OPERATION quote "25 of 40" from it.

**5. Pictures without the braces**
`docs/BUILD.md` sections 3 and 4 show `mechanism.png` and `drive.png` from before round 3: no braces, no rib. They are the pictures by which somebody puts the braces in. `python render.py` and commit. A view from below of puller, `brace_1` and the first rung would help most, because the braces lean to different sides.

## Do the repairs of rounds 1 and 2 hold?
| Repair | Holds? |
|---|---|
| Three braces | **yes.** `frame.py` gives the same numbers here. The assumptions are on the safe side: braces and joints with half their stiffness, the simulation uses 5 N/mm where 8.3 is calculated and 6.6 with soft plastic. They print flat, their screws can be reached, the tabs of finished plates pass 0.8 mm above them. Below them: finding 1 |
| Rib and lip | **yes.** The force closes inside one wall. About 1 N/mm2 where the lip hangs on the ledge. The rib runs only over the teeth, its slanted ends find the lip from the outer end |
| Test 4.5 with one wall | yes. I modelled the ladder in the single wall with the left rail loose: at most 0.43 mm at the gear at 25 and 50 N, whether the pull is in the middle or over the right rail. The ends of the lip see up to 1.0 mm at 25 N in the middle, so look at the gear, as the text says |
| First left foot 0.8 mm further in | yes. Right for pushes of about 13 N on each side at 8 N/mm. With a stiff ladder the front bar takes the turn out |
| Spring in `plant.py` | sound for the way in and out. It is not enough for the height: finding 2 |
| Order of the drive | yes, sideways as a unit |
| Posts always 2 mm beside the bed, bed 1.5 mm to each side in the check | yes |
| Screws of round 1 (12, 10, 16 mm), bracket, seats for the heads | yes, in drawing, BUILD and check |
| Landing 1.2 to 1.5 mm, none under 0.7 | yes, and it stays right with a ladder that lifts |

## For the list of measurements (nothing I can decide here)
- After gluing: how far do the strip and the lip bend when the scale pulls with 100 N at the hook rib (finding 1, without the ridge)?
- When the first ladder lies in its track: air between each rung or brace and a waiting blank, with a feeler gauge or a strip of paper.
- In TEST_PLAN 5, at the end of "feed": how far does the rear edge stand above the bed, and does the ladder lift?

## Good enough, looked at
- **Ladder 0.4 mm lower than drawn** against all fixed parts, screws and the finished row, over the whole way: no clash. Only the waiting blanks clash.
- **Hot and cold:** the strip under a warm lip is asked for in BUILD 5. Ladder and track are too far from the bed for heat to matter, and strip, ties and bars shrink alike after printing.
- **Loaded plate on the upper ledges:** 500 g in the middle of a bare sheet bend it by about 4 mm across. Edge and ledge keep their overlap of 3 mm, minus 0.2.
- **Forces:** gear teeth about 30 N/mm2 at 85 N, layers run the right way. Pulling out presses the track toward the printer, feeding closes inside the track.
- **MEASURE A, C and D** as the builder: rows, battens, cord and sag test can be done as written. Row 9 needs the ridge taken into account (finding 1). `python params.py` prints the heights that the text names.
- **Order of BUILD:** walls, ladder from the outer end, drive, holders, front bar: every part gets to its place.
- I did not repeat the long sets, and I did not look at queue or board.

## Too complicated?
No. Finding 1 makes one feature of the strip superfluous.

## Verdict
- **(a) Measuring: go.** Print the strip for MEASURE C and D after the decision about the ridge: it is the only printed part that you need now, and with the ridge the head passes 0.8 mm closer.
- **(b) Buying and printing after a "go": not before finding 1 is repaired.** It changes one line of the strip (or the undersides of six bars), no bought part. Finding 2 belongs to the same print of the rails. Correct test 3.4 before somebody does it.
- **(c) Supervised tests: go after that.** Without the repair TEST_PLAN stops at step 3 or 5 for want of a blank, without danger to hands or printer.

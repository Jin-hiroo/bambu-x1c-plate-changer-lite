**Stop: please don't build or run this version. First read the warning at the top of the [README](../README.md).**

# Build

First [MEASURE.md](MEASURE.md), all four parts with "go", your numbers in `cad/params.py`, `python build.py`, `python check.py` with `unexpected clashes: 0`, `python match.py` (does every part of the assembly have a file, the right way round?) with `0` at the end. Tools: 2.5 mm hex key, small screwdriver, side cutters, caliper, set square, ruler, a straight edge of 280 mm, luggage scale, sandpaper 240. No soldering, no sawing.

"Left" and "right" are seen from where you stand in front of the printer. "Inside" is toward the printer, "outside" toward you. All holes that take a thread are printed at 2.7 mm: the M3 screw cuts its own thread. Turn it in slowly, once, and stop when the head sits; plastic holds for a few times, not for many.

![overview](../cad/out/img/overview.png)

## 1. Print
`cad/out/print_list.md` names every file, how many, and its settings. PETG (PLA creeps at the warm door), 0.2 mm layers, no support anywhere; the files lie the right way up. About 2 kg and 60 to 70 hours. The strip stands on its front face, 274 mm long, so it stands diagonally on the plate: use a 5 mm brim. The list has one strip more than plates: the first one is used up in MEASURE.

**Print first, and try before the rest:** `pawl_left` with `pawl_block_left`; one `foot`; `gear`, `axle`, `motor_pinion`. The pawl has to fall down by its own weight, the foot too, the gear has to turn freely on the axle (sand the axle, not the gear), the pinion has to go onto the motor's shaft by hand with some force. One `switch_holder_track` with one of your switch boards in it: do board, plug and cable tie fit?

**Then the whole ladder** (rails, puller, rungs, braces, feet), `wall_right_drive_exit`, `drive_bracket` and `gear_cap`: about 480 g. With them do sections 3 and 4 first, for two short tests with the luggage scale (3.4 and 4.5). For the second one clamp the single wall upright to the table and lay the left rail on books, so high that the rungs' underside is 102 mm above the table (`python params.py` prints your number). Only when both are passed the rest is worth its plastic.

After printing, on every wall: pass a finger over the ledges. No blob, no string. Sand the two ends of each ledge smooth.

## 2. Track
Screws: 8 mm for thin plates (4 mm + wall), 12 mm for everything with 5 mm or more under the head, 10 mm for the pawl blocks, 16 mm for the two inner feet only, 20 mm for the pawls. **Take exactly the length that is written:** a longer one comes out on the other side, where plates, gear and switch levers pass.

1. Lay the walls of one side on the table in their order, outer face up. **Left side:** `front_wall_left`, `wall_left_out`, then `wall_left_plain`. **Right side:** `front_wall_right`, `wall_right_drive_exit`, then the plain one, and at the outer end `wall_right_full`. (With other numbers of places the names tell where they belong: `out`, `exit` and `drive` next to the front wall, `full` at the end.)
2. Push two walls together on something flat and join them with a `joint_plate` across the outer face: 4 screws of **8 mm** (longer ones would touch the ladder). Feel over the joint on all ledges: no step. Otherwise loosen, press flat, tighten. Then draw the **loading marks** on the outside of the right row: `python params.py` prints for each blank from where to where, **in mm from the row's OUTER end** (from the inner end the last one would be wrong: printed plastic is a few millimetres per metre shorter than drawn, the walls and the ladder alike). Check the last one when the ladder is in (3.5): push it by hand to `out`; the last pair of feet hangs down, and the marks lie 7 to 12 mm nearer to the printer than the side of these feet that looks to the printer.
3. Stand both rows up, a `tie` between them at each joint and at the outer end: 8 screws of 12 mm each, from outside (4 at the outer end). The set square has to fit between wall and table.
4. `front_bar` between the two front walls, its high middle block toward the printer: 4 screws of 12 mm through the **slots**. Put it in the middle of the slots, tighten lightly.
5. `pawl_block_left` and `pawl_block_right` outside at the inner end of the front walls, each with its own `pawl_left` or `pawl_right` (they are mirror pictures: the wrong one does not fit onto the holes): 2 screws of **10 mm**, their heads sink in. (12 mm would stand out inside and stop every blank.) Pawl between its two ears, slope up, screw of 20 mm through both ears as its axle. It has to fall by itself onto its rest and lie level with the upper ledge. If not, loosen the screw by half a turn.

Try with the plate and the taped strip of MEASURE: it slides on both levels by its own weight if you lift the outer end by a hand's width. No place where it catches.

## 3. Ladder
![mechanism](../cad/out/img/mechanism.png)

The ladder alone, inner end (toward the printer) at the upper left, left rail in front:

![ladder](../cad/out/img/ladder.png)

1. Join the rails on the table: `rail_left_1` is the inner one, the others follow. The `puller` belongs to the inner end, a `rung` over each joint, `rung_end` at the outer end. Screws of 12 mm from inside through the lugs into the rails. Feel over the joints from outside: no step.
2. Braces: `brace_1` in the first bay from the inner end, `brace_2` in the second, `brace_3` in the third, each flat between the rails and at the height of the rungs, 4 screws of **12 mm** from inside. `brace_1` runs from the right rail (inner end) to the left rail (outer end), the next one the other way, and so on: they only fit so. The motor pushes the right rail alone; the braces take the left one along.
3. Feet: the two on the puller's lugs with **16 mm** screws, the others on the rails with **12 mm** (16 mm would press the switch `out` on the way and run into the gear). The side that is flat over its whole length, hub included, looks **outward**, away from the printer, and leans on the stop. If a foot does not go in, turn it round, do not file the stop. Lifted by a finger, each has to fall by itself. The first left foot sits 0.8 mm further in than the right one: that is meant.
4. **Test: is it stiff enough?** In the hand a ladder only turns, so clamp its right rail to the edge of the table at two places, at the puller and at the first rung, something flat under it so that the feet hang free. Make a mark on the table at the left rail beside the innermost foot and pull there along the ladder with 10 N (1 kg on the scale). It may move by at most **1.5 mm** (drawn 0.8, without the braces 16). If it is more, look for a loose screw first, then print the braces with 100 % infill.
5. **Only while the drive is off the wall** (the rail's ends do not pass the gear). This needs a free line of 1.7 m on the floor or table (3.6 m with 6 places). From the outer end slide the ladder into the track between the two levels: its rails run on the middle ledges. Between its **rungs and braces** and a plate with strip on the lower ledges a card of 0.5 mm has to pass everywhere: otherwise a bar hangs through and could drag waiting plates along; print it again. (The `puller` at the inner end is meant to lie lower, about 0.4 mm above a strip: it keeps a new blank down. It may touch, but not drag: TEST_PLAN 3.) The low rib on top of the right rail goes **behind the lip** that hangs down at the window of the drive (between lip and wall); its ends are slanted, so it finds the way. By hand from end to end: it goes with one finger (below 5 N on the luggage scale). If it is stiff, find the joint.
6. Push it all the way in: a flag on the puller's right side has to meet the **block under the right upper ledge**. That is the stop that keeps the ladder out of the bed's way if the switch `in` ever fails. Look that nothing else touches first.

## 4. Drive
![drive](../cad/out/img/drive.png)

1. Motor under the `drive_bracket`, plug away from the wall: 3 screws of 8 mm (over the fourth hole of the motor the big wheel turns). `motor_pinion` onto the shaft, flat on flat, down to 0.2 to 2 mm above the bracket. On many motors the flat ends there; do not drive it further with a hammer, the big wheel is 8 mm high and still meets it.
2. `axle` into the bracket's hole, `gear` onto the axle, small wheel up, its big wheel in the teeth of the pinion. **Only then** the whole unit sideways into the window of the wall `drive`: with the bracket already on the wall the gear does not go in any more. Move the ladder a little by hand until the teeth find those of the rail. 4 screws of 12 mm.
3. `gear_cap` on top: 2 screws of 8 mm. It holds the upper end of the axle.
4. Push the ladder by hand: the motor turns with it. It has to run from end to end without a hard place.
5. **Test: does the lip hold the rail at the gear?** Hold the big wheel with thumb and finger (only a quarter of the pull arrives there) and pull along the track with 25 N at the **right end** of the puller, close to the rail; then with 50 N; then the same the other way. **No tooth may jump.** (With only one wall standing the middle of the puller would just turn the ladder.) If one does, the lip or the rib is broken or badly printed; the motor's strength (6.9) does not cure it.
6. **If this was the early test with one wall:** take the two screws of `gear_cap` out and lift it off the axle, then the four screws of the bracket, draw the drive out sideways as one unit, then the ladder out of the wall. Go on with section 2, then 3.5, then 4.2 and 4.3 again.

## 5. Plates and strips
The glue is **flexible silicone** (Permatex Ultra Black), nothing stiff: PETG grows about five times as much as steel, and with epoxy the warm strip would bend the plate's front up by some millimetres (`sim/glue.py`, CALCULATED). Finish **one** plate with all tests below before you glue the others.

0. **Gauge every bought plate before you glue it:** a magnet sticks; the marker is the one for the X1; the rear tab and its slot fit the printer's stops; and front lip to rear tab is as long as on the plate that you measured (`PLATE_L`), within **0.3 mm** (a plate that is 0.8 mm longer would land on the stops); and the openings in the lip begin no further left than your `LIP_OPEN` (silicone would come up through them).
1. **Try the silicone first**, on the strip from MEASURE and any piece of smooth steel or an old plate, in the way of 2 to 4. Tear it off after a day and look: silicone on both faces over the whole pocket, no bare steel in the middle, a head in every hole. If not, more silicone. Press a fingernail into it **in the middle between two holes**, too: air reaches it only through the holes. If it is still soft there, wait three days more, and give the plates that much time as well.
2. Sand the underside of the lip lightly where the strip will sit (only the lip, never where the plate lies on the bed), and the strip's tongue. Clean both with alcohol. **On the printing side** tape over the marker and the openings of the lip. **Underneath no tape where the tongue will lie** (mark its place with a pencil from the strip itself): the marker's stripe reaches into it, and tape there would stay under the tongue, with the silicone on the tape instead of on the steel. The marker is read from above; silicone below it does no harm.
3. Plate **upside down** on a flat table with a sheet of paper on it. Rub a thin film of silicone into the lip where the pocket will lie, and into the pocket. Then one unbroken bead along the whole pocket, **clearly higher than its rim** (4 to 5 mm): filled only level with the rim it would never reach the steel. Turn the strip over into its place in front of the lip: both lie flat, so the strip's top and the printing side are level by themselves. Strip against the front edge of the **lip**, in the middle: it stands out by the same on both sides (caliper; about 8 mm, 8.5 at a plate that is 257 mm wide). Press until the strip lies flat on the paper; about 0.1 mm stays between the pocket's rim and the lip.
   **Silicone has to come out of every one of the holes.** If one stays empty, push more in through it. Smooth it off level: the holes are wide at that end, and what sets there holds the strip like the heads of rivets.
4. **No silicone on the printing side or on the marker:** nothing sticks to a plate that has been touched by it. Take off what comes out at the edge with a dry cloth at once, not with alcohol, and wash your hands. A straight batten and a weight of about 1 kg on the tongue, 24 hours, or as long as the trial of step 1 has needed. Then take the tape off, and look before anything gets warm: marker free, no tape left anywhere, both sides flat.

Then:
- the strip's top may stand at most 0.1 mm above the printing side. Sand it down if it does;
- **the marker must be free of glue and plastic**;
- **weight:** the plate right way up, the two ends of its strip on the two battens of MEASURE C (13 to 35 mm in front of the plate's body) along the edge of a table, the plate hanging out free over the floor. One clamp at each end around strip, batten **and table top**: the plate's weight would tip a batten that only lies there. That is how it hangs into the printer in every change. One hour: the front edge of the lip may not have risen off the strip (a card of 0.1 mm does not go in more than at first);
- **pull:** lay the plate flat on the table's edge, a 4 mm card under its body, the strip's tongue still on the table and the hook rib just beyond the edge, as it lies on the track's ledges later. Hold the plate down at its front and pull level at the hook rib with 100 N (10 kg): it must hold, and not have moved afterwards;
- **warm:** home the printer at its screen, plate on the bed, `bed 100`, bed at **80 C** at the screen for ten minutes. A straight edge over the smooth part of the strip, 15 to 30 mm in front of the plate's body, from ear to ear: the ends stand at most 0.5 mm higher than the middle, and the plate's front edge lies flat on the bed. (If your `HEAD_FREE` is less than 1.5: `HEAD_FREE` minus 1.0.) More: do not glue the others, and print nothing with this one. Five times warm and cold again, then **weight** and **pull** once more.

The strip tried in MEASURE served for the silicone trial; the print list already counts it.

## 6. Wires
Everything here with the USB plug and the 12 V plug **out**.

1. **Program on the UNO first**, without the shield: [Arduino IDE](https://www.arduino.cc/en/software), open `firmware/changer/changer.ino`, choose "Arduino Uno" and its port, press the arrow. Close the IDE.
2. Shield: under the driver's place **X** two jumpers on `M0` and `M1`, none on `M2` (8 microsteps). Driver A4988 into place X, its `EN` pin at the `EN` of the shield: **the wrong way round it burns.** Stick the heat sink on. Shield onto the UNO.
3. Motor plug to the four pins beside X. (Never pull or plug it while 12 V is on: that destroys the driver.)
4. Seven switches, two wires each, `S` and `G`:

| Switch | Where it sits | Pins on the shield |
|---|---|---|
| `in` | left front wall, inner holder | X- (or X+, the same) |
| `park` | left front wall, 56 mm further out | Y- |
| `out` | left, second wall | Z- |
| `left` | front bar, left | Abort |
| `right` | front bar, right | Hold |
| `exit` | right wall, first place | Resume |
| `full` | right wall, last place | CoolEn |

   **Leave the third wire of each switch (V, VCC, +) alone** and tape it.
   Each board lies in its holder, tied with one cable tie; the lever looks through the window into the track. The holders: screws of 8 mm, in the middle of their slots. All three on the left side are the same part. **`in` is put on upside down**, turned by half a turn: its plug points to the printer, those of `park` and `out` point toward you. The ladder has to meet the free end of each lever first; from the hinge side a switch clicks up to 9 mm too early or too late. The two in the front bar: same trays, one tie each.
5. UNO and shield into the `box`, two ties in a row around both, box on the table on the right side beside the motor, about 400 mm in front of the plate: from there every cable is shortest. Cables along the outside of the walls, ties at the windows. Those of the left side cross **under** the track, along a tie. None may hang into the track. The cables of `in` and `full` come out just too short with 70 cm: lengthen both by about 30 cm (two wires each).
6. 12 V supply to the shield's blue terminal, with a short piece of two-wire cord from the terminal adapter of its plug: **plus to +, minus to -**, checked twice. Never into the UNO's round socket.
7. USB plug in, 12 V still out. In `config.json`: `"board": "usb"`. `python -m x1cqueue switches 60`: press each switch. If **all** show `pressed` when nobody touches them and open when pressed, your make has the other contact on `G`: use its `V` wire instead of `G`, on the same shield pin.
8. 12 V plug in. Ladder at park, `python -m x1cqueue ladder in --alone`. Wrong direction: 12 V out, turn the motor's plug around.
9. **How strong the motor is.** The small screw on the driver sets it. First tie the track to the table (cord or clamp), or it slides away before the motor slips. Hands off rack and gear. Tie a cord around the puller's **cross bar, close to the right rail, never around a tooth**, hook the luggage scale into it and hold it while `ladder out --alone` runs: it has to slip at **85 N** (8.5 kg, 80 to 90). Turn the screw by an eighth of a turn at a time, with a dry screwdriver, 12 V out. Clockwise is usually more. By calculation that is reached at 1.0 to 1.3 A, depending on what the gears lose; the current flows only for about half a minute in each change. **The motor also has to slip at least 15 N above the highest pull of MEASURE C** that belongs to prints you allow. If the highest setting gives at least 55 but less than 80 N, the machine is all right, but then nothing high or stiff may stand in the rear third of a plate (OPERATION, "Your own limits": write the force there). A noise like a ratchet at the gear is not the motor that slips but teeth that jump: back to 4.5. Less than 55 N, or a motor too hot to touch after ten rounds: stop, motor or driver is not what was ordered. After it has slipped the ladder stands somewhere: push it to `in` by hand before the next `ladder out --alone`.

Now [TEST_PLAN.md](TEST_PLAN.md) steps 1 to 3, still on the table.

## 7. In front of the printer
1. Two people or a wedge: lift the front of the printer by a finger's width, `anchor` under the left front foot, `anchor_right` under the right one, foot in the ring; `foot_pad` under both rear feet, or the printer stands crooked.
2. Track up to the printer between the two anchors, their slotted ears outside of the walls: 2 screws of 8 mm on each side. The inner ends of the walls stand in the door opening beside the plate's path.
3. Door open at 90 degrees, a wedge or tape holds it there. It must not touch the holders on the left side. For the screws of front bar, `in` and `park` there are only about 15 mm in front of the heads then: open the door further while you set them, or use the long end of a hex key with a ball head.
4. Home the printer at its screen, then a plate with strip on the bed, **against both stops at the rear**, and the ladder parked. The heights are those that `python params.py` prints "for the set-up" (here for the sizes as drawn). `python -m x1cqueue bed 100`, `bed 150` (`clear` minus 25: now the bed stands 5 mm above the two posts, look from above whether it will pass between them), then `bed 175` (`clear`): strip and walls are at the same height now. Set the track in **both** directions:
   - **Sideways:** a card of 1 mm can be held between strip and wall, the strip stands in the middle, 1 mm of air at each ear. **Look at the bed itself as well:** between its edge and each of the two posts there must be air on both sides, about the same (2 mm by the drawing).
   - **Lengthwise: from the printer's side of each post to the outer face of the strip `LIP_OUT` + 30: 40.0 mm** for the sizes as drawn (`python params.py` prints yours, "posts to strip"), measured with the caliper **from above**, jaws down (they have to be 25 mm long), one jaw behind the post, the other in front of the strip's end, **not more than 0.5 mm off on both sides**. Then the ends of the track stand exactly where the plate's body begins. Everything hangs on this: 2 mm too far out, and a strip that comes down meets the teeth of the ladder. The slots of the anchors allow 6 mm to both sides; the middle of a slot means nothing. (Not enough: correct `FOOT_Y` and print the anchors again.)

   Tighten the anchors, measure both once more. Sideways they let the track move by less than 1 mm. If that is not enough: correct `FOOT_LEFT` and `FOOT_RIGHT` in `params.py` by what is missing (one larger, the other smaller), `python build.py anchor anchor_right`, and print these two again.
   **Now mark the place:** a pencil line on both anchors along the walls' ears, and tape on the table along the track's outer end, on both sides. Whoever pushes blanks in pushes the track toward the printer, and the question "begin" asks whether it still stands there. If it does not, or if anchors, printer or front walls were moved: this step again.
5. Measure once more at both sides: table to the upper ledge, 122 mm (`python params.py`), and the track level. Then the distance from posts to strip of step 4 once more.

Then [TEST_PLAN.md](TEST_PLAN.md), from step 4.

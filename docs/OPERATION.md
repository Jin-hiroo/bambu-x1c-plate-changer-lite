# Daily use

Only after [TEST_PLAN.md](TEST_PLAN.md). Until its last step is passed, somebody stays beside the machine.

## A row of jobs
1. **Blanks.** Clean plates, each with its strip, printing side up. Ladder parked (push it by hand until the switch `park` clicks: its motor has no current). Push them one after another into the **lower** level from the outer end, strip toward you, so far that the outer face of its strip stands between **its two marks** on the wall and **never further in** (BUILD 2; `python params.py` prints them for your number of places; the last blank has only 5 mm). A pair of feet has then clicked down behind each of them but the last. Never leave the first place empty: that blank would not come in time. The upper level is empty.
2. **First plate.** If the printer was switched off: home it at its screen first, before a plate is on the bed, then `bed 100` (right after homing the bed stands under the head). One clean plate, also with its strip, straight on the bed, against the stops at the rear. Door open to its wedge.
3. **Files.** Slice as usual for the X1 Carbon with 0.4 mm nozzle (one plate per file, "Export plate sliced file"). For prints higher than 73 mm (exactly: **your `file` minus 100**, `python params.py` prints it; with a bed that goes down only to 240 it is 68) use `gcode/end_x1c_lite.gcode` as "Machine end G-code", in a copy of the printer profile that you use only for the changer.
4. In `control/`:

```
python -m x1cqueue rail 0          # finished plates on the track now
python -m x1cqueue blanks 3        # blanks on the track now
python -m x1cqueue add a.gcode.3mf b.gcode.3mf c.gcode.3mf d.gcode.3mf
python -m x1cqueue run             # leave this running. From the second row on: run --clean, if you have taken the last print off and put a clean plate on
```

`run` asks before it moves anything: `begin` before every change, then `bare` and `clean` in it. (Only with Astra as the witness, below, the next change **begins by itself** once the bed is at 45 C. Ten seconds before, one line appears in the window.) **Each question shows a number. Look at the machine, then type `ok` and that number, for example `ok 4827`, or `no`.** The number is good for one minute. Later than that: press Enter, the question comes again with a new number.

After `begin` ten seconds pass before anything moves. **After the two others the machine goes on at once:** step back first, look, then type. In those seconds nobody touches it. **After the ok to "clean" the start order is out: `no` ends only the queue then. Stay until the print has begun, and if anything changes, cancel it at the printer's screen.**

| Question | When | You look whether |
|---|---|---|
| begin | before the first movement, after every stop, and before each change as soon as the bed has cooled down | ladder parked, track at its mark on the table, door open, nothing in the way, right numbers of plates, no hand in the machine |
| bare | the finished plate is outside, the bed stands at about half height | the bed is completely bare, the finished plate with its print stands on the upper level, nothing is left in the chamber |
| clean | the new plate is on the bed | exactly one clean plate lies straight and flat, its front edge parallel to the bed |

`no` works at any time. The ladder stops at once, the bed ends the step that it has begun. **If a hand is in danger, pull the plugs of the printer and of the 12 V supply.**

## One hand on the printer
While `run` works, **nobody else gives the printer orders**: not at its screen, not from Bambu Studio, Bambu Handy or any other program. The bed is strong enough to break the track if somebody moves it while the ladder or a blank stands over it, and nothing can stop it. So: LAN Only mode on, no other program that is connected to the printer, the access code known to this queue only (make a new one at the printer's screen if others have it), and somebody who watches in the same room.

What the queue does about it: before every step and while the ladder moves it looks at the printer's status, and it stops at once when another **program** has given an order (if MEASURE B 6 has shown that your printer tells it), and orders nothing more until you have said `closed`. If the order came while our own print was going on, the row ends after that print. What somebody does at the **screen** it notices only after the move, or not at all.

## Astra as the witness, and you in the room
`"eyes": "astra"` in `config.json`: the camera's picture goes to GPT-6.3 Astra through the Codex program on your computer. Only a clear "yes" counts; "unsure" or no picture hands the question to you, and the machine waits. Astra gets the picture of now and the example that you have kept (`photo keep bare`, `photo keep clean`). The switches have to agree as well. Use it only after TEST_PLAN steps 11 to 13. It spares you the typing, not the staying: **running without a person in the room is not released.** Astra itself advised against it twice ([../astra/concept.md](../astra/concept.md), [../astra/review_1.md](../astra/review_1.md)): a picture is true for the moment in which it was taken, and shows neither a corner that stands up by a millimetre nor two sheets that lie exactly on each other. And a 3D printer with an open door that runs alone is a fire risk that no plate changer takes away: smoke detector, nothing that burns nearby.

## Limits for each print
| Limit | Why | Who checks |
|---|---|---|
| PLA, PETG, TPU | the door is open | queue |
| bed at most 80 C | glue and strip | queue |
| at most 160 mm high | print head, door opening | queue (`max_height`) |
| at most 500 g | pull of the ladder, ledges | queue (`max_grams`) |
| X 10 to 246, Y 5 to 250 | edge of the plate, strip | queue |
| print sequence "by layer" | the head must not come near a finished part | queue |
| stiff wide parts not in the rear third | they stay on the magnets longest and need the most pull. With a motor that slips at 80 N one of 120 high towers at the very rear stuck in the simulation, and some needed all of it; 100 other random prints came out. With 55 N 18 of 40 such towers stuck, and 2 of 15 wide stiff parts (the queue stops then) | **you** |
| tall narrow parts firmly stuck (brim); none in the rear third if "Your own limits" say so | the plate tilts by up to 23 degrees while it is peeled, and jerks when the magnets let go | **you** |
| the filament sticks at 45 C but the part does not come off by itself | textured PEI lets cold parts go | **you**; a loose part is what the question "bare" is for |

### Your own limits
Copy this onto a note beside the machine, with your numbers from MEASURE and BUILD 6. **The queue does not know these limits, only you do**; look at the note for every file before `add`.

| My number | What it means for every print |
|---|---|
| highest pull (MEASURE C) bare ______ N, test block ______ N; motor slips at (BUILD 6.9) ______ N | the motor at least 15 N above the pull of the bare plate, or no row at all. One of the pulls 40 N or more, **or** motor below 80 N, **or** motor less than 15 N above the test block: **nothing that is higher than 70 mm, stiff or heavy in the rear third of the plate (Y above 170)**, also no narrow tower with a brim |
| room behind the bed (MEASURE A 12) ______ mm | less than 30: prints higher than 70 mm only up to Y ______ (250 minus what is missing) |
| `file` minus 100 = ______ mm | anything higher needs `gcode/end_x1c_lite.gcode` in its printer profile (the queue refuses it otherwise) |
| `max_height` ______ mm | the queue refuses anything higher |
| after a cancelled print the bed goes to Z ______ (MEASURE B 8) | deeper than `file`: hands away after a cancel, the plate may hang on the pawls |
| the queue notices a move at the screen: yes / no (B 6) | no: nobody touches the screen during a change |

If you want the queue to keep the shorter Y limit for you, for every print, high or not: `"limits": {"y": [5, 242]}` in `config.json`.

## While it runs
- **Taking finished plates off:** from the outer end of the upper level, while the printer is still **printing**, with at least ten minutes left on its screen. From the end of a print until the next one runs, hands off the track. Then say how many are left: `rail N`. (Said during a change, the number is thrown away, and the window of `run` asks for it again.)
- **Refilling:** push cleaned blanks in from the outer end of the lower level, as in step 1, also only while the printer is still printing: **each one to its own marks and never further.** Nothing holds a blank there, it slides on easily. One that stands more than 50 mm too far in lies under the bed, no switch feels it, and the bed comes down on it with all its force. **Look at every single one:** a blank that is pushed by the next one can come to stand too far in, above all on a long track. The finished plates on the upper level hide the marks of the first place: take them off first, look from above, and measure from the outer end of the track to the strip (`python params.py` prints both numbers). Then `blanks N`. So the number of jobs has no limit.
- Do not touch plate, bed or screen. The queue notices another job, an error, homing and a restart of the printer, and stops. **It may not notice when somebody only moves the bed at the screen**: in the middle of a change that could push a blank against the bed (the motor then slips).
- When the track is full, or there are no blanks, the queue waits and says so. Nothing is lost. **This is the one time between two prints when hands may be on the track:** nothing moves before you have said the number and answered `begin`.

## When it stops
**The queue has stopped. The printer may not have. Before a hand goes near the machine:**

```
python -m x1cqueue still
```

It waits until every move of the bed that this queue has ordered has been seen to end, up to 100 seconds, and then begins its answer under `now` with **AT REST** or **HANDS OFF**. **As long as it does not say AT REST, keep your hands out, whatever the printer's screen shows:** a printer can carry out an order minutes after it has accepted it, and until then it looks idle. (`now` in the answer of `run`, and the note in `python -m x1cqueue status`, say the same for the moment in which it stopped.) The cases, **the first one that fits counts:**
- **Another program has given the printer an order** (it says so, with the name of the order in brackets; `project_file` is a print): nobody knows when the printer carries it out. **If a plate change is going on, or a print has been ordered that has not begun, do not wait: switch the printer off at its plug now** (then `off`, as in the next case, and the way back): the ladder stands where it was, and the bed may come up against it, or a print begin without a plate. This warning comes in the window of `run` at the moment in which the order is heard, whatever the queue is doing. Otherwise close that program. If it began something, let it end, or cancel it at the printer's screen. When you have **seen the end**: `python -m x1cqueue closed`, then `still`. A print that never appears: the plug and `off`, as in the next case. No other program is connected at all? After a `run` was started twice in quick succession it can be the late answer to an order of your own: look at the printer for two minutes, then `closed`.
- **A start was ordered, and nobody has seen it begin** (it says "HANDS OFF, the plate stays where it is"): **nobody knows whether it still comes, also not after ten minutes, and also not if the screen says "idle" or the printer does not answer.** This holds for `trial` without a board as well; there use `still` wherever `run` is named here: it notices when the print has begun. The plate stays on the bed, hands away. Plain `run` goes on watching, for four minutes each time: if the print begins after all, everything goes its usual way. If you do not want to wait, or the print stands finished on the plate and the queue has never seen it going on (then it cannot tell it from one that is still to come, and your word is not taken for it either: one mistake would be enough): switch the printer off at its plug, wait half a minute, switch it on, look at its screen (if it asks whether to go on with a print: no). **Do not home it yet**, but type `python -m x1cqueue off`: that is the only word that takes the order back. Until then `bed`, `exchange`, `run --clean` and `remove` refuse, also after the computer was restarted. Then the way back below; the bed's height is unknown now, so with the row "Z is not homed".
- **A move of the bed was ordered, and nobody has seen its end:** the bed may still go up or down, also after minutes in which everything has stood still, and also after a `no` or when the network is gone. `still` again, until it says AT REST. If it never does, or you cannot wait: the plug, as above, then `off`.
- **It prints:** let it end, or cancel it at the screen. The queue does not know better than the printer. Plain `run` takes a print up again that is still going on; then nothing else has to be done.
- **It does not answer, and nothing was ordered that has not been seen to end:** its screen decides. If that is dark, its power plug out.
- **The queue was stopped during a print:** when the screen says that the print is over, start plain `run` once, so that the queue notices it as well, and answer `no` to its question, if one comes. (Without that, `bed` and `run --clean` refuse: "still marked as printing".)
- **"Somebody else used the printer", or anybody may have started something at its own screen:** no program is told that before it begins. Look at that screen for two minutes first, also after AT REST.
- **Then** touch the bed's edge: warm means wait.

Only now the way back. The queue orders nothing more until you start `run` again, and then it asks "begin" first. Never help a stuck plate while the 12 V supply is plugged in, and never before `still` has said AT REST.

**The way back is always the same** (the printer idle, everything still, the bed cold):
1. **12 V plug out.** The printer stays on, the USB cable stays in.
2. Take out by hand what is not where it belongs, at whatever height the bed stands: the finished plate (lift the front of its strip off the teeth of the ladder, then draw it toward you), a blank that lies in front of the bed, loose parts.
3. Push the ladder by hand until the switch `park` clicks.
4. `bed 175` (your `clear`). Not higher: the top of a tall print would meet the print head. (The program refuses it while a change is unfinished or a tall print of the queue may still stand there. `bed 100 --empty` says that nothing does.)
5. Look for the cause (table). Clean plate with its strip on the bed, straight, against the stops: rear edge first, between the two posts, the strip stays in front of them.
6. `rail N`, `blanks N`. 12 V plug in, `run --clean`.

A job that failed is marked `failed` and does not come again by itself: `add` it once more if you want it.

| Reason | Cause to look for |
|---|---|
| ladder did not reach "in" / "out" / "park": blocked | a plate that hangs crooked, something in the way, gear not in the rack. Push the ladder along its whole way by hand (12 V out) and find the place where it is stiff. If it stopped on the way in with a blank, it has pushed that against the front bar: look whether the bar still stands where it stood |
| the pawls did not hold | the plate came down to the lower level. Pawls that do not fall freely, strip loose. Clean the pawls' pivots |
| the finished plate did not arrive outside | hook rib broken, strip come off, or a very strong hold on the bed |
| no new plate arrived | no blank, or a foot has not fallen behind it: push the blanks in as in step 1 of "A row of jobs" |
| the new plate is crooked | something under one side, ledge dirty |
| the new plate did not go up with the bed | strip caught on a ledge or pawl: look at the wall on that side |
| the switch clicked after ... mm instead of ... | loose switch, or the motor has slipped: tighten the switch; motor current (BUILD 6) |
| the switch "in" clicked ... mm after "park" had let go | one of the two is loose, bent, or was moved: TEST_PLAN 2b. Or something lies in the way at the inner end |
| the switch "in" has not let go | the switch sticks, or the ladder did not move at "grip" |
| another program has given the printer an order | Bambu Studio, Handy, or whoever knows the access code: see above, `closed`, and "One hand on the printer" |
| something moved at the switches during the step ... | a plate touched, a loose switch or plug: `switches 60` and shake the cables |
| the motor no longer holds the ladder | the printer or the network was too slow between "grip" and "peel". The way back, then again; if it comes back, look at the network |
| the printer did not start the job; nobody has seen it begin | see above, "A start was ordered". LAN mode, Developer Mode, a message on its screen |
| the board does not answer / restarted | USB cable, 12 V plug; then `switches` |
| the printer did not report the end of its moves; nobody has seen the end of a move | see above, "A move of the bed was ordered": `still`. Then the network, or the printer was switched off |
| the motor had already let go of the ladder when the bed was down | the printer has carried out "peel" too late: the plate may have jumped off the teeth. Look, then the way back |
| Z is not homed | the printer was switched off. Steps 1 to 3, then **take every plate off the bed**, home at the screen, go on with step 4 |
| something the printer shows on its screen (marker, plate) | the plate lies wrong. Cancel the print at the screen, never "resume" after a message about the plate |

## Care
Before every row: do both pawls lie down (no switch feels them). Every 20 changes: do the pawls fall by themselves, do the feet, is each strip still tight (pull with two fingers), are the teeth and hook ribs sharp, does the rear edge of the plates leave marks on the ledges. Every 100: draw the track away from the printer (below) and check the force of the motor as in TEST_PLAN step 2; pull at each strip with 100 N. The printer keeps every file that was sent: delete the `x1c_...` files from its storage now and then. Wash plates only after the strip's glue has hardened for a day, in at most 60 C warm water.

## Taking it away
Pull the 12 V plug and the USB cable. Lift the printer's front by a finger's width (two people, or a wedge), pull the anchors out, draw the whole track away to the front. **As long as the track stands there, print nothing that has not come through this queue:** after every print higher than 73 mm Bambu's own end code lowers the bed past the pawls, and they tear the plate off under the hot print. When you put the track back: [BUILD.md](BUILD.md) 7 and [TEST_PLAN.md](TEST_PLAN.md) steps 4 to 6 again. Nothing is screwed or glued to the printer. For its normal use the strip on the plate does no harm, but the door does not close with a strip on the bed: keep one plate without.

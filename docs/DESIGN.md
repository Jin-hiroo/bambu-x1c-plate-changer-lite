# Design: how the parts, the board and the queue fit together

This page is the contract between mechanics (`cad/`), board (`firmware/`), G-code (`gcode/`) and queue (`control/`). Numbers marked * depend on the owner's printer (MEASURE): they come out of `cad/params.py` (`python params.py` prints them) and stand in `config.json`. `control/tests/test_numbers.py` compares the numbers of all programs with the drawing.

## Words
| Word | Meaning |
|---|---|
| strip | printed bar glued under the front lip of every plate, 274 mm wide; its two ends stand out 8 mm beside the plate ("ears"). Under it hang one **hook rib** in the middle, whose inner face leans over by 30 degrees, and two **tabs** at the outer edge, which press the front switches and push the finished plate in front of them |
| track | two printed walls in front of the printer. Upper ledges carry finished plates, lower ledges (26.5 mm below) carry blanks |
| pawls | two flaps at the printer's door on the upper level. A strip coming from below pushes them up; they fall back by their weight, and a strip coming from above rests on them |
| ladder | the only thing the motor moves: a frame that slides between the two levels. Its two teeth, 24 mm wide, lean like the hook rib and take the finished plate out; pairs of falling feet push every blank one place on. Driven at its right rail; diagonal braces take the left one along, and a lip at the window of the gear keeps the rail at the teeth |
| place | one place on the track: 306 mm for finished plates, 315 mm for blanks |

## Bed heights (Z as in G-code: bigger = lower)
| Name in config.json | Z as drawn | What stands there |
|---|---|---|
| `hold` | 100 | bed at rest between change and next print; also where the camera looks at the new plate |
| `file` * | 173 | the deepest place a print file may ever go to: the strip's hook stays 2 mm above the pawls. Files that go lower are refused (Bambu's end code goes to height + 100, so prints up to 73 mm need nothing; for 73 to 160 mm the slicer gets our end code) |
| `clear` * | 175 | the deepest place where a strip on the bed is still 1.6 mm above the ladder's teeth |
| (pawls) * | 188 | strip touches the pawls |
| `hang` * | 200 | the strip lies on the pawls, most of the plate still sticks to the bed. Here the ladder takes hold |
| (ledges) * | 215 | strip of a blank stands on the lower ledges |
| `lay` * | 216 | bed 1 mm below the blanks' level: magnets hold the plate, the strip still lies on its ledges |
| `low` * | 245 | bed down: finished plate peeled off by 56 mm; a blank comes in with its front 30 mm above the bed, its sagging rear edge lower: 12 mm above the bed with a stiff joint at the strip, but with the silicone, a heavy sheet or strong magnets it may touch the bed in the last part. In the simulation that did no harm (SIMULATED) |

## Switches (7), all on the track, closed = pressed
| Name | Pressed when |
|---|---|
| `in` | the ladder is at its inner end. The way from where `park` lets go to where `in` clicks is measured once (`reach` in config.json, about 50 mm by the drawing) and compared each time: it does not depend on where the ladder was parked. Its board is mounted the other way round than the two others: the bump has to meet the free end of each lever first |
| `park` | the ladder stands 56 mm outside of that (a bump, 4 mm long; it also passes over it on the way) |
| `out` | the ladder is at its outer end, 324 mm from the inner one |
| `left`, `right` | the tabs of a blank have come to within 1.5 mm of their final place in front of the bed. Only a strip on the LOWER level can press them |
| `exit` | a finished plate's strip stands at the first place of the upper level (ladder out) |
| `full` | a finished plate stands at the last place of the upper level |

**If `in` fails:** when it clicks too early, or sticks, `reach` is wrong and the queue stops before the bed comes down (more than 1.0 mm off). When it never clicks, a flag on the puller runs against a block under the right upper ledge, 3 mm beyond the ladder's place and 3 mm before anything of it would be under the bed; there the motor slips (`cad/check.py`, "stop").

**Air between teeth and hook rib when a strip comes down:** 3.0 mm by the drawing, 2.3 for the first plate, which a person lays against the stops (measured in the drawing). Allowed errors toward each other: the track 0.5 mm too far out (BUILD 7: 40 mm from post to strip), the switch `in` set at the outer end of its window (TEST_PLAN 2b: 0), `reach` off by 1.0. Together 1.5; what is left is for the play of the drive (about 0.4, taken out by hand before measuring), plates of unequal length (0.3) and reading the caliper, and the tape test of TEST_PLAN 5 looks at the sum on the real machine. `cad/check.py`, "peel", moves the strip down in steps of 0.25 mm with all of that at once.

## One plate change
The bed moves only on orders over the network, the ladder only on orders over USB. Never both at once. After each step the queue looks, and only then orders the next.

| # | Step | Order | Must be true before | Must be proven after |
|---|---|---|---|---|
| 0 | rest | none | job over, no error, still the same job, bed at most 45 C | `park` pressed; `in`, `out`, `left`, `right`, `full` open; Z is homed; blanks left |
| 1 | clear | bed to `clear`, or it stays where the print file has left it if that is higher | | end of move reported, no switch has moved |
| 2 | hook | ladder to `in` | | `in` pressed, `park` open, `left` and `right` open, 56 mm counted, `reach` as measured |
| 3 | hang | bed to `hang` | `in` pressed | no switch has moved |
| 4 | grip | ladder 8 mm out: after about 7 mm its teeth press on the hook rib, and the motor slips | | `in` has let go; `park`, `out`, `left`, `right` open |
| 5 | peel | bed to `low` | the motor holds the ladder (it does for 60 s; if the grip is older than 30 s, the queue stops here), so the teeth keep hold of the hook rib when the last magnets let go | `left`, `right` still open (else the pawls did not hold and the plate has come down); the motor still has current (else the printer was so late that nobody held the ladder: stop and look) |
| 6 | out | ladder to `out` | | `out` pressed; `exit` pressed at the end and pressed anew during this step; `left`, `right` open; 317 mm counted |
| 7 | show | bed to `clear`: a loose part up to 160 mm high could still stand on it, so no higher | | `left`, `right` open; witness: "the bed is bare, the finished plate with its print is outside" |
| 8 | low | bed to `low` | witness said yes | `left`, `right` open, `out` pressed all the time |
| 9 | feed | ladder to `in` | | `in` pressed; `left` AND `right` pressed anew, just before it; 324 mm counted, `reach` as measured |
| 10 | lay | bed to `lay` | | `left`, `right`, `in` pressed without a break |
| 11 | park | ladder 56 mm out | | `park` pressed, `in` open, `left`, `right` still pressed |
| 12 | up | bed to `hold` | `park` pressed | `left` and `right` have BOTH opened, once: the plate went up with the bed |
| 13 | look | none | | witness: "one clean plate lies straight and flat, its front edge parallel to the bed". Steps 8 and 14 follow a person's answer at once, without a warning time in which the scene could change |
| 14 | start | the print | nothing has changed since 12. The order is written down before it goes out (`pending`) | the printer shows our job as going on. Until it has, or a person has switched it off, nothing else is ordered: no time that passes takes an order back. That the printer shows our name and says "finished" proves nothing if nobody has seen it printing (an old state can stand under a new name). Then only the plug settles it (`off`): a person's word would be one mistake away from taking the plate off before a print. The printer's own marker check stays on |

The first plate of a run is laid on by hand: bed to `hold`, then steps 13 and 14, with `park` pressed.
If anything is missing, the queue stops, with the reason in plain words, and orders nothing more. It never tries again by itself.

**One report proves nothing.** It may be old and arrive after newer ones, and parts of two may mix. So whatever settles an order or lets a hand go in (the end of a move, a print that has begun or ended, AT REST) counts only when two complete reports say so, each asked for after the one before (`Printer.agreed`). One rule for the running queue and for the next start of the program.

**Moves of the bed are written down in the same way** (`move`: the marker behind them) before they go out, and stay open until that marker stands in the printer's status or the printer was switched off. As long as one is open nothing is ordered, also after a restart, and `still` tells a person to keep their hands out.

**An order of another program** is kept in the same way (`other`): the printer's answer to it goes to everybody, so the queue knows that something may come, but not when. It stops at once, says HANDS OFF, and orders nothing until a person has seen the end of it (`closed`) or the printer was switched off. So all three, our starts, our moves and the orders of others, follow one rule: **open until seen to be over, however long that takes.** The last look for such an order stands directly at the point where ours goes out, the first word about it comes from the thread that listens, and what is heard while a command ends is written down after the connection is closed.

**The one order that would be dangerous** is "ladder in" from `out` while the bed is not at `low` or not bare: it pushes a blank against the bed. The board cannot know the bed's height, so the queue must know it (last marker still in the printer's status) before each ladder order. While the ladder moves, the status is looked at five times a second: an order of another program shows by the printer's answer to it, and the ladder stops. **Nothing can stop the bed**, and its drive is stronger than the track: that is why only one hand may be on the printer (OPERATION). The motor slips at about 85 N (set by hand, BUILD 6) without breaking anything.

**Why "grip":** when the bed leaves the plate, the last magnets at the rear let go all at once and the bent plate springs. In the simulation it jumped off the pawls with some prints. Teeth and hook rib lean over each other, so a strip that the ladder pulls is drawn down. When it still jumps, the teeth reach 12 mm up behind the rib, the motor holds the ladder meanwhile, and two posts beside the plate's path (38 mm high, bevelled toward the printer) keep its front from coming down to one side. With low square posts and a motor without current every fifth stiff print off the middle got stuck in the simulation.

## Board: Arduino UNO with a "CNC shield V3" and one A4988 driver (X place), NEMA17 motor, 12 V supply. USB cable to the computer
Pins: STEP 2, DIR 5, ENABLE 8 (low = on). Switches between signal and GND with the internal pull-ups, normally open contacts: `in` 9, `park` 10, `out` 11, `left` A0, `right` A1, `exit` A2, `full` A3.
Orders: `?` look; `I` go in; `H` grip; `O` go out; `P` park; `X` stop. Each line carries a number and a check sum, the answer repeats the number.
- `I`: from `park` (max 66 mm) or from `out` (max 340 mm). `H`: only from `in`, 8 mm. `O`: only from `in` or directly after `H` (max 340 mm). `P`: only from `in` (max 66 mm).
- A move ends 3 mm behind the click of its switch: then the bump stands in the middle of the lever, a blank lies against its stop, and the feet have fallen behind the next blanks (SIMULATED: stopping at the click itself is 2.6 mm too early, and no blank comes). Or it ends "blocked" when its length is used up, or "stopped" by `X`, or when nothing has been heard from the computer for 3 s during a move.
- `left`/`right` pressed while the ladder goes out: error, stop.
- 25 mm/s with ramps, the last 13 mm at 8 mm/s. The motor is off (ENABLE high) 1 s after a move, after "grip" 60 s.
- For every switch: pressed now, since when, number of presses since start, length of the last press. For a way in: `reach`, the steps from where `park` let go to where `in` clicked. Bounce 15 ms. A freshly started board has no memory and says so (`boot`).
- Steps per mm: 200 x 8 (microstep jumpers) x 4 / (12 x pi x 1.5) = 113.18.

## Printer
LAN Only mode and Developer Mode. FTPS upload (one owner reports error 553 on firmware 01.12.00.00: see [../research/market.md](../research/market.md) C, and MEASURE B tests it before money is spent), MQTT 8883 for status, moves and start, camera RTSPS port 322 (needs `ffmpeg`).

## Reused from [bambu-a1mini-plate-changer-lite](https://github.com/Jin-hiroo/bambu-a1mini-plate-changer-lite) (same owner)
Queue program, file check, test world, "second witness" with a number to type, structure of the documents. Changed: the steps, the file limits, the board, the camera.

# What was checked, how, and what is unknown

**Nothing here has touched a real printer or a real part.** Words: PUBLISHED = read at a source; CALCULATED = by hand or a small program; SIMULATED = contact model or test world; ASSUMED = a guess that MEASURE or TEST_PLAN has to replace.

## Checks and results
| Check | What it does | Result (2026-12-25) |
|---|---|---|
| `cad/build.py` | every file: closed body, one piece, fits 250 mm, nothing begins in the air, area that hangs flatter than 40 degrees | passed, [../cad/out/print_list.md](../cad/out/print_list.md) |
| `cad/check.py` | exact overlap of all parts, all 129 screws with heads and room for the key, the printer's front and the bed, in 13 stages of the change, also the ladder lying lower than drawn, over blanks that wait, a strip that comes down beside the teeth with every allowed error at once (track, switch, first plate at its stops), the last pair of feet falling behind the last blank at both ends of its marks, and running against its inner stop; and where each ladder switch clicks | `unexpected clashes: 0`, [../cad/out/check.txt](../cad/out/check.txt) |
| `cad/spread.py` | the same with other sizes of the printer and other numbers of places | [../cad/out/spread.md](../cad/out/spread.md) |
| `cad/match.py` | every printed part of the assembly against the files to print, by volume and moments up to the third, in all 24 ways of turning: a left part is not a right one | every part has its file, none too few, none too many. (It would have found the missing right pawl, which six rounds did not see, `review/mechanics_6.md`) |
| `sim/swap.py` | 39 complete changes with forces, the ladder's motor limited to 80 N, and all once more to 55 N: bending plate, magnets, friction, falling pawls and feet. Prints of all kinds, up to 1 kg; crooked and shifted blanks (one 2 mm too far in, where the loading marks begin, was run by itself); bed 1.5 mm too high or low; sticky pawl; loose ledges; thin sheet; full row | all pass but one, which stops as it should (magnets more than twice as strong), both times ([80 N](../sim/swap.txt), [55 N](../sim/swap_55N.txt)) |
| `sim/jolt.py` | the moment when the last magnets let go, at real speed, with random weights, places, frictions, magnets and speeds | the hook never lost a plate. With 80 N of pull 219 of 220 came out (some tall ones at the very rear needed all 80). **One of 120 tall towers at the very rear got stuck:** it had come off by itself while the bed went down, 25 mm beside the middle, and the plate had turned by 3 degrees; the motor slips and the queue stops. (0 of 120 with the teeth as they were before round 11: no difference that means anything.) With only 55 N: 18 of 40 tall prints at the very rear stuck, 2 of 15 wide stiff ones there, none of 85 others. With the motor off during the peel 4 of 40 stiff ones off the middle were lost or stuck ([../sim/jolt.txt](../sim/jolt.txt)) |
| `sim/frame.py` | the ladder as a frame of beams: how far its left side stays behind the driven right one, and how far the rail goes away from the gear | [8.2 N/mm](../sim/frame.txt) (without the braces 0.7). At 80 N the rail goes away by 0.45 mm; the teeth are 2.85 mm deep in each other (without braces and lip: 7 mm, they would jump) |
| `sim/glue.py` | the warm strip grows more than the steel lip: does the plate's front stay flat? | with silicone the bending is 16 to 39 Nmm at 45 to 80 C, the magnets hold 177. With epoxy it would be 600 to 1430: that is why it is not used |
| `sim/cosim.py` | the **real** queue, G-code and board logic move that mechanism at real speed and see only its switches; one change takes 114 s, without the answers of the witness | all 7 cases as expected, [../sim/cosim.txt](../sim/cosim.txt) |
| `control/tests` | the queue against a made-up printer and changer: every proof missing once, every message lost, doubled or late, network, cable, disk or program failing at any moment, "no" at any moment, starts and moves of the bed that come minutes late, one old report or a piece of one at any moment of a row | all pass |
| `control/tests/test_uno.py` | the compiled program of the UNO, instruction by instruction, beside its Python twin | all pass |
| `control/tests/test_numbers.py` | queue, board, example settings and end code have the numbers of the drawing | all pass |

## Forces
| | N | Kind |
|---|---|---|
| Magnets, straight pull on the whole plate | 230 from the only published measurement (a washer on a worn sheet), 266 in the model, 380 and 600 as the strong cases | PUBLISHED and scaled; ASSUMED |
| Pull to draw the finished plate out | 13 to 26 usual; 48 to 60 a plate-size block, a mixed row, very strong magnets, a high tower at the very rear; 72 with 1 kg, twice what is allowed | SIMULATED |
| What the motor can give, gears 4 : 1 | 111 at 1.2 A and 139 at 1.5 A without losses (0.44 Nm is meant with both coils at 1.5 A; in microsteps it is 0.71 of that); with 70 to 90 % for the gears 78 to 100 and 97 to 125, a little less while it turns | CALCULATED |
| Push to feed the blanks | 10 to 24 with 3 places; up to 38 for a moment with 6 | SIMULATED |
| Load on each pawl while peeling | up to 21 | SIMULATED |
| Strip bending between the pawls | 10 N/mm2, ends 2 to 3 mm up for a moment; PETG stands about 40 | CALCULATED |
| Silicone under the strip at 80 N | 0.1 N/mm2 in shear. If the strip hung free, 0.9 in tension at the tongue's tip, where the silicone sets in the wide ends of 11 holes; on the track the ledges carry that. A blank that hangs out into the printer: 0.3 ([sim/glue.py](../sim/glue.py)); an old data sheet of the product, seen in a search result, says 1.8 (tension) | CALCULATED; [PUBLISHED](https://zeus.phys.uconn.edu/wiki/images/archive/20121126211906%21Black_Silicone_Adhesive_Sealant.pdf) |

## Where a new plate lands
0.8 to 1.3 mm in front of the bed's rear stops, sideways as far off as the blank lay on its ledge (at most 1.0 mm), turned by at most 0.1 degrees (SIMULATED, 37 kinds of change). The spread comes from friction and magnets, so on one real machine it should be smaller. The front bar moves the mean. **On the safe side is more, not less:** a plate that lies on the stops is hollow at the rear, and no switch feels it.

## What is not known
1. **Every size of the printer** that is marked "measure these" in `cad/params.py`. They were read from drawings of the P1P frame, photos and pictures. MEASURE A.
2. **Whether the X1C accepts a plate that lies up to 1.5 mm too far in front**, with a strip on it. MEASURE D.
3. **Firmware:** upload over FTPS on 01.12 (one report of failure), start by `project_file`, moves by `gcode_line` after a print, the markers 200 to 205 in the status, `home_flag` after a print. MEASURE B.
4. **How late a printer can carry out an order that it has accepted.** Assumed: any time. The program waits 90 s for a move and 240 s for a start, then it stops and keeps hands off until there is proof.
5. **What the printer's status shows when somebody moves the bed at its screen** (perhaps nothing) **or from another program** (its answer to that order goes to everybody who listens, as other programs report). MEASURE B 6.
6. **How strongly and how far the magnets pull**, and so the jerk when they let go. MEASURE C.
7. Real friction, warping of printed parts, creep of PETG beside a warm bed, wear. TEST_PLAN 9 and 14.
8. How well silicone holds on printed PETG (nothing published was found; it sets in holes with wide ends, like rivets). BUILD 5: a trial that is torn open, then weight, 100 N and 80 C on the first plate.
9. Where the switches really click (drawn: 1.8 mm above the body, bump 2.6 mm before its middle). TEST_PLAN 2 and 5.
10. Whether a tall narrow print stays on its plate when it is tilted by up to 23 degrees and jerked. Not simulated: prints are glued to the plate in the model.
11. What Astra sees through the printer's camera, and what not. Surely not: a corner that stands up by a millimetre, two sheets exactly on each other. TEST_PLAN 11 to 13.

## Simplifications of the simulation that could hide a fault
- Track and strip are rigid; the ladder has one spring, between its driven right side and its left one (5 N/mm, softer than calculated; one case with 3, one with 20). It lies on its ledge by its weight and can lift at its inner end and at its left side as far as its ribs allow, and its bars hang through by 0.5 mm; the plate bends only from front to rear, in 9 pieces, not sideways (a blank's leading edge hangs 0.9 to 1.4 mm in the middle, CALCULATED; `check.py` moves it over the front bar with 2.5 mm). The joint at the strip is stiff; a reviewer's runs with 2 to 3 degrees more landed well.
- The bed moves on perfect guides.
- `swap.py` runs 3 to 6 times faster than reality, except where the last magnets let go (`cosim.py` and `jolt.py`: real speed).
- A print makes the plate under it 20 times stiffer; it never comes off.
- The printer's marker check, its cameras and its firmware are not simulated.

## Known and accepted
- **Somebody is in the room, always.** What happens in the seconds between the look at the bed and the next step is seen by nobody else: if a plate is taken away just then, no switch feels it, and only the printer's own marker check is left.
- If somebody moves the bed while the ladder is on its way, nothing can stop the bed. The ladder stops at once if it was another program; after the move, or not at all, if it was somebody at the screen.
- One wrong word of the witness **and** a fault that no switch can feel, in the same change, can start a print on a dirty plate.
- A `no` does not stop a step of the bed that has begun.
- When the 12 V supply fails, the ladder does not move and the queue stops; the finished plate may hang half off the bed until somebody comes.
- The door stands open: no ABS, ASA, PC; more noise; a fire would have air. Never without a smoke detector.

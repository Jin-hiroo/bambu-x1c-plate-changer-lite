# Decisions

Two concepts were written without knowledge of each other: [Claude's](CONCEPT_CLAUDE.md) and [Astra's](../astra/concept.md). This page compares them and says what was built, and why.

## The two concepts
| | Claude, "ladder" | Astra, "each plate to its own tray" |
|---|---|---|
| Moving plates | straight in and out through the door, on two storeys in front of the printer | a row of trays that moves sideways in front of the printer; each tray is itself a flat fork |
| Letting go of the magnets | the bed goes down, the plate's front stays on two pawls: it peels from front to rear. No force from a motor of ours | a tapered fork is pushed under the sheet while it lies on the bed |
| Motor | one stepper with a rack | one continuous servo with a slip clutch |
| Space | 0.3 m wide, 1.0 m deep for 4 jobs | 2.6 m wide for 5 jobs, about 0.4 m deep |
| Prints | up to 160 mm high, 500 g | up to 100 mm high, 150 g |
| Every added job | plate, strip, 315 mm of printed track | plate, fork, wheeled cradle, track |
| Electronics | UNO, shield, stepper, 12 V, 7 switches | Pico, servo, 5 V, 3 home-made contacts |
| Feared most by its author | sizes of the printer that nobody has published; whether a plate laid down from above lands in its place | fork scratches the soft magnet sheet, or drags the new sheet along; landing against the rear stops |

**Both agree** on: the front door is the only way; the door stands open, so PLA, PETG and TPU only; Z gives the lift and cannot take a plate out; nothing of ours may stay on the bed while it prints; an independent queue program that proves every step and a witness that can see; the printer's own marker check stays on; measuring with cheap tests before buying.

## What was built: the ladder
1. **Peeling with the bed.** The bed's own drive separates plate and magnets, and nothing is pushed under the plate. (With a high print at the very rear the plate's own rear edge slides about 15 mm on the soft magnet sheet: SIMULATED.) A fork under the sheet has to win against the magnets over the whole length, and every scratch it makes is on the printer, not on a cheap part.
2. **2.6 m of width** for five jobs fits on few tables; and the whole row of finished prints is shaken at every change.
3. **Height and weight.** 160 mm and 500 g instead of 100 mm and 150 g.
4. **More plates are only more of the same track.** Motor, switches, board and program stay.

## What was taken from Astra's concept
- Its test of the rear stops became MEASURE part D: where a plate lies that was laid down from above, and what the printer says to it.
- The limit for the pulling force: the motor slips before something breaks, and MEASURE C has a number at which to stop.
- Reference pictures for the camera witness: bare bed and seated plate, taken on the owner's printer.
- The warning about the marker: strip and teeth stay clear of the front strip that the printer reads (`MARK_X`).
- Its strict word about running alone: "Unattended R6 remains open". As delivered, a person answers the three questions of every change.

## Ideas that lost
| Idea | Why |
|---|---|
| Magnets or suction to lift the plate | the bed is the stronger magnet |
| Gripper arm that peels the plate itself | 80 N and more at the end of an arm (CALCULATED); that is where the big `x1c` design spends its money |
| A stack of blanks, drawn from below | saves 1 m of lower ledge that is there anyway, and scratches the print surfaces |
| Pushing the prints off with the head (AutoClear, FarmLoop and others) | not a plate changer; one print that sticks ends the row; costs more than $100 as a kit |
| One long belt | two directions are needed: out with prints, in with blanks |
| Closing the door between prints | second motor, and ABS or ASA would need it. Printed PETG parts at the door would not stand that heat anyway |
| Switches that feel the plate on the bed | a wire to the bed, or something above it while it prints |

## Changes that the simulation forced
| Found | Repair |
|---|---|
| The strip landed on the wall's edge when it came down | walls stand 6 mm further out, guide faces at the pawls |
| The hook slipped off the tooth, because the plate tilts by up to 24 degrees | hook rib moved inward, its face leans over by 30 degrees, the ladder's teeth lean too |
| A blank stopped in front of its feet did not get pushed on | feet reach 9 mm less than the ladder's stroke, so they always fall behind the sheet |
| The next plate climbed onto the one before | tabs at the strip's outer edge push it, and a 1 mm bump lifts its rear |
| When the last magnets let go, the bent plate jumped off the pawls | posts beside the plate, and the step "grip": the ladder takes hold before the bed goes down |
| At real speed the plate jumped up to 10 mm high at that moment, and with a tall print at the very rear the hook lost it in 5 of 60 random trials (`sim/jolt.py`) | hook rib 13.4 mm deep instead of 9, upper ledges 4.5 mm higher to make room for it: 0 of 60 |
| With real speeds and switches the ladder stopped at the first click, 2.6 mm early, and no blank came along | the board goes on for 3 mm after every click |
| A plate that turned by 5 degrees while it came off met the square end of a wall | the walls open toward the printer by 3.5 mm on each side |
| With 4 or 5 places a wall joint met the switch `full` | every place beyond the third is the same set of short pieces |
| The switch `in` was met from the hinge of its lever: by the drawing it clicked anywhere from 4.5 mm too early to 4.5 mm too late, depending on 0.35 mm of play | its board is turned round; all three now click 2.0 to 3.0 mm before the goal (`cad/check.py`, stage "click") |
| Screws were not in the drawing check: three kinds stood in the way of blanks, gear and a switch, two could not be reached | all screws, with heads and room for the key, are in `cad/check.py`; lengths and bracket changed |
| The motor pushes only the right rail. Drawn as a stiff body that did no harm; as thin printed bars the left side would have stayed 3 to 6 mm behind, and every blank would have come in crooked (found by a reviewer, `review/mechanics_2.md`) | three flat diagonal braces, and the first foot on the left sits 0.8 mm further in, which is about what is left of the lag; the simulation now has the spring |
| Nothing held the rail at the gear: from about 25 N on the teeth would have come apart | a rib on the right rail and a lip at the window: the gear can only press the rail against its own wall |
| Epoxy under the strip: steel and PETG grow differently, and the front of a warm plate would have bent up by some millimetres (`sim/glue.py`, after a remark of `review/software_4.md`) | flexible silicone in a 0.6 mm pocket, with holes through which it grips |
| The strip had a low ridge that hooked over the plate's lip. The ladder lies 0.4 mm lower than it was drawn, and its bars would have caught there and carried waiting blanks out of the track (`review/mechanics_3.md`) | no ridge; 0.6 mm more air under all bars, with slanted edges; a check stage for it |
| Only the ladder's weight held a new blank level while it hangs into the printer: its rear edge would have come down on the bed | a rib on both rails under the upper ledges; the simulated ladder now lies loose |
| Finished plates stand 298 mm apart in the row, not 306: the strips slide over the rear tabs. The switch `full` was 7 mm out of reach (`review/mechanics_4.md`) | switch moved; the simulation asks for it |
| If the switch `in` failed, the plate would have come down onto the ladder's teeth, or the ladder would have gone under the bed ([Astra](../astra/review_1.md)) | the board measures the way between two switches, the queue compares it; a fixed stop on the right wall |
| The right pawl and its block were drawn as mirror pictures but printed as left ones; they do not fit there ([mechanics_6.md](../review/mechanics_6.md)) | four files instead of two, and `cad/match.py` compares assembly and print list for ever |
| With a tilted plate one tooth of the ladder carries nearly everything, at its tip and across the layers: 30 N/mm2 with a high tower, 39 to 44 when the motor slips, against 13 to 43 in data sheets | teeth 24 mm wide instead of 10: 13 and 16 to 18 N/mm2 (CALCULATED) |
| When the last magnets let go under a stiff print off the middle, the plate's front jumped up by 25 mm, over the low posts, came down turned and stuck behind them: 3 of 15 random prints (found when the simulation was repeated for the wide teeth, and by [mechanics_7.md](../review/mechanics_7.md)) | posts 38 mm high instead of 16 and bevelled toward the printer; the motor holds the ladder during "peel" (one line in the board's program, and the queue no longer has to wait until the motor is off) |
| A plate lip only 0.1 mm longer than expected gave a false "no go", because two parts were drawn touching | the gear's cap is 3 mm shorter; `cad/spread.py` tries more sizes, also those just beside the drawn ones |
| The teeth had 1.2 mm of air to the hook rib of a first plate at its stops, and the errors that the documents allowed came to 1.4, without the place of the whole track, which nobody set lengthwise ([Astra](../astra/review_2.md)) | teeth 1 mm further in: 2.3 mm of air; narrower windows, the track set to 40.0 mm from post to strip: 1.5 mm of errors, all at once in `cad/check.py`; a test with tape on the teeth |
| A start that came late was called failed after four minutes: the person took the plate, and the print began on the bare bed ([Astra](../astra/review_2.md)) | the order is written down before it goes out and stays open until the printer shows it, or was switched off (`off`). Until then nothing else is ordered |
| The same for the bed: a move that the printer carried out 155 s after the order found the person with their hands at the machine, because the program had given up after 90 s and said "wait a minute" ([Astra](../astra/review_3.md)) | every move of the bed is written down before it goes out and stays open until its own marker is seen, or the printer was switched off. `still` asks and tells |
| "The new name is shown as finished for a minute" was taken as proof that a start was over; the old state can last longer than any minute one chooses ([Astra](../astra/review_3.md)) | only a print that the queue has seen going on counts; otherwise the plug (`off`). A person's word (`seen`) was accepted for a while: one mistake would have been enough ([Astra](../astra/review_6.md)). For a while a state that differed from the one before the order counted as well: it helped only in the first print after switching on, four rounds had to repair something in it, and it was taken out |
| One old report that arrived late could end a move that had not begun, or settle a start ([Astra](../astra/review_4.md)) | two complete reports, each asked for after the one before, have to agree; one rule for everything |
| An order of another program stopped a change, but was answered with AT REST while it was still to come, or was one line in the log before the next change ([software_11.md](../review/software_11.md)) | it is written down like our own orders and stays open until a person has seen its end (`closed`). It is looked for at the last moment before anything goes out, told at once, and written down even if it is heard while a command ends ([Astra](../astra/review_6.md)) |
| With another lip than 10 mm the windows for setting track and teeth were wrong, and with a short lip and a bed that stands out the inner stop came too late ([Astra](../astra/review_3.md)) | `params.py` prints the windows from the measured lip and says NO GO for such a bed |
| The marks for the blanks were to be drawn from the inner end with a ruler; printed PETG is 0.2 to 0.5 % shorter than drawn, and the last pair of feet would have come down on the strip ([mechanics_10.md](../review/mechanics_10.md)) | drawn from the outer end, where walls and ladder shrink together |
| Blanks sag by up to 15 mm | they come in 30 mm above the bed |

## Money
$100 is just enough for four jobs in a row ([BOM.md](BOM.md)). Nothing was left out for it. What a little more would buy: about $17 for a fifth plate, $33 for a fifth and sixth, $49 for a fifth to seventh, which is the end of this track; about $10 for original quality switches.

## Not done, on purpose
- **No board with Wi-Fi, no servo.** The owner has an UNO; a computer stands within reach of a USB cable. A stepper counts its way, so a switch that clicks at the wrong place is noticed.
- **No sensor that weighs or sees the plate itself.** Two switches prove that a blank has come straight and has gone up with the bed; that the bed is bare and the plate clean only an eye can say.
- **No lock between bed and ladder.** The bed is moved by the printer, and nothing cheap can stop it. A real lock would have to cut the printer's motor current. So one person at a time uses the printer, and stays in the room.
- **No automatic second try.** After any doubt the machine stands still.

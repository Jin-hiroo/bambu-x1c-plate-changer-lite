# Independent review: mechanics and simulation, round 7

Reviewed: commit f701938 (all line numbers are from there). While I worked, the author began to change the posts in `cad/parts.py`; where that matters it is said below.

Own work in a temporary copy (`Temp/x1clite-review-mech7`: `rv/stl.py`, `same.py`, `mut.py`, `lug.py`, `fe.py`, `puller2.py`, `creep.py`, `yaw.py`, `end.py`, `box.py`, `rv/sim2/`, `rvp/`, `cadfix/`, `cadpost/`). No printer, board or outside service was contacted. Everything is CALCULATED or SIMULATED, nothing is measured. I began with the printed files and read the older reports only after my own pass (HISTORY and DECISIONS before, as the brief asks).

**1 MUST, 2 SHOULD, 4 COULD.** The MUST is no danger, but one number in the drawing that turns an ordinary measurement into a false "no go". The files, screws, threads, left and right, wide teeth and marks otherwise hold.

## MUST

**1. A lip that is only 0.1 mm longer than expected ends in "no go", because two printed parts are drawn with no air between them**
`cad/parts.py:333` (`gear_cap`), `:345` (`holder_top`, the switch `exit`), `docs/MEASURE.md` A 7 and end of A ("**Go** only with `unexpected clashes: 0`")
- The holder of `exit` begins at y -359.00, the gear's cap ends at y -359.00. Drawn at LIP_OUT 10.0 they touch.
- The holder moves with the measured lip (`LIP_OUT`, through `OUT_Y`), the cap does not. So every lip longer than 10.0 mm makes them overlap:

| LIP_OUT | Overlap |
|---|---|
| 10.0 | 0.0 mm, touching |
| 10.1 | 0.1 mm, 7 mm3: `check.py` says "holder exit / gear cap", **unexpected clashes: 1** |
| 10.5, 11.0 | 0.5, 1.0 mm |
| 11.5 | 1.5 mm, 108 mm3; this is the only clash in all thirteen stages (`ladder` and `wait` run with the repair) |

- What happens: the owner measures the lip with a caliper, writes 10.2 into `params.py`, and the document tells them to stop. Nobody has published this size, so a value above 10.0 is as likely as one below. `cad/spread.py:6` tries only `LIP_OUT=9`, the harmless side.
- With exactly 10.0 the two parts meet without any play; the 0.2 mm in the screw holes may just hide that.
- **Smallest repair**, tried in `cadfix/`: the cap ends 3 mm earlier on that side: `y-26,y+26` to `y-26,y+23` in `gear_cap()`. Its screw head at +20 still sits on the plate. With LIP_OUT 11.5 `static`, `screws`, `ladder` and `wait` are clear then; at 10.0 the short cap (in `cadpost/`, together with other trials) brings no new clash in any stage. Add `LIP_OUT=11` and `LIP_OUT=12` to `spread.py`.
- Do it before anybody measures.
- Checked by: `check.py static` with `XLITE_TRY=LIP_OUT=10.1` and 11.5 (exit code and text), sizes of both parts for six values.

## SHOULD

**2. After the jump at the release the plate's front corner can get caught behind the square post**
`cad/parts.py:120` (`POST`), `:121` (`front_wall`), `docs/OPERATION.md:47` ("none of 40 high towers at the very rear stuck")
- I ran 20 towers of `jolt.py` with the present teeth. **Seed 15 fails:** 60 x 60 x 150 mm, 0.43 kg, at x 175, y 200, magnets 5200 N/m2. All allowed by the queue.
- What happens: when the last magnets let go the plate jumps 3 mm to the left. The front corner of its body (x -3) comes down behind the left post, whose inner face stands at x -2. The square rear face holds it with 6 to 20 N, the ladder pulls on, the plate turns to -8.5 degrees, jams in the walls, and at -39 mm the teeth have left the rib.
- It is no lucky number: with the ladder's speed changed by -1.5 to +2.5 mm/s it failed 8 of 8 times. With the old teeth of 10 mm the same 8 went well (they release the plate at another moment). The trap is the post, not the tooth; the new teeth only show it. So `jolt.txt`, made before the teeth were widened, is not valid any more.
- Harm: the plate hangs crooked with its print, half over the bed. The queue stops at "out", nothing starts. A person frees it. No MUST, because only a high tower at the very rear did it (1 of 20), none of 20 others (mid, wide, block, bare; these ran with the soft arms described below).
- **Repair:** a slope on the post's side toward the printer, so that the corner slides out. I tried three in the simulation, all on failing cases: a slope of 10 mm (1 of 1 good), of 5 mm (5 of 5), and the chamfer of 2.8 mm inside the present post with the post 22 mm higher, which the author has in work (3 of 3).
- **Take the last one.** A slope that begins at y 0 makes the front walls longer than 250 mm (10 mm more would be 260: longer than the bed).
- Then repeat `jolt.py` for tower and wide with the final post and teeth, correct the sentence in OPERATION with the new numbers, and print `front_wall_*` only from the new files.
- Checked by: `rv/sim2/tr2.py` (force on the post, place and turn of the plate every 0.08 s), `jf3.py`, `near15.txt`.

**3. `brace_2.stl` lies partly in the corner of the bed that the printer keeps free**
`cad/parts.py:400`, `cad/out/stl/brace_2.stl`, print list ("already stand diagonally")
- The part is 235 x 222 mm and runs from the front left to the rear right corner. Centred on the bed, as a slicer puts it, its end lies from x 10.4 and y 16.8 on. The X1 Carbon excludes x 0 to 18, y 0 to 28 (its cutter corner; from the profile as I know it). 47 mm2 of the brace lie inside.
- The slicer will refuse or warn, and the text says that the files are ready as they lie. It belongs to the first 480 g of plastic. A person who does not know why may scale or tilt it.
- All other 38 files are clear of that corner, also with 5 mm more around them.
- **Smallest repair:** turn this one the other way (front right to rear left), or one sentence in the print list: "move `brace_2` 9 mm to the right" (it then reaches from 19 to 255). `build.py` should look at this corner, like it looks at 250 mm.
- Checked by: `rv/stl.py` (outline of every file against the corner), `rv/box.py`.

## COULD

**4. The distances "from the outer end of the track" start at a line that is not the end of the track**
`cad/params.py:84`, OPERATION "Refilling"
- They are counted from `TRACK_END` (989.8); the walls end at 991.0. As drawn that is 1.2 mm, harmless.
- From LIP_OUT 11.2 on, `N_BASE` jumps from 3 to 4 and the walls end at 1238, but the printed numbers stay "584 to 636". Somebody who measures from the outer end then puts blank 1 about 247 mm too far out. That is the safe direction (no blank comes, the queue stops), but the number is wrong.
- Repair: use the real end of the last wall in the printed line. `SEG` 248 would also move that jump up to LIP_OUT 14.

**5. The USB plug does not go into the UNO in its `box`**
`cad/parts.py:350`, BUILD 6.5
- The short wall in front of the USB socket is 9 mm high (floor 2.4). The UNO's board stands with its solder points at about 4.4 to 6.0, its socket is 10.9 high, so the plug's metal begins at about 7.6 and its plastic at about 6. The wall is 1.4 to 3 mm too high.
- The tie "around both" needs about 170 mm; the BOM asks for "at least 140".
- Repair: notch from z 4 instead of 9 (`bx(-1,3,10,58,4,30)`), or say "cut the wall away with the side cutters"; two ties in a row.

**6. Print list and BUILD disagree about the strips**
`cad/parts.py:391`, BUILD 5, last line
- The list says 4, which is one for each plate. BUILD says "print one more than plates", because the one of MEASURE C is used up. The brim of 5 mm for the strip (3.4 mm wide at its foot, 37 high, 274 long) stands only in BUILD 1. A person who prints from the list comes out one strip short, or loses one.
- Repair: a note in the strip's line: "and one for MEASURE; brim 5 mm".

**7. `match.py` compares drawings, not files**
`cad/match.py:22`
- It draws `P.PRINT` anew and never opens `out/stl`. After a change of `params.py` without `build.py`, or after `build.py NAME`, it still says 0. Text at BUILD, first line: "does every part of the assembly have a **file**".
- Today nothing is wrong: I compared all 39 files with the drawings, all are the same. The check itself is right: with four wrong hands put in on purpose (puller, `brace_1`, `anchor_right`, `rail_right_3`) it found all four. The smallest difference that it has to see is 0.0052 (puller, mirrored) against a limit of 0.004: enough, not much.
- Repair: read volume and centre of the file as well, or let it fail when a file is older than `params.py` or `parts.py`.

## The teeth, 24 mm wide
- **Strength:** my own model of the whole puller (voxels of 1.1 and 1.5 mm, 2000 N/mm2) gives 16.5 N/mm2 across the layers with 85 N at the tip of one tooth. The author says 16 to 18. At 55 N it is 11. Good.
- **The arms:** the cut of 2.2 mm under them (lead over the strips) lies on the pressed side: no problem. The highest stress moves to the cross bar beside the arm: 22 N/mm2 at 85 N, along the layers. Good.
- **New, and not in the documents: the cross bar (14 x 4.4 mm) twists.** With a load at the tip of one tooth this tooth sinks by 4 mm at 27 N, 8 mm at 55 N, 12 mm at 85 N, and goes back by 2.3, 4.8 and 7.3 mm. That sounds bad, so I gave each arm its spring (4.3 Nm/rad) in the contact model: 20 towers, 5 wide, 5 middle, 5 block, 5 bare, peel and the first 75 mm of the way out. In motion the arms turn by 4 degrees at most, because the rib also pushes up and friction holds. 39 of 40 went well (two that `jolt.py`'s limit of 9 mm called lost went on normally; with soft arms that limit is 1 mm too small); **the one that did not is seed 15 again** (there the motor slipped at 80 N). The waiting blank below moved 0.5 mm, as without the twist. **No change needed.**
- **Do they catch anything?** Plate coming down shifted by 0.5 mm, turned by up to 0.8 degrees, ladder 1.3 mm outside to 2.3 mm inside of its place: the puller is never touched. Tongue of the strip against the teeth, in the poses of two simulated changes (tilt up to 24.6 degrees): never nearer than 2.6 mm. `out`, `row`, `wait`: the author's stages hold.

## Which printed detail is the weakest?
Stress across the layers at the highest load that the motor can give:

| Detail | N/mm2 |
|---|---|
| tooth of the puller, one alone | 16.5 to 18 |
| stop flag of the puller, ladder on its stop | 15 |
| upper ledge where a plate lands, lip above it | 5 |
| rib of the right rail behind the lip of the drive | 5 |
| ear of the anchor | 4 |
| tongue of the strip, hanging free | 3 |
| all else (stop block, middle ledge, front bar) | below 2 |

Against 13 to 43 for printed PETG (the older report's data sheets) the teeth are still first, and the flag second. Teeth of the small wheel carry about 30 N/mm2 when the motor slips, but along the layers (45 to 50). Bending of the hook rib, tabs, pawl, posts and feet runs along the layers. **Creep:** nothing carries more than about 1 N/mm2 for hours: finished plates on ledges, the motor on its bracket (2.8 N), the printer on the pads. The rungs hang through by their own weight; 1.4 mm of air are there for that. The tray of a switch whose lever stays pressed carries less than 1 N.

## From the files to the machine: looked at and good
- **Files:** 39, all closed bodies, all on a flat face, weight inside the foot; nothing floats. The puller begins as three islands (two arms and the bar) that grow together after 2.2 mm: prints. 61 pieces and about 2050 g add up.
- **Screws:** 129, numbers as in the BOM (43, 4, 78, 2, 2). I measured the plastic around every thread: 3.0 mm in the motor, 3.3 the pawl's axle, 3.6 the inner feet, 4 to 7 all others. No screw needs another length.
- **BUILD 1 to 4** with only the listed parts: every name exists, 480 g for the early test is right (483), 102 mm for the books is right, joint plates and ties are enough.
- **Motor:** 3 mm of thread, 23 mm of air below it; a motor of 48 mm would fit as well. The pinion's hole takes a 5 mm shaft with a flat of 4.5.
- **Loading marks:** right for the drawn size. If only the outermost blank stands at its marks, the two others are pushed to 677 and 371, or to 685 and 387 when the strips slide over the rear tabs: both inside their marks.
- **TEST_PLAN 2, 2b, 3:** the numbers follow from the drawing (56, 7, 318, 324; gap 2.6; one blank less each time). Step 3 can now be done as written.

## Only a measurement can tell
- Length of the lip, first of all (findings 1 and 4).
- How the plate really jumps with a high print at the rear: watch both front corners against the posts in TEST_PLAN 5, 7 and 9.
- Everything on the older lists: magnets, landing, silicone, strength of the printed teeth.

## Too complicated?
No. Nothing to add but a slope, nothing to leave out.

## Verdict
- **(a) Measuring:** yes, after the gear's cap is 3 mm shorter (finding 1). Otherwise a good printer may get a "no go".
- **(b) Buying and printing after a "go":** buying yes. **Printing: f701938 is not quite ready.** First the post's slope with new files for both front walls, the shorter cap, and `brace_2` moved or turned; then `build.py`, `check.py`, `match.py` and `jolt.py` once more. If they pass, I consider it ready to print. These are small changes of single parts, not of the design.
- **(c) Supervised tests:** yes after (b), in the order of TEST_PLAN. High towers at the very rear last.
- Running without a person in the room is not claimed, and not released here.

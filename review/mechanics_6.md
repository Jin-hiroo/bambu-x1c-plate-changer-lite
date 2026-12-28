# Independent review: mechanics and simulation, round 6

Reviewed: commit c18321d.

Own work in a temporary copy (`Temp/x1clite-review-mech6`: `chir.py`, `right.py`, `paths.py`, `count.py`, `view.py`, `sim/tooth.py`, `sim/table.py`, `sim/err.py`, `sim/st.py`, and `cadwide/` with the two repairs tried). No printer or board was contacted; one general web search about the strength of PETG, without anything about this project. Everything is CALCULATED or SIMULATED, nothing is measured. I made my own pass over drawings, simulation, BUILD, MEASURE, BOM, TEST_PLAN and OPERATION before I opened the older reports; HISTORY and DECISIONS I had read, as the brief asks.

**1 MUST, 2 SHOULD, 2 COULD.** The MUST is two lines in the print list: the right pawl and its block are never printed. No earlier round compared the print list with the assembly for left and right. Path of the plate, order of assembly, screws, heights and prices hold.

## MUST

**1. The right pawl and the right pawl block are not in the print list. The left ones, printed twice, do not fit on the right side**
`cad/parts.py:397` (`'pawl':(pawl,2,...)`, `'pawl_block':(pawl_block,2,...)`), `cad/out/print_list.md`, `cad/out/stl/`, BUILD 1 and 2.5
- The assembly uses the **mirror image** on the right (`cad/check.py`, `mir(P.pawl_block())`), so the drawing check is clear. `build.py` writes only the left part and says "2". There is one `pawl_block.stl` and one `pawl.stl`.
- Neither part can be turned into its mirror image. I compared all 24 ways of turning: at least 714 mm3 of 5230 differ for the block, 214 of 2067 for the pawl.
- The screw holes of the block are at y -26 / z -9 and y -15.5 / z 4. The left block, turned round to the right side, has them at y -10.2 and -20.7. **Both screws would have to go through solid plastic** (34.9 mm3 each). The clear hole and the thread for the pawl's axle are exchanged as well.
- The person meets this in BUILD 2.5, after the walls are printed. The early trial in BUILD 1 (one pawl with one block) passes, because it is the left pair. Without the right pawl the machine does not work.
- Somebody who mirrors only the block, because only that visibly does not fit, gets a right pawl whose large slope (2.7 mm down, "the sheet slides over its inner edge") looks outward; on the inside there is only a drop of 0.8 mm. I have not simulated what the sheet does there.
- **Smallest repair**, tried in my copy, both new files build without support:
  `'pawl':(pawl,1,[('x',90)],f),'pawl_right':(lambda:mir(pawl()),1,[('x',90)],f),'pawl_block':(pawl_block,1,L,f),'pawl_block_right':(lambda:mir(pawl_block()),1,R,f)`
  Then `build.py`, and the names in BUILD 1 and 2.5: "the right ones have their own files". 9 g of plastic, no cost.
- A check that finds this for ever: for each right part of the assembly, look whether a printed file can be turned into it.
- All other parts that are used on both sides are fine: joint plate, tie, foot, foot pad and rung are their own mirror images; the plain walls too, to 0.6 mm3; the three holders at the left and the two at the top are used on one side only.
- Checked by: `chir.py`, `right.py`, list of files.

## SHOULD

**2. One tooth of the puller carries nearly the whole pull, at its tip and across the layers. When the motor slips, it is the tooth that may break**
`cad/parts.py:276` (`TEETH`), `docs/DESIGN.md:62` ("slips at about 85 N ... without breaking anything"), `docs/DECISIONS.md:27`, BUILD 6.9
- Each tooth is a post of 10 x 4 mm at its foot and stands 13 mm high. The puller is printed flat, so the pull bends the tooth **across the layers**.
- In `plant.py` teeth are perfectly strong, and nobody looked at how the load is shared. I read the contact forces: the right tooth is on the driven side, the left one hangs on the ladder's spring, so the right one takes almost everything. With a plate tilted by 23 degrees it touches the rib with its **tip**.

| Case (author's own) | On one tooth | Moment at its foot | Bending there |
|---|---|---|---|
| `plain`, 250 g | 12 N, 5 mm up | 67 Nmm | 3 N/mm2 |
| `block`, 600 g (only the first 60 mm of the way) | 25 N, 6 mm up | 144 Nmm | 5 N/mm2 |
| `tower_rear`, 400 g, 150 mm high, **allowed** | 53 N, 13 mm up, and 19 N upward | 715 + 95 Nmm | **30 N/mm2** |
| motor slips at 80 N (`magnet_double`) | 78 N, 13 mm up | 1043 Nmm | **39 N/mm2** |
| the same at 90 N, the top of what BUILD allows | about 88 N | 1170 Nmm | 44 N/mm2 |

- Data sheets give printed PETG 13 to 43 N/mm2 across the layers in tension, and 41 to 55 in bending where that is stated at all ([PolyLite](https://polymaker.com/wp-content/uploads/lana-downloads/PolyLite_PETG_TDS_EN_V5.4.pdf), [PolyMax](https://polymaker.com/wp-content/uploads/TDS_Polymaker_PolyMax-PETG_V5.5_2026-01-06_EN.pdf); read in search results, not in the files). The corner at the tooth's foot is sharp and on the pulled side, the layers there are two islands of 40 mm2, and the load comes back with every such print. So there is no reserve left.
- I also let the puller twist (3 Nm/rad for each tooth, by hand from its 14 x 4.4 mm bar): the load is shared no better (52 N), and the twist is only 0.6 degrees. That part is no problem.
- What it costs: the tooth breaks, the other one gets everything, the plate stays half on the bed, the queue stops at "out". No danger for hands, but the ladder has to come out, and the part takes hours to print. BUILD 6.9 can do it before the first plate: "hook the luggage scale to the puller", and the first thing that a hook finds is a tooth.
- **Smallest repair:** `TEETH=(66.0,90.0),(168.0,192.0)`, 24 mm wide instead of 10. The rib reaches from 62 to 196, so both still meet it. That gives 13 N/mm2 with the tower and 16 when the motor slips. In my copy all 13 stages of `check.py` are clear, the puller builds without support (47 g instead of 38), and the simulation of a tower and of a whole ordinary change gives the same as before. Say in BUILD 6.9 and TEST_PLAN 2: "cord around the cross bar beside the right rail, never at a tooth". **Do it before the puller is printed.**
- Not a MUST: ordinary prints stay far below, and nothing falls when it breaks.
- Checked by: `sim/tooth.py`, hand calculation (section 26.7 mm3).

**3. The first pair of loading marks cannot be compared with the strip once finished plates stand above it**
BUILD 2.2, `docs/OPERATION.md:6` and `:53`, `cad/params.py:83`
- Refilling to the marks is what keeps a blank out of the bed's way since round 7. The marks for blank 1 are at 358 to 406 mm on the outside of the right row. There stands the wall of the drive. It has no window except the hole behind the gear, which gear and shaft cover. The strip runs behind 5 mm of plastic.
- From above it can be seen past the upper ledges only as long as no finished plate stands there. The first finished plate covers y -358 to -52, the second one -656 to -350. **With two of them the strip of blank 1 is hidden from above, wherever it stands within its marks** (`view.py`, pictures from standing height, from below and from the outer end).
- Refilling is done with finished plates above, during a print. "Look along the wall once more: every strip between its marks" cannot be done then for blank 1.
- **When blanks go in as a row** and the outermost one stands at its marks, all is well: the ones in front are pushed to 677 and 371, or already stand there. The danger is one blank, or two, for an empty lower level: pushed in by feel, and more than 50 mm too far is the case that round 5 calculated with more than 1000 N.
- **Smallest repair**, text only: "Fill the lower level **up to the outermost place**, then only the last blank has to stand at its marks, and that one you can see. If you have fewer clean plates, take the finished ones off the upper level first and look from above." A better mark costs one sentence more: for a single blank, measure with a ruler from the track's outer end to the strip (585 to 633 mm for blank 1, 270 to 318 for blank 2, the track ends at 991).
- Checked by: positions from `params.py`, pictures.

## COULD

**4. TEST_PLAN 3 asks for something that cannot be seen with the command it gives**
`docs/TEST_PLAN.md:14`
- "Each blank arrives and presses `left` and `right` (`switches 60` in between shows it)". The order `ladder in out in park --alone` runs in one go, and there is no "in between". When it ends, the ladder is parked.
- On the table there is no bed to carry the blank. The puller holds it until the ladder has gone back about 30 mm; then it tips, its rear edge drops 95 mm onto the table, and both switches open (`sim/table.py`: pressed at -30, open at -40). A person sees two open switches and takes a good machine for a bad one. The text only says that the blank "has come off".
- Smallest repair: `ladder in out in --alone`, then `switches 5` (both pressed), a hand under the rear of the blank, `ladder park --alone`, take the blank away.

**5. "8.0 mm stand out on each side" is right for a plate of 258 mm; the plates of the BOM are 257**
`docs/BUILD.md` 5.3, `docs/BOM.md`, `cad/parts.py` `ref_plate`
- The strip is 274 mm long. With a body of 257 mm it stands out by 8.5 mm. Somebody who trusts the caliper on one side is 0.5 mm off the middle, of 1.0 mm of play to each wall. MEASURE A 7 does not ask for the width of the body.
- Smallest repair: "the same on both sides (about 8 mm)".

## Are the older findings closed?
| Finding | Now |
|---|---|
| Rounds 1 and 2: screws, bracket, foot stops, braces, rib and lip, order of the drive | **closed.** 129 screws, 43 / 4 / 78 / 2 / 2 as in the BOM. Two ways that `check.py` does not move are clear: the whole ladder slid in from the outer end (with and without switches), and the drive unit drawn out sideways with the ladder in place |
| Round 3: ridge, loose ladder, ribs | **closed**, 1.4 mm of air under rungs and braces |
| Round 4: front bar, `full`, sag test, foot's direction | **closed.** Sag by my own formula 11.8 mm for 285 g |
| Round 5, 1: "as far in as they go" | **closed as a sentence** in OPERATION and TEST_PLAN; the look that it relies on is not always possible (finding 3) |
| Round 5, 2: weight test | **closed**, at the table's edge with the clamp around the table top; tabs and rib fit beside a batten of 20 mm |
| Round 5, 3 to 5: grip, silicone, gauge of the lip | **closed** |
| Astra 1: inner stop | **closed.** 3.1 mm beyond the place, then 4.4 mm to the bed; limits 2.0 to 3.2 in TEST_PLAN 2b agree with the stage "peel" |
| Astra 5, 6, 7, 10, 11, 12 | **closed** for the mechanics; 7 (marks) see finding 3 |

## Each hand-over with one error
Whole change in the contact model, plate in 5 pieces, one blank:

| Error | Pull | New plate lands (x, y, turned) |
|---|---|---|
| first plate, or the track, 1.5 mm to the side | 18 N | -0.60, -0.86, -0.09 degrees |
| first plate hard against the stops | 18 N | -0.42, -0.85, -0.07 |
| first plate 2.0 mm too far in front | 18 N | -0.65, -0.86, -0.08 |
| first plate turned by 0.6 degrees | 18 N | -0.48, -0.87, -0.09 |

No single one ends it. The walls that open by 3.5 mm bring the plate back into its lane. The smallest margins that I found are the 1.0 mm beside each ear, the 1.2 mm between tooth and rib for a plate that lies on the stops, and the 0.7 mm that TEST_PLAN 6 keeps from the stops; each has a test that looks at it. Blanks turned, shifted, bed 1.5 mm too high or low: the author's set covers them, not repeated.

## Good enough, looked at
- **MEASURE:** the limits follow from `params.py`: 122 mm for the battens, 20 mm above the stack (tabs 16.1), 13 to 35 mm in front, 55 mm inward (the rib begins at 62), tape 0.5 to 0.7 in a pocket of 0.5 plus 0.1, `Z_LOW`, `DOOR_TOP`. Row 13 needs the 4 mm of the pads as well; it says so in its own line.
- **BUILD 3.4:** drawn 0.75 mm with 10 N (says 0.8); 12.8 without the braces (says 16). The limit of 1.5 tells them apart. **3.5, 4.5, 4.6, 6.4, 7:** can be done in this order.
- **Printing without support:** `build.py` finds nothing in the air, and I agree for the parts that I looked at. Layers run the right way in strip, hook rib, pawl, walls, front bar and rack. The puller's teeth are the exception (finding 2); the stop flag carries about 12 N/mm2.
- **BOM:** the sum is right (95.23), the numbers of parts agree with the drawing, 3 oz of silicone are plenty, 480 g for the early test agree with my 475.
- **Simulation:** a rigid puller hides nothing but the strength of the teeth.

## Only a measurement can tell
- How strong the printed teeth are: pull one to breaking on a trial piece; it should hold 150 N at the tip if it is made wider.
- Everything on the older lists: sizes, magnets, landing, silicone.

## Too complicated?
No. I would not add or remove a part.

## Verdict
- **(a) Measuring:** nothing stands in the way. The strip is right.
- **(b) Buying and printing after a "go":** buying yes. **Printing: not yet ready as delivered.** Add the two right-hand files (finding 1) and widen the teeth (finding 2), run `build.py` and `check.py`; both are a few minutes of work and are tried here. After that I consider it ready to print.
- **(c) Supervised tests:** yes after (b). Correct the sentences of findings 3 and 4 before TEST_PLAN 3.
- Running without a person in the room is not claimed, and not released here.

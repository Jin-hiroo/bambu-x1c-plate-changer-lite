# Independent system review | 89225f5

**5 MUST, 7 SHOULD, 0 COULD. Print the measuring strip only.** The one-motor scheme is worth prototyping. I would hold the production print run. A single switch fault can put the teeth in the path of a descending plate. A correct answer from a person can still be followed by a start on a missing plate.

I read the brief first and made an independent pass before reading the history and prior reviews. I used a temporary archive of this commit, the queue test world, selected CAD solids, and the saved simulation results. No hardware, external service, live camera, or long sets. I ran 9 selected change tests and 7 start tests, all passed. The extra probes below are separate. Dimensions in mm, forces in N. Overlap is interference of the commanded solids. It cannot predict which part will give way.

## MUST

### 1. A single failed inner switch defeats the safe travel envelope
`control/x1cqueue/change.py:34-35,132-139,167-174`, `firmware/changer/logic.h:13-16,43-47,65`, `control/tests/world.py:66-71,85`, `cad/parts.py:273-282`

- In a fresh `kit.make(...,0)`, set `w.hook` to latch `w.force['in']=True` when `w.x<=12`. Call `kit.change(w,q)`. Travel was 47.7 instead of 56, inside the allowed 15. The queue sent **hang**, grip and **peel**. The first halt came at the end of peel. The world has no tooth geometry here.
- I intersected the actual puller, translated by (0,-8.2734,-0.4), with the strip at (0,-0.8,34.9) during hang. **375 cubic mm** of overlap before the strip even reaches the pawls. With the first plate against its stops, just 1.5 short gives 0.80 cubic mm at z 41.9. Correct travel gave zero. A free ladder might yield. That is a collision, with the bed supplying the force.
- Conversely, hold `in` open. The board counted 66 before stopping. The world clamps travel at zero. From nominal park the 10 extra put the puller 2.5 inside the bed footprint. Against the checker's rectangular bed extended 60 down from Z175, overlap was **952 cubic mm**. Check the actual front profile.
- Fit a positive inner travel stop before the bed envelope. For hook require a calibrated narrow arrival window referenced to departure from park, including manual parking at either edge. Reject early arrivals before hang. Verify tooth clearance across adjustments and add both faults to the geometry tests. Also check actual release of `in` on grip if the lever allows it. Suppressing only grip's physical motion still let my replay complete. Pulses alone cannot establish grip.

### 2. Recovery can put hands into a running printer
`docs/OPERATION.md:26,50-59`, `control/x1cqueue/runner.py:123-131,313,318-329`, `control/x1cqueue/__main__.py:10-11,111-115`

- In a two-job run with `careful(w)`, called `q.refuse()` on the first RUNNING report. The queue stopped with job one marked printing. Ten seconds later the printer was still RUNNING. The prescribed `run --clean` was refused. A bed command already accepted can likewise outlive a queue error. The CLI help mentions this, the universal recovery recipe says nothing moves and directs manual removal.
- Before touching anything distinguish a stopped queue from a stopped machine. Confirm the printer itself is idle, no pending movement, and parts cool enough. For an active print, keep clear, let it finish or cancel at the printer and verify the stop. Reconcile the active job with plain `run` or explicitly abandon it only once safe. Then use the mechanical recovery steps. Show this warning on stop, including lost communication.

### 3. One change after a truthful answer can start a print on the wrong surface
`control/x1cqueue/runner.py:166-200,210-213,276-301`, `control/tests/test_start.py:35-51`, `docs/VERIFICATION.md:53-54`

- Reproducible with two jobs, three blanks, `w.person=careful(w)`, then `kit.inject(w,q,'look',lambda: setattr(w,'bed',None),5,n=3)` and `r.run()`. Plate removed by a second user during the ten-second warning. Result from `kit.plates(w)` was **['clean','None']**, queue empty. Repeating with 'dirty' or 'crooked' started on each. No false answer, switch failure or printer message needed. At Z100 the plate touches no track switch.
- Separately set `w.litter=True` five seconds into look 2, after a correct bare answer. The world logged a blank going onto a bed that was no longer bare. This also covers material falling after inspection. The existing frozen-board test adds a detectable board fault to the disappearance.
- Give the warning before the final inspection, require continuous exclusive supervision through feed and start, and invalidate permission on access or scene change. For unattended use require an independent interlock or observation capable of detecting that change before motion. Reducing the timeout alone cannot meet R6. The local stock profile homes and wipes before the suspected marker check (`research/market.md:142-148`).

### 4. A second motion command during feed beats even a changing marker
`control/x1cqueue/change.py:132-139,179-187`, `control/x1cqueue/printer.py:115-119,138-171`, `review/HISTORY.md:19`

- Inject one other client's absolute Z175 F600, M400 and marker 17 at `feed` +1 s in `kit.change`. The world logged 175 simultaneous bed/ladder ticks and 341 blank-against-bed ticks at Z175 alone. It halted only at **lay**. Replaying the saved show command once at the same instant had the same outcome. The replay tests application behavior, not the likelihood of reordering on an ordered transport.
- This goes beyond the accepted unchanged-screen-marker case. The command came **after** the last check. The bed can rise into the blank under its own drive. Ladder slip does not limit that force. Reasserting Z before travel in step mode cannot prevent it either.
- Reserve control of the printer for one operator and client for the entire cycle. Monitor for state changes during travel and stop immediately on evidence of interference. For single-fault protection require mutual exclusion at the machine or a physical interlock preventing bed rise while feeding. A polling check alone leaves a race.

### 5. The specified silicone fill leaves the entire bond short of the steel
`docs/BUILD.md:53-63`, `cad/parts.py:285-297`, `sim/glue.py:8-20`, `research/plate.png`

- The prior repair correctly leaves 0.1 air over the rim, but still specifies filling level with it. With both tops flush, steel underside is 0, rim -0.1, floor -0.6. On ideal flat parts **nothing presses the level fill into the steel**. A 160 x 5 pocket has 400 cubic mm to the rim and needs 480 to the steel, even if the holes were prefilled. The 13 straight holes, diameter 3.6 and depth 3.75 below the floor, take another 496 cubic mm. A flush straight plug has no retaining head.
- The reference outline also shows two openings around x 224 to 249 across part of this bond. The CAD sheet fills them in. Mask or exclude them to prevent squeeze-through. The thermal calculation favors silicone, but assumes a continuous bonded width. The horizontal 100 N test bears on the table. A suspended 285 g blank alone puts roughly 370 N mm about the lip.
- Specify a proud continuous bead, wet both mating surfaces, fixture flush, verify squeeze and actual contact on a sacrificial sample, and keep bleed clear of the print face. Use a mechanical key if relying on rivets. Prove one cured assembly under the actual cantilever load and through warm cycles as well as the supported pull before making all strips.

## SHOULD

### 6. The tilted waiting-blank check omits the one bar that touches
`cad/check.py:161-167`, `cad/parts.py:23,59,256-260`, `docs/BUILD.md:40`, `docs/TEST_PLAN.md:19`

- Reinstated the puller for one sample of the existing 1.1 degree tilt, blank 1 at x 1, y -315.8, ladder 291 out. With the check's z 4.4 and drop 0.75 the overlap was **1,440 cubic mm**. Even with z 4.35 and normal drop 0.4 it was 173. With a flat strip the nominal gap is 5.8 - 0.4 - 5.0 = **0.4**, so a 0.5 card need not pass a perfect assembly.
- The puller deliberately holds a blank down. Contact may just level it. Test for drag by marking all waiting strips and cycling the loose ladder under load. Check that no blank follows it or misses a foot. Model that contact separately from forbidden interference. Keep the clearance gauge for the other bars.
- Do not force TEST_PLAN 8's 5 mm card under a captive ear. At a normal waiting position the overhead ledge starts at 5.6 above a 5.0 strip. Simulate one missing front signal on the bench instead, and use a physically possible offset for a supervised skew test.

### 7. The cheaper two-place option needs its own loading marks and upgrade list
`docs/BOM.md:28-39`, `docs/OPERATION.md:6,46`, `cad/parts.py:84-85,179-186,204-213`

- Evaluated the generators for 2 through 7 places. For 3 the ledge ends 991 out and the outer foot reaches 994.8. For 2 it ends **744** out and the foot reaches only **679.8**. Applying the outer-end rule puts the last strip at 736 to 743, at least 56.2 beyond capture. The nominal last strip is at 670.8. There are only two braces. The blanket instructions for three places cannot be used.
- Two to three also changes the first rail joint from 206.05 to 250.8 and changes both brace patterns. The promise to reuse everything works from three upward. Mark every strip location from the printer datum, print it with the parts list, and state what the shorter build must replace. Qualify that option before recommending it to save $4.

### 8. The old pictures do not form a reference or prove freshness
`control/x1cqueue/eyes.py:12-24,39-50`, `control/x1cqueue/runner.py:151-160,182-199`, `docs/TEST_PLAN.md:23-26`

- With a mock camera returning distinct byte labels C1,C2,B1,B2,C1,C2 and a mock witness correct for each image, the second C2 passed after B2 even when the new sheet was crooked. The run printed on it. This illustrates stale input **plus** an unsafe scene. A camera failure alone did not create the skew. The check compares only the immediately preceding accepted picture and this pair's first picture. The clock test measures one request. Only one image goes to the model. Plain `photo` overwrites the previous reference.
- Save named references by height, lighting and plate type. Send matching references and a current overview plus close views of both rear stops, front edge, output, and access area. Require visible registration marks and a fresh scene challenge. Test replay and delayed streams, one raised rear corner, a 1 mm error, aligned double sheets, low-contrast scraps, and output missing its part. Fail to a person if occluded. Do not assume one oblique view can establish sub-mm seating.
- The camera prompt discounts the track and omits the human check for hands. I could flag visible faults, but could not certify invisible edges, hidden layers or a clear work area. Keep the human veto. The explicit negative stop and uncertain-answer handoff are useful.

### 9. The saved results do not establish the latest full-row repair
`sim/plant.py:33,58,67-70,148-158`, `sim/swap.py:21,43`, `sim/swap.txt:40`, `sim/cosim.py:46,58-63`, `docs/VERIFICATION.md:11-15`

- Compared the 39 case keys with the saved 80 N report. **38**, missing exactly `three_changes`. A preloaded row does not exercise successive accumulation. The CAD stop is now at -6, the contact model still uses -1.4. The model omits the tongue and uses a rigid joint. Also `EXPECT['magnet_double']=''` accepts any result string without BAD, including success or the wrong halt.
- Sync the stop, require the actual blocked-out reason and verify the final full transition after three successive changes. Until then label the saved results by version. The new -948 switch location is consistent with 298 pitch at three places. The front bar now has 4 mm nominal margin against the 2 mm sag limit at its center.

### 10. The door gate assumes the default track height
`docs/MEASURE.md:26,41-44,74-79`, `cad/params.py:32-37,75-82`, `docs/TEST_PLAN.md:16`

- Ran params with BED_250 72 and Z_LOW 240. No height rejection. Upper ledges are 134.15, printing surface 139.15 above table. With 160 of print and the stated 10 jump the envelope is **309.15**, yet an opening of 300 passes. Even at default height the nominal peak is 297.15. This is an envelope calculation, not a measured jump at the door.
- Use the actual padded opening and computed upper ledge plus strip thickness, jump and reserve to cap height. A 1 mm longer replacement from strip to rear tab also consumes the entire nominal 0.8 rear gap. Gauge every purchased sheet before gluing and enforce both limits on **each** landing, including the largest offset actually accepted in D. A mean and a 1 mm spread can pass while one landing exceeds it.

### 11. The early drive test leaves the axle captive
`docs/BUILD.md:46-50`, `cad/parts.py:312-314,328-330`

- Step 4.3 fits the cap. Step 4.6 removes only the four bracket screws and pulls sideways. The axle still enters the cap from z 18 to 27.2. I shifted its CAD solid 2 outward and measured **112 cubic mm** of overlap with the cap. Remove the two cap screws and lift the cap clear first. Refit after installing the drive. This part of the previous assembly repair remains incomplete.

### 12. Two small changes make the pre-purchase trials reproducible
`docs/MEASURE.md:49,54,57,65,75-77`, `control/x1cqueue/__main__.py:40,154`, `control/x1cqueue/runner.py:233-242`

- Loaded the proposed empty folder setting through the CLI config reader. It disappears and defaults to cache again. Use `"folder": "/"` for the root, which I verified with the printer constructor offline. Otherwise a 553 can produce a false no-go.
- B7 explicitly clears the old print. Repeat that instruction before every D trial, including after C4. Two consecutive trials using the start stub from `test_cli.py:90` produced clean then dirty with zero questions. Require an empty sheet, clips and spacers removed, and check actual flushness. Nominal 1 mm tape in a 0.6 gap leaves the strip 0.4 lower unless compressed. D tests acceptance at a hand-set position, not repeatable magnetic landing.

## What is good enough and what remains

- The ladder avoids dragging a fork under the magnetic sheet. Keep the braces, rack restraint, positive out/exit evidence, two front switches, independent bare and clean checks, and no automatic retries. The saved ordinary pull of 16.8 and feed of 18.8 leave useful margin at 80. Rear towers reached the limit. At 55 the saved random trials blocked 18 of 40 rear towers. Apply the stricter of measured peel and motor restrictions. The bed-driven peel has no equivalent 85 N limiter.
- I checked the stock profile, marker sequence, clear and show heights, parked-bed guard, screw enumeration, print list and local reference sections. The broad 258 x 276 outline agrees. The frame section is a proxy. No live manufacturer or seller verification. The printed envelope fits on paper. With 61 pieces and 129 screws the main simplification I would make is a generated, place-specific setup sheet and marked loading positions.
- BOM lines 9-18 sum to **$95.23**, leaving $4.77 with the existing UNO, $2.77 if the adapter is extra. Screw counts at 8/10/12/16/20 are 43/4/78/2/2. Verify pack quantities and include a suitable two-wire 12 V link between the adapter and shield terminals. The listed extension wire is allocated to switches. Tax, uncertain shipping, assumed tools, household supplies, host and optional camera costs are disclosed. The Japan entries total 16,061 yen, about $103.62 including tax at the stated rate. The delivered cap is unproven.
- **Measure on the machine** the full bed and frame sweep, rear and overhead clearances, actual switch release and slip, warm strip bow and adhesion, sag and landing of each plate, marker behavior and camera coverage. These cannot be certified from the drawings.

## Verdict

1. **Measuring** Yes to the size checks and one measuring strip. Apply 10 and 12 before accepting a go. Supervise every move and trial.
2. **Buying and printing after a go** Hold the full order and production run. Resolve the inner stop, joint and chosen capacity first, then verify the delivered basket and print the small fit samples.
3. **Supervised tests** Isolated bench work after correcting the assembly and loading instructions. No powered printer exchanges until the travel and recovery hazards are closed and exclusive control is established.
4. **Unattended with the camera witness** No. A truthful look can expire before action, a stale frame can pass, and a second move can defeat the sequence. Twenty successful jobs do not establish single-fault protection.

# Independent system review, 672ddbd

**2 MUST, 5 SHOULD, 1 COULD.** Keep the one-motor layout. I would print a measuring sample, then hold the full run until the mounting distance and the handling of an unresolved start are settled.

I read the brief first. I used a temporary archive of the commit, the test world, selected drawing solids and exported files, and the saved simulation and collision reports. I ran test_change (140), test_start (72) and test_numbers (3) separately. All 215 passed. The probes below are additional. No hardware, outside services, live camera, installs or long runs. Lengths are mm, forces N. CAD overlap shows a commanded collision, not which part will yield.

## MUST

### 1. Set the track distance from the printer before the first powered hook

`cad/parts.py:125-126,131,173-178,277-287`, `cad/check.py:173-175,206-212`, `docs/BUILD.md:101-105`, `docs/TEST_PLAN.md:12,16-18`

- BUILD sets the track left to right and marks wherever it stands lengthwise. The anchor slots run from -8 to +4 about each nominal screw location. Center the screws in those slots and the whole track is 2 mm too far out. Both ear gaps, the measured reach and the gap at the ladder stop can be right. Step 4 with the ladder parked still lands the strip on the pawls. The landing adjustment of step 6 comes too late.
- I moved the M3 shafts in the anchor drawing and intersected the strip and puller meshes from parts.py. With the first plate against its rear stops, the ladder at its drawn position on the ledge and the track 2 mm out, both screws clear but the descending rib overlaps the teeth by **16.15 cubic mm** at local z 41.4. At 3 mm out it is **82.81** at z 40.4. First pawl contact is down at 31.35. This puts the bed drive onto the tooth tips before the intended supports. A yielding ladder might save it.
- Even at perfect track alignment the first plate has only 1.2 mm nominal clearance. The solid stop is at 3.00 mm. The reported 3.1 is the first sampled penetration. A permitted 3.2 gap puts the ladder 0.2 out. Another 1.2 out gives 0.99 cubic mm interference at z 42.1. The check assumes 0.1 out and samples z every 1.5.
- With the ladder parked, align both post ends (y zero) to the front of the plate body against its stops. Check the distance from each post end to the strip's outer face (40 nominal, LIP_OUT + 30). Tighten and mark both sides. Before hang, verify actual tooth clearance at both teeth with a gauge or side template. Require more clearance than the accepted reach error plus measurement and play, narrowing the reach and setup windows as needed. Repeat after any adjustment. Add these combined limits to the CAD sweep, including a first plate at the stops. This may be fixable entirely by setup and limits.

### 2. A start that has not shown up yet can be declared over

`control/x1cqueue/runner.py:242-251,313-315,337,348`, `control/x1cqueue/__main__.py:155,198`, `control/x1cqueue/printer.py:183-192`, `docs/OPERATION.md:57-69`

- As in test_start.py:25-29, I used the world delay list to defer execution of one accepted start. World.start logged the order, with immediate execution suppressed. The delayed callback set job and t0. One job, careful witness, 310 s delay, otherwise normal IDLE reports. After 241 s the queue marked it failed, losing its active flag. The stop text said no job was running and to wait a minute. After 61 more seconds the simulated status was still idle. Taking the plate out then gave RUNNING on None. Same result with trial. I modeled printer delay. Its real upper bound is unknown.
- A shorter replay needs no four-minute timeout. With the trial stub of test_cli.py:90, delay the start 78 s, send no at world time 6. Trial has no active record even then. It gives the same one-minute advice, still IDLE at 67.2, then reaches RUNNING without the plate. This is ordinary recovery after a stop, distinct from someone ignoring the warning after clean.
- Persist an unresolved start before sending, including trial. Keep it across timeout, stop and restart. While unresolved, warn hands off and bar new work and manual moves. Clear on positive refusal, confirmed completion or cancellation of this job, or deliberate recovery after isolation and checking the printer. Time alone cannot cancel an order. Add both delayed cases to the tests.

## SHOULD

### 3. Use measured heights for the checks before first contact

`docs/MEASURE.md:27,31,44,65-66`, `docs/BUILD.md:14,104`, `docs/TEST_PLAN.md:22`, `cad/params.py:37-41,81-89`, `gcode/end_x1c_lite.gcode:41-51`

- I ran params with Z_LOW 240, a size that passed spread.md. At bed 150 the bed surface is only 64.35 above the lower ledges. The posts are 64.50. The instruction to check from 5 mm above them is already too late. At Z_LOW 230 params gives no rejection, yet the C2 inspection at 175 is already beyond the nominal 173.5 pawl level. A 150 mm tower also fails the modified end code here, since 150 + 10 is not below 158. With 240 the advertised 160 fails the same test at 168. The file guard should keep refusing these.
- Print the setup positions with the heights. Inspect at clear minus 25, then clear. Set the early rail support from the actual lower ledge plus the rung offset. Cap the promised height strictly below file minus 10 and apply it to step 9. Apply the pull and motor restrictions to the rear tower too (MEASURE:74-76, BUILD:96). Include row 13 in the pad correction at line 27, or the door can get a false no-go.

### 4. Do not let the grip expire before the peel

`firmware/changer/logic.h:12,59`, `control/x1cqueue/runner.py:29,178-184,355-358`, `control/x1cqueue/printer.py:150-155`, `control/x1cqueue/change.py:178-180`

- In the test world during peel I made fresh() take 20 s each time, first twice raising Away and then returning the unchanged status. Even with immediate answers and ordinary exchange, at G1 Z245 the grip was 62.832 s old and motor was false. The change passed. In step mode the special prompt says half a minute but the generic one allows a minute. With no network delay a 52 s answer was accepted and the grip was 63.832 s old. The world cannot model the jump. Separately, sim/jolt.txt reports 2 losses in 40 stiff cases with drive off. I did not reproduce damage.
- Ask once for grip and peel together. Check the motor and remaining hold at the last guard before sending peel, allowing for delivery and 9 s of travel. Stop on an expired grip. Keep the board timeout. Test slow status and a slow answer.

### 5. Bring the outermost loading mark in a little

`cad/params.py:86`, `cad/parts.py:183-190,254-259`, `cad/check.py:230-235`, `docs/TEST_PLAN.md:14`

- For three places params prints 983 to 991. At 991 and 324 travel the last foot's face clears the strip by 3.8 when down. It has to swing down first. I rotated the actual last foot about its pin from 55 to 0 degrees in 1 degree steps with the rail down 0.4, strip underside on the ledge. At 30 degrees it overlaps the strip by 1.60 cubic mm. At travel 323.5 the worst is 4.78. At 324.5 it clears. A movable blank may shift to let it fall. Otherwise the last blank can be missed. The feet check omits the strip, and blanks_far uses 3 extra mm, not the outer mark.
- Reduce that 991 to about 988 and check the swing with the last strip at both marks, including a short out stroke. Test the outer limit on the bench. No change of parts is needed.

### 6. Show how the temporary joint is held for the pull test

`docs/MEASURE.md:62,65-70`, `cad/params.py:46`, `cad/parts.py:291-302`

- I traced the joint in section. At the default lip, the strip fills y -40 to -10, the overlap is -10 to -3, then the bed begins at 0. A clip from the front needs over 30 mm of reach just to start clamping the overlap. A 19 mm clip width does not establish this. From the rear the plate body is in the way. I could not locate two accessible clamping points on the drawing. A test of the tape slipping or stretching gives the wrong pull.
- Show the two clip footprints and required jaw reach, or specify and bench-test an alternative temporary clamp that reaches over the strip and clears the supports, bed and marker. Remove the restraints before printing. Gauge the joint both before and after each pull and discard a reading if the strip shifted. Cut tape to the actual pocket width, LIP_OUT minus 5 (4 at the accepted 9 mm lip).

### 7. Keep masking tape off the bond

`docs/BUILD.md:57-65`, `cad/params.py:15-20`, `cad/parts.py:289-298`

- BUILD says to mask the marker on both sides. On the drawn dimensions its x range is 72 to 118 and the silicone pocket is 87 to 220. Tape across that range on the underside covers up to 31 x 5 of 133 x 5, including the hole centers at 94, 106 and 118 on or within the mask. It would be trapped under the tongue. A plain steel coupon would miss this. The actual code position needs measuring.
- Mask the visible marker on the printing side only. Mark the pocket and rim on the underside and keep them clear of all tape. If the actual underside must be protected there, resolve that before bonding. Remove accessible masks and check flatness and marker visibility before heating.

## COULD

### 8. Reuse the bench supports and drop a hand operation

`docs/TEST_PLAN.md:3,14`, `docs/MEASURE.md:65`, `cad/params.py:36-38`

- Step 3 tells the tester to hold a blank while ordering park, despite the hands-out rule. The free rear starts near 100 mm above the table less sag, and can drop as the puller backs away. Put a broad padded rest under it after the feed has stopped, just below the hanging edge, away from the ladder. Step back, order park, then remove the plate. The books from C will do. This also lets one person watch the switches and the strip.

## Review 1, item by item

| Old | Status | What I checked |
|---|---|---|
| 1. Inner switch | Partly closed | Replayed the old latch at 12. Reach 41.5 against 50.5 stopped before hang. Held open, it blocked at the world stop. The grip release test passed. The positive stop leaves 4.5 to the nominal bed front. The combined setup limits still fail, see 1 above. |
| 2. Recovery | Partly closed | Refused at the first RUNNING report. The queue now said HANDS OFF and named the running printer. OPERATION:57-73 deals with active jobs and cooling. See 2 for the pending case. |
| 3. Look to action | Closed for supervised use | test_start:18-20 checks both plates at order time. The warning after the look is gone. I repeated removal at look 3 plus 5 s. The order was already out and the world logged clean then None at actual print time. See the accepted limits below. |
| 4. Other motion | Closed for supervised use | Sent Z175 F600, M400, marker 17 at feed plus 1 s. With the answer visible the ladder stopped at 301 out, bed still at 244.6. Without that answer it reached 126 out and the bed 175. Neither run started a print. |
| 5. Silicone | Partly closed | Checked the 133 x 5 pocket, 0.6 bond, 11 flared holes, proud bead, torn sample, clamped weight, 100 N and five warm cycles. The fill issue is fixed. See 7 on masking. |
| 6. Puller over blanks | Closed | BUILD:40 exempts the 0.4 gap from the 0.5 card. check.py:161-168 distinguishes contact and TEST_PLAN:14 marks the blanks for drag. Step 8 now disconnects a switch. |
| 7. Short option | Closed | BOM recommends three. I ran params and checked the 994 end and both sets of distances. The two-place upgrade claim is gone. See 5 for the outer tolerance on three. |
| 8. Camera | Closed for supervised use | Mock frames C1,C2,B1,B2,C1,C2 triggered repeat rejection and a human clean question. Checked the two image arguments and TEST_PLAN:25-28. The set lasts one process. New bytes alone cannot prove a current scene. |
| 9. Full row | Closed | Counted 39 distinct cases in each saved set including three consecutive changes. swap.py:21 checks full, plant.py uses -6, cosim requires blocked at out and the saved log says so. The rigid strip joint is still an assumption. |
| 10. Door and landing | Closed for the original error | With BED_250 72 and Z_LOW 240 I got upper ledges 134.2. A 300 opening now fails the raised-strip requirement of 326.65. BUILD:56 gauges length to 0.3 and TEST_PLAN:18 applies both landing limits individually. See 3 for other setup heights. |
| 11. Captive axle | Closed | Followed BUILD:46-51 against the axle and cap. The cap comes off first, clearing the upper end before sideways withdrawal. |
| 12. Trial instructions | Closed | Checked the nonempty slash through config and the printer folder expression. MEASURE:51,62,80-84 now give root, flushness, and clearing before every landing trial. The temporary fastening itself needs 6. |

## What is good enough

- I accept both deliberate limits in HISTORY for supervised trials with one operator and one client. Reserve the controls for the operator and keep hands off the plate through motion and startup. An echoed order can stop the ladder but cannot stop the bed. The nozzle may touch before the marker check, so keep the plate in place. A person has to watch the transfer and start even when the camera answers. I would not add a second motor or a power interlock at this price.
- Keep the braces, gear lip, 24 mm teeth, 38 mm posts, hold, two front switches, exit proof and separate bare and clean checks. At the nominal bed setting the plate underside at clear is 44.35 above the lower ledges, its rib bottom 26.60 against a tooth top of 25 before rail drop. The pawls then take the strip about 12 before hang. The 30 feed gap falls to 0.2 at the rear in the saved heavy-sheet case. The 1 mm lay offset relies on magnetic capture. Small errors here matter more than the ordinary 17 pull and 18 push against 80 available.
- Checked the local outline (258 body, 276 overall) and the four pawl files. Centered STL vertex sets for each pair matched under reflection, with no match by the 24 axis rotations. match.py checks handedness and counts using moments, a useful regression check. It does not prove identical surfaces or fit. The listed 250 maximum span fits on paper. Independent foot distances now drive the anchors.
- I counted 62 pieces and 129 screws (43/4/78/2/2 by increasing length). The longer track keeps the same drive and adds two 157.5 wall sections per side per place. Keep three as the base. The simplest version uses a person and skips the camera setup and tests 11 to 14 until camera use is wanted. Keep the option for integration.
- BOM lines 9-17 add to $95.23 with the existing UNO and tools. That leaves $4.77, or $2.77 with a separate adapter. Check pack counts, terminal adapter, shipping and actual total before buying. The delivered $100 ceiling has not been demonstrated.

**Only the machine can answer** the frame, door, head and cable clearances through the whole sweep, actual peel and jump, switch and motor repeatability, warm bond and sag, each plate's landing and marker acceptance, printer status after cancellation and loss of power, and camera coverage.

## Verdict

1. **Measuring:** Yes for dimensions and the measuring strip. Apply 2 before trial starts, use the measured heights in 3 and settle the temporary attachment in 6 before trusting the pull result.
2. **Buying and printing after a MEASURE go:** **Ready to print: no** for the full set as issued. First establish a fore-and-aft datum and prove the combined tooth clearance in 1. Resolve the pending-start recovery in 2 before accepting the powered trials. Verify the delivered basket. I see no reason yet to redraw the whole mechanism.
3. **Supervised tests in TEST_PLAN order:** Yes to isolated bench work with the revised outer mark and a supported blank. Hold powered printer exchanges until 1 and 2 are closed, the setup heights are correct, the bond area is clear, and the grip lasts through peel. Keep the staged tests and the human witness. No unattended release.

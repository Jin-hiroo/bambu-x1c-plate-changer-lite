# Independent system review, e7ff824

**4 MUST, 4 SHOULD, 1 COULD.** Two recovery failures, one setup problem and one extension clash. The base design is worth keeping.

I used an archive of this commit in the designated temporary directory. Tests ran one file at a time. 312 passed (start 77, CLI 53, change 143, numbers 3, board 36). I excluded the CLI two-process lock test. Additional probes below used the test world and selected drawing solids. I read the saved long runs. No printer, board, live camera, external service, installation or commit. Dimensions in mm.

## MUST

### 1. Keep hands off after a bed order whose end is unknown

`control/x1cqueue/printer.py:160-182,186-194`, `runner.py:398-411`, `docs/OPERATION.md:57-72`

- I delayed just the G1 batch of a manual bed 245 in the test world, letting the initial marker and every status through. I used the same late callback as for a start, with the printer accepting the order and queuing execution for 155 s later. No second client. At 91.44 s the wait for the marker failed. The follow-up message said the printer had no running job and to wait until things had been still for a minute. At 152.44 it still showed IDLE, Z118, marker 200. At 160.44 it still showed IDLE but the bed was passing Z166 toward 245. Recovery step 2 puts hands there. I injected this delay. The real X1C delay is unknown.
- Extend the unresolved-order rule to bed moves. Record the expected marker before sending, including manual moves. On timeout, interruption or lost status keep hands off, bar further motion across restart and require proof of completion or isolation at the plug before recovery. Do not let a later command reuse the marker as its own proof. Test the delayed batch and a restart.

### 2. An old failure can still clear a new start

`control/x1cqueue/runner.py:327-356,378-386`, `control/tests/test_start.py:43-59`

- I ran the existing late helper with a careful witness, previous state FAILED, delay 140 and mixed 137. The new name appeared 3 s after the order, with FAILED still showing. At world time 84.08 the queue marked the job failed, cleared pending and gave the one-minute advice. At 145.08 it still showed FAILED. I removed the plate then. The world logged the new job on None. The three-second mixed test passes, but the code assumes this interval is bounded. MEASURE never establishes that bound.
- I repeated it with the real Printer.feed and report for the watch, starting from a complete FAILED report with cancellation code 50348044. One partial message supplied only the new name, then only temperatures arrived. At failure the last explicit state was 64 s old. No second FAILED report was needed. report allows up to 300 s between full reports while partial ones arrive (printer.py:28-41,71-77).
- For a job never seen busy, a name with the previous terminal state alone cannot prove that this start has ended. Count only fresh reports of the name and state together. Keep the start unresolved unless the printer gives distinct evidence for this attempt. Use the existing power-off recovery for ambiguity. Apply the same rule in settled and _watch, and test a long mixed state. The actual duration on a printer remains unknown.

### 3. Generate the new tooth checks from the measured lip

`cad/params.py:47-49,67,85-96`, `cad/parts.py:277-282`, `docs/BUILD.md:106-110`, `docs/TEST_PLAN.md:12-13,17-18`

- I ran params at lip 9, 10, 11.5, 12 and 13. The upright back at TOOTH_Y + 4 is LIP_OUT minus 3.5 from the post. At gap 2 to 3 subtract 1 to 0 from that. With lip 13 the only possible readings are 8.5 to 9.5. Step 2b insists on 5.3 to 6.5. Even lip 11.5 fails. At lip 9 the tooth back at the hard stop is 2.5 from the end, so 2c fails its 3 minimum. All three sizes say fits in spread.md. A real go can buy a machine that cannot pass the mandatory setup.
- Print the post-to-strip target (lip + 30) and its half-mm limits, tooth range (shift both ends by lip minus 10), measuring height in the upright face (e.g. BLANKS + 14), and actual stop clearance against BED_FRONT including track error. Use those everywhere, including rechecks. At lip 13 the 43 target in BUILD contradicts its fixed 39.5 to 40.5 limits. Keep the stop gap test independent.
- Do not simply relax 2c. I intersected the actual puller and right wall at lip 9 with the rectangular bed of check.py:169-175 and BED_FRONT 2.5. At nominal alignment the bed just touches at the hard stop. With the track 0.5 inward, the arm hits the bed after 2.5 of travel beyond in, before the flag stops it at 3.0. Overlap at the stop is 383.96 cubic mm. This is the check's bed envelope. The real frame profile needs measuring. Reject this combination before purchase or move the stop. For the default lip and bed the worst inward track position still leaves 3.0.

### 4. The eight-job extension cannot be assembled as drawn

`docs/BOM.md:28-40`, `cad/parts.py:51,84-88,164-168,347`, `cad/spread.py:6`

- With SLOTS = 7, FULL_Y is -2139. The last joint is at -2096.5. I intersected holder_top(FULL_Y) and the mirrored joint_plate at the inner end of the last wall. They occupy **988.48 cubic mm** of the same plastic, from y -2112.5 to -2101, x 272 to 276, z 7 to 30.2. The holder screw at -2108 also lands on this plate. I got zero overlap for slots 5 and 6. The switch advances 298 per place while each new pair of walls adds 315. The saved size tests stop at five slots.
- Withdraw the eight-job row until a revised joint or holder clears, then check the screws and the actual full switch with a long row. Add seven slots to the size checks. The base machine and the first two extensions clear this joint.

## SHOULD

### 5. Check the grip after the last operation that can wait

`control/x1cqueue/change.py:117-137`, `runner.py:87-99`, `firmware/changer/logic.h:12,59`, `sim/jolt.txt:15-16`

- The motor check precedes heed(), which reads the disk. I paused there for 61 s during peel. The guard had seen motor true at 20.64 s. G1 Z245 F300 went out at 81.64 with motor false. The change passed. Separately, delaying execution 62 s after normal dispatch also let the change pass with no hold during peel. The world does not simulate a jump. The saved loose-motor run has two losses and two blocks in 40 stiff cases.
- Put heed before the last time check. Also check the time since grip when the peel marker arrives. Stop for inspection if the hold could have expired before completion. This can prevent a blind pull after a late peel. It cannot prevent a printer from executing a late command. The board flag means enabled, with no measurement of the 12 V supply.

### 6. Preserve the pending warning when the network goes away

`control/x1cqueue/printer.py:185-194`, `docs/OPERATION.md:58-64`

- I delayed start 78 s, set silent and sent no at +3. The pending name survived, but the advice was to check the screen before touching anything. OPERATION says the screen decides. After 61 more seconds the screen state in the world was still IDLE. Removing the plate then gave a print on None. There is still a hands-off warning, so this is a conflict in the recovery instructions.
- Say that the plate stays and isolation is required for an unseen start even when status is unavailable. Check pending before the generic no-answer return. Make that rule take priority in OPERATION, also for a trial with no board.

### 7. Place the temporary strip against the lip and check it before each pull

`docs/MEASURE.md:63-71`, `docs/BUILD.md:59`, `cad/parts.py:290-302`

- C says the rear edge touches the plate body. In section the strip ends at -10 and the tongue at -3. The body begins at zero. Pushing the tongue to zero would put 3 of solid strip into the lip. BUILD gives the right reference. Use its wording here and center the strip by equal overhangs. Do the bare-sheet sag check before attaching it.
- The cord has room on the 8 free at each end. The two tabs start at x 18.5 and 203, away from both loops. Specify the stick at the height of the tape and check the lines and lifting immediately before and after every pull. C3 only explicitly checks afterwards. A joint that moved during peeling could otherwise count against the pull.

### 8. Carry the measured restrictions into daily use

`docs/MEASURE.md:43,73-77`, `docs/BUILD.md:96`, `docs/TEST_PLAN.md:22`, `docs/OPERATION.md:41-49`

- With a 50 N pull or 65 N motor the rear tower is correctly skipped in step 9. Daily limits still allow a tall narrow tower there with a brim. They exclude only stiff wide parts. The saved 55 N set blocked 18 of 40 rear towers. The file check has no pull or motor input.
- Write the restricted rear third and any reduced Y limit from row 12 beside the machine and in the daily checklist. Include measured file minus 100 as the threshold for the special end code. E.g. at low 240 it is 68, though OPERATION:8 says 73. The file check still catches a move too deep.

## COULD

### 9. Give the tape test its own short restart

`docs/TEST_PLAN.md:17`, `docs/OPERATION.md:68-74`, `control/x1cqueue/runner.py:398-404`

- I said no at grip in a stepped exchange. Z was 200. After parking and bed 175, run --clean with no jobs returned queue is empty and left phase grip. Repeating bed 100 was refused. The refusal explains the escape.
- End the recovery for this test at the empty bed, inspect and remove the tape, then bed 100 --empty after checking it really is empty, replace the plate and repeat exchange --steps. Leave run for the printing tests.

## Recheck of review 2

| Item | Status | Independent check |
|---|---|---|
| 1. Track distance | Partly | Symmetric 15 slots leave an M3 shaft 6 each way. For the default lip the new post and tooth limits agree. The outward preload and tape on the shortest plate matter. See 3 for other sizes. |
| 2. Unresolved start | Partly | Both original delays (310 queue, 78 trial with no at 6), restart, refusal, motion blocks and off passed. Pending is saved before dispatch. See 2 and 6. |
| 3. Heights | Closed for setup | Low 240 and 230 gave first looks 145 and 135, clear 170 and 160, rung heights 107 and 117, maxima 155 and 145. Both clear the posts by 4.85 at first look. Checked pad correction 1/4/13 and step 9. See 8 for daily use. |
| 4. Grip | Partly | Replayed three slow calls of 20 s, stopped before peel. A 52 s reply now came before grip, which was 0.832 s old at dispatch. One prompt. See 5. |
| 5. Last mark | Closed | I swung the last foot 0 to 55 in one-degree steps with rail down 0.4. At 982.8, 987.8 and printed 988 no overlap even 1.5 short. Old 991 gave 1.60 cubic mm at full travel and 4.78 at 0.5 short. Length 278 moves the lower mark to 984.8. |
| 6. Pull fixture | Partly | No clips. Pocket width is lip minus 5, including 4 at lip 9. The end loops clear. See 7. |
| 7. Mask | Closed | BUILD 5 now keeps the underside clear over the entire tongue, including the former 31 by 5 conflict, and checks the exposed marker before heating. |
| 8. Padded rest | Closed | Step 3 supports the overhang after motion stops, with the operator back before park. |

**Still open in the review 1 table.** Row 1 partly closed. The 12 early latch stops before hang, an open switch blocks, and a stuck one fails release in test_change. The hard stop needs the combined check in 3. Row 2 partly closed. A running job gets hands off, but 1, 2 and 6 above remain. Row 5 closed for design. The 133 by 5 pocket, 0.6 bond, 11 flared holes, proud bead and unmasked steel agree with the torn sample, clamped hang, 100 N pull and five warm cycles. Real adhesion is still a test.

## What is good enough

- Default tooth clearance at the rear stops is 2.2 (tip -14.8, rib -17). I intersected puller and strip at 0.025 intervals near closest approach with the rail down 0.4. No penetration at 1.5 combined shift or 1.8 with another 0.3. At 2.3 I found 0.255 cubic mm at z 42.25, below the check's 0.5 threshold. The 0.25 sweep covers track and reach together. It does not independently stack plate spread, measuring error or extra backlash. Keep the physical tape test.
- At clear the rib bottom is 26.6 against a tooth top of 25 before rail drop. The pawls carry the strip about 12 before grip. The nominal 30 feed gap at the front leaves only 0.2 at the rear in the saved heavy-sheet case. Lay relies on capture across 1. Keep the two front switches, exit proof, braces, gear lip and posts.
- At 0.44 Nm, 1.2/1.5 current, factor 0.71, 4:1 and 9 mm radius I get 111 N ideal, 78 at 70 percent. Trust the scale. Ordinary saved pull/push 15.9/17.8, full row 24.5/12.5. The revised jolt test flags separation over 15 and stops its check at 75 of travel. Its one rear tower blocked near 40. That test models no queue. The saved cosim proves a blocked out stops for the double magnet case. A loose print, frame deflection, sideways sag and a soft joint still need watching.
- I counted 129 screws (43/4/78/2/2) against 62 printed pieces. The maximum listed span is 250. Use the early fit tests. BOM totals $95.23 with the existing UNO and tools, $97.23 if the adapter costs $2. Check the screw quantities, plate compatibility, tax and shipping before paying. The delivered $100 cap is unproven.
- Keep one motor and the modular additions. Start with a person. The Astra path supplies current and reference images, checks for repeats and falls back to a person if unsure. Keep the camera tests and exclusive use. I accept both deliberate limits in HISTORY only with supervision.

**Only the machine can answer** actual clearances and homing behavior, firmware reports and delays, peel force and jump, warm bond and sag, switch repeatability, landing on each plate, marker acceptance and camera coverage. Use the existing gates, including inspection of the bed after tall prints.

## Verdict

1. **Begin measuring: yes** for passive dimensions, sag and the sample. Before powered MEASURE, close 1 for bed moves and 2 for starts, and make the offline warning in 6 explicit. Use the lip reference in 7.
2. **Buy and print after a MEASURE go: Ready to print: no.** The current go omits the combined stop margin and size-specific gauge limits in 3. Establish them and close 1 and 2 for powered use. Verify the delivered total at or below $100. Item 4 blocks the eight-job option only.
3. **Supervised TEST_PLAN in order: no as written.** Isolated bench checks can proceed with corrected 2b and 2c. Before printer exchanges resolve 1 to 3, cover the last grip delay and offline recovery in 5 and 6, then repeat the tape and landing checks. Keep the measured load limits. No unattended use.

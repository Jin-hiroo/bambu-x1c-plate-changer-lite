# Independent system review of 42eb309

**1 MUST, 2 SHOULD, 2 COULD.** The four-job drawing is ready for a prototype after a safe go. One replay still gave permission to reach in before an accepted order took effect.

I reviewed the drawings and saved runs, the queue, board logic and procedures. I used an archive of 31b961d in the assigned temporary folder and replaced the three files changed in 42eb309 from its archive. All replays used the local test world. No physical printer, board, camera, outside service, installation or commit. Dimensions are in mm.

## MUST

### 1. A repeated refusal can cancel the record of an accepted order

`control/x1cqueue/printer.py:27,33-35,53-62,183-188`, `control/x1cqueue/runner.py:337-339,379`, `docs/MEASURE.md:12,50-51`

- This is a command reply with a result. It bypasses the new status checks. Each new Printer starts counting requests at a number based on whole seconds. The reply table checks only that number. Even a refusal of gcode_line can be taken for a refusal of project_file. The queue erases move or pending immediately. Two accurate idle reports can now lead to AT REST.
- I used the CLI fixture with a new real Printer for each invocation, the world clock for the time seed, a fake publish and wait, the two connection requests, real feed, fresh, _pub, _ack and moves. At 1.20 I invoked bed 100 from Z100. The printer refused the G1 at 1.38. Then still said AT REST correctly. The first G1 used the starting number plus 8.
- **Trial** with a new Printer created at virtual time 3.30. Its start used the new starting number plus 6, the very same ID. At 6.42 the simulated printer accepted it, with a 40 s wait to start. I delivered a copy of the earlier refusal before the correct success. At 6.48 the CLI said refused, pending was empty, and still at 6.56 said AT REST. I removed the plate. At 56.56 the log showed a print on None. Starting the process one second later avoided the collision and printed once on clean.
- **Bed** in a separate replay. A fast retry of bed 245 in the same clock second (1.50) reused the G1 number. With the same duplicate and 2 s from acceptance to execution, move was zero and still said AT REST at 1.82, Z100. At 4.82 it was passing Z112. This one needs very fast commands. With immediate execution I also got AT REST during travel.
- **Fault count and scope.** One genuine refused command in the history, then one delayed duplicate of its negative reply delivered to a later connection with a reused ID, ahead of the new success. The second order succeeded. No stale status, lost command, second user, wrong witness or clock change. If counting the earlier refusal as a fault, there are two events. I injected the duplicate at the application boundary. No TCP packets changed connections. QoS 0 does not itself replay it. I do not know whether this firmware ever repeats a result across sessions. The documents do not test or rule that out.
- **Smallest safe repair.** After dispatch, treat a negative reply of uncertain identity like an unanswered order. Retain move or pending until the usual proof or off. To keep immediate recovery from genuine refusals, give commands numbers that do not repeat across launches, reserve them on disk before use and match the command as well. Checking the command alone misses the bed case. With one shared increasing counter in the test harness the trial printed on clean, the bed order stayed recorded and still waited until Z245.

## SHOULD

### 2. One old busy report can skip the restart question

`control/x1cqueue/runner.py:125,284-290,345-359,369-374`, `docs/OPERATION.md:78-84`

- I sent two jobs, stopped the queue with a normal no at 60 s during the first, waited 4000 s while it finished and cooled, then called plain run. I used the CLI, a fresh store, the test world's photos and an accurate simulated camera witness. A person would say no to begin. With current reports the program asked begin and nothing moved.
- One fault on the next run, either a single delayed full RUNNING from the first job or just its state field, at 4060.08. Every other report was current. In both cases no question came. The first bed move went out at 4074.72, the plate changed and job two printed. No wrong witness, missing plate, bad move or damage. The ten-second warning still ran. The earlier no and later run are supported operations.
- The local time `seen` is set from the merged report even though the saved job was already seen. Two true FINISH reports then establish the end, but do not prove how recently it was running. This matters to someone following the recovery instruction to run once after the print ends and answer no. Confirm a busy report before using it to skip begin. One confirmation per watch, refreshed occasionally for long jobs, is enough. If uncertain, ask. In a temporary experiment I required agreement before setting that time and refreshed it at five-minute intervals while busy. All three replays asked begin, and eight existing queue tests for age, interruption and other programs passed.

### 3. Check every blank when refilling a long track

`docs/OPERATION.md:6,67`, `cad/params.py:81,84-86`, `cad/parts.py:182,189`

- The first instruction to set each strip at its marks is sound. The later shortcut says the last one pushes all the others into place. That depends on how tightly the blanks pack. I calculated both spacings used by the drawing, with 276 plates and lip 10. All distances here are from the inner datum.
- With six places the last strip starts at 1927.8. At 306 pitch that puts the first at 397.8, inside its 353.8 to 405.8 marks. If strips slide over rear tabs as on the upper level, 298 pitch puts it at 437.8, even beyond the parked foot at 411.8. With five places the same calculation gives 420.8. Three places give 386.8 and work either way. The placement error depends on that overlap. I did not reproduce a jam. The simulation starts blanks 315 apart.
- Remove the shortcut for extensions. Check each mark and the feet, taking finished plates off first if necessary. In step 3 try the actual way of refilling as well as individually placed blanks.

## COULD

### 4. Give exactly 80 N one meaning too

`docs/BUILD.md:96`, `docs/TEST_PLAN.md:11,22`, `docs/OPERATION.md:56`

With pulls of 30 and 35 and slip at 80, BUILD includes it both in 80 to 90 and in the restricted 55 to 80. The note restricts only below 80 and the tower test permits 80. Say 55 to below 80 in BUILD and at least 80 in step 9. The separate 40 N boundary is fixed.

### 5. Describe 276 as the supported minimum

`docs/BOM.md:36-38`, `cad/params.py:83,106`

The conservative limit is good. The explanation says params always rejects shorter plates at six places. With 275 and lip 11 I measured zero intersection, calculated 0.5 window clearance and saw params accept it. With lip 10 the window misses the limit by 0.9. Keep 276 as a simple rule and drop the claim that the software always rejects smaller numbers.

## Recheck of the previous reviews

| Review 4 | Status | What I checked |
|---|---|---|
| 1. Late marker ends a move | Closed | A complete sample is kept apart from the cache. The live move needs the marker again in two complete reports. Recovery needs both too. An open move still means HANDS OFF even if the current marker matches. I ran the old marker, restart, refusal, silent printer, delayed move and six-marker tests. |
| 2. Old state clears a start | Closed | The 40/37 mixed-name cases and the earlier 140/137 cases passed. The saved start now survives a single old state or piece. I also tested the separate trial path below. |
| 3. Switch on a joint | Closed | The limit now includes the window as well as the holder. BOM requires both checks for the measured size and new count before purchase. Six places and a 274 plate are rejected. |
| 4. Test the actual length | Closed | TEST_PLAN 3, 5 and 7 use the actual count and require the last blank to move on the first return. With 3, 4, 5 and 6 places I ran that many consecutive exchanges. The switch first closed at 3, 4, 5 and 6 respectively. That tests the sequence. The world derives the switch from the count, so keep the actual lever test. BOM 42 repeats BUILD 7 and steps 4 to 6. |
| 5. Exactly 40 N | Closed | With bare 30, block 40, motor 85, MEASURE C restricts the rear, TEST_PLAN 9 omits the tower and OPERATION keeps the restriction. Bare 40 also restricts it. |
| 6. Trial after seen | Closed | In the CLI with no board and a matching finished trial, seen suggested still, which returned AT REST. Active jobs still get run. |

**Review 3, formerly partial.** 1 (unfinished motion) and 2 (old failure under the new name) are **partly closed**. Both original histories pass. The wider rule to keep an unresolved order still has the refusal path in finding 1. 4 (eight jobs) is closed by withdrawal. The drawing rejects seven places and the supported maximum is seven jobs including the first plate. 8 (daily limits) is closed. The note covers both pulls, motor margin, rear room, height and end code.

**Closed during this review.** On 31b961d I sent one old complete report just after the upload in `trial`, through the real feed, fresh, report and agreed with a simulated wait. The new name appeared 3 s after the order and the job started at +40 s, the existing mixed-name case. With actual FINISH and stale IDLE the CLI returned success at world time 8.2. With actual FAILED and stale FINISH it reported cancellation then. In both, pending was empty, still said AT REST and after I took the plate the world logged a print on None. On 42eb309 both stopped at 4.2 **before sending a start**. With no old report the trial printed once on a clean plate and returned at 145.2. The new check at `control/x1cqueue/runner.py:268-270` is worth keeping.

## What is good enough

- **Drawing and extension.** I compared wall_span joints and the switch cutout against FULL_AIR and the actual NO GO output for 140 combinations of 3 to 6 places, lengths 274 to 278 and seven lip sizes from 9 to 13. All agreed, 130 passed. With six places, 274 and lip 10, the holder ends at -1793 and the joint starts at -1797.5. The solids intersect by 416.74 cubic mm. The window goes 1 farther, giving -5.5 clearance. Five places give +13.5. Six with 276 and lip 9 give +3.5. Seven with 276 and lip 10 still overlap by 988.36 cubic mm. The third rails on both sides had zero solid difference between three and four places. All three brace positions stayed the same through six.
- **Fit and assembly.** All 39 base STL files were watertight, clear of the reserved corner and at most 250 across. I count 62 pieces, about 2110 g and 129 screws, 43/4/78/2/2 of length 8/10/12/16/20. Each extension adds 19 pieces and 16/34 screws of length 8/12. Keep the early pawl, gear, screw access and stiffness checks. I read the saved clearance and support results. I did not repeat the full drawing suite.
- **Motion.** At clear the bottom of the rib is at 26.6 against a 25 tooth tip. I get 2.2 horizontal clearance at the rear stops, 0.4 left after 0.5 alignment, 1.0 reach and 0.3 plate difference. Keep the tape test. Hang is 11.5 below calculated contact. Grip travels 8 against a nominal 7.3 gap. A 1 mm shift can consume the spare travel. The 30 s dispatch guard leaves time for 9 s of peel inside the 60 s motor hold. The return has 30 below the front, only 0.2 below the rear in the saved heavy-sheet run. Lay counts on capture across 1. A 1 mm landing error can use up the nominal 0.8 at the rear. Keep both switches, the independent look and the actual landing limits.
- **Loads.** I ran frame and glue. I got 8.2 N/mm, 0.45 rail deflection at 80 N and 39 N mm bending against 177 holding at 80 C with 0.6 silicone. With 0.4 Nm, current ratio 1.2/1.5, factor 0.71, 4 to 1 gearing, 70 percent efficiency and 9 mm radius I get 71 N. At friction 0.25 a 285 g sheet, 55 g strip and 500 g print add about 2.1 N per plate on level ledges before binding or shocks. Keep the scale, 15 N margin, clamps, anchors, warm trials and proof pull. A free track cannot be assumed to resist the motor.
- **Models.** The saved 39 swap cases and seven combined runs support the sequence. Missing blank and double magnets stop. The model fixes the rear tab at 266 and the body at 258 even when measured length differs, disables contact on the print itself and gives the ladder a fixed mass. It cannot certify an extended track, top clearance or the fate of loose parts. In the saved tower trials one of 120 stuck at 80 N. Keep the size, pull and rear limits.
- **Queue.** On 42eb309 I ran 295 stock tests in seven files, including 41 old-report tests. A further 627 passed in eight other files on 31b961d before the trial change. One file at a time. I skipped the two-process lock test and compiled UNO suite. The separate complete sample, two checks, rotating markers, request retry and limit on slow answers are worth keeping. The tests use simulated devices or loopback. The camera witness still needs real negative examples and a person present.
- **Cost.** I get $95.23 with the existing UNO and tools, $97.23 if the adapter is separate. Verify screw counts, plate compatibility, tax and shipping before buying. The delivered cap remains unproven. Additional places cost extra. Keep the single drive and modular track.

**Only the real machine can settle** homing and bare-bed contact, measured fit and head clearance, command and report timing including repeated replies, warm bond, pull, jump, actual strip spacing, switch repeatability, landing, marker acceptance and camera coverage. I used local evidence only. I did not check live prices or published dimensions externally.

## Verdict

1. **Begin MEASURE as written? No.** Fix the refusal path in 1 before relying on powered bed or trial recovery. Passive dimensions and bare-sheet sag can proceed.
2. **Ready to print: yes for the four-job base** after all MEASURE gates pass safely and the delivered basket is within $100. Use the exact measured drawing and count before extending.
3. **Supervised TEST_PLAN in order as written? No.** Bench checks away from the printer can proceed. Fix 1 before powered printer work. Fix 2 before relying on automatic recovery and check every blank when extending. No unattended use.


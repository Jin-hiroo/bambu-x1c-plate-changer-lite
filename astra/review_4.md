# Independent system review of 1c62423

**3 MUST, 2 SHOULD, 1 COULD.** The base drawings are good enough for a supervised prototype after a real go. Two false permissions to touch the machine stand in the way of the powered work. The third MUST affects one extension.

I used an archive of the commit in the designated temporary folder. On unchanged sources 880 queue tests passed, one file at a time. I left out the two-process lock test and the compiled UNO suite. I ran separate fault replays, selected intersections of drawing solids, frame.py and glue.py. I read the saved long runs. No printer, board, camera, outside service, installation or commit. Lengths are in mm.

## MUST

### 1. One late status can give permission to touch a moving bed

`control/x1cqueue/printer.py:28-41,167-193,199-208`, `control/x1cqueue/runner.py:391-398`, `docs/MEASURE.md:12,31`

- I ran bed 100, then bed 245 with the test world. One old full IDLE report from Z100 arrived after the new order, through the real Printer.feed and report. The marker-only order had put 200 on the printer. The new move expected 201, the very number in the old report. At 4.72 s the CLI returned ok at Z100, before the first step. The disk already said move 0. With current status 200, a separate still command said AT REST. Three seconds later it was passing Z130.
- With a single old report from out arriving during low in an exchange, the fresh check before feed caught the mismatch and stopped the ladder. The disk still said 0. Both exchange and still said AT REST at Z181 on the way to 245. I injected a stale snapshot at the application boundary. No command was lost or reordered. Whether the X1C publishes stale snapshots in practice is unknown.
- Treat a match as a candidate. Request a separate fresh complete report after it, and require agreement before clearing move or returning success, also in lowered after restart. Keep hands off for any uncleared move even when the cached marker matches. Test both histories with a single late report.

### 2. An old state update can still clear a start

`control/x1cqueue/printer.py:28-41,65-77`, `control/x1cqueue/runner.py:342-358,387-402`

- I used the CLI test world, careful witness and test_start.late(w, 40, 37). The new name appears at +3 s. The only stale input was one partial push_status at +4 with gcode_state RUNNING and no name. All reports before and after it were complete. I used the real Printer.feed and report. The cache lent RUNNING the new name and the queue erased pending. At +5 the original FAILED with cancellation code 50348044 ended the watch. At world time 26.08 both run and still gave AT REST. I removed the plate. By 72.08 the world logged a print on None.
- With FINISH before and the same update the job was marked printed while still waiting to start. With IDLE before and one old FAILED update the new over rule cleared it even without seeing busy. The original 140/137 case on its own is fixed.
- Require a new complete sample confirming the ordered name and busy or a distinct end before releasing pending. Apply this in both the watch and recovery. Keep the complete sample separate from later partial updates. Test one out-of-date update at each transition.

**Scope of 1 and 2.** The fault is one old report reaching the application after newer information. I did not reorder TCP packets or give a second client control. The start timing is the existing mixed-name test pattern, within the normal watch period. Actual firmware behavior is unknown. MEASURE checks marker retention but does not establish that every snapshot or delta is current. In a temporary experiment I requested fresh confirmation at the first match. All five CLI replays above then passed. Bed 245 answered at 19.28 s at Z245, the exchange ended at Z100 and all three jobs printed once on clean plates. This was a targeted experiment only. Keep the saved order if confirmation is missing or inconsistent.

### 3. Six places can still put the full switch on a joint

`cad/parts.py:51,84-88,164-168,347-351`, `cad/params.py:68-80,102`, `cad/spread.py:6`, `docs/BOM.md:28-42`

- With six places, lip 10 and plate length 274, the holder of full reaches y -1793. The last joint is at -1781.5 and its plate starts at -1797.5. I intersected holder_top(FULL_Y) with the mirrored joint_plate. The overlap is 416.75 cubic mm, x 272 to 276, z 7 to 30.2. At length 275 there is 0.5 clearance and at 276 there is 5.5. Five places leave 14.5 even at length 274.
- The static check can catch this if run for that combination. MEASURE A requires it for the original size. BOM line 29 tells someone extending later to run only build.py, which checks printability. params.py accepted it. Make the extension instructions require a fresh check with the measured plate and the new slot count before buying or printing. Test the two sizes together in spread. Stop at five places for this plate unless the holder or joint changes.

## SHOULD

### 4. Test the actual number of places

`docs/TEST_PLAN.md:14,17,20`, `docs/BOM.md:41-42`, `cad/parts.py:51`

- The extension asks for steps 1 through 3 again. Step 3 loads three blanks so it misses the new last feet. Step 7 expects full at three. I ran consecutive exchanges in the test world with 3, 4, 5 and 6 places. On six places full stayed open at counts 1 to 5 and closed at 6. The drawing moves the lever by 298 per place. The six-place switch is 894 mm farther out than the three-place switch.
- Load the actual number in step 3 and check that the last blank moves on the first return. In step 7 prove full with one uninterrupted row of that size, also after extending. Use the actual counts in step 5. Keep the base example.

### 5. Give a 40 N pull one meaning

`docs/MEASURE.md:71-79`, `docs/TEST_PLAN.md:22`, `docs/OPERATION.md:56`

- Take bare 30 N, block 40 N and motor 85 N. The five-newton steps make this an ordinary result. The first two rows both apply. Step 9 skips the rear tower because 40 is not below 40. Daily use permits that tower because 40 is not above 40.
- Keep the step 9 boundary throughout. Restrict the rear third from 40 N inclusive on either pull. Make the first row strictly below 40 for both.

## COULD

### 6. Point a trial back to still after seen

`control/x1cqueue/__main__.py:164-165,194-195`, `docs/OPERATION.md:79`

- In the temporary copy, with the confirmation experiment still in place, I gave the unchanged seen branch a finished trial with matching name, FINISH before and after, and no board configured. The seen command succeeded and advised plain run. That gave "missing in config.json" for board. The documented still command gave AT REST.
- Offer run only for an active queue job. For a trial say to use still. The manual already makes this distinction.

## Review 3 rechecked

| Old item | Status | Evidence |
|---|---|---|
| 1. Unfinished bed motion | Partly | The original 155 s delay now gives HANDS OFF at 152.44 and, after reopening the store, AT REST at 172.60 at Z245. The restart and refusal tests pass. A single stale marker remains a problem in 1. |
| 2. Old failure under a new name | Partly | I repeated FAILED, delay 140, mixed 137, with a careful witness. One clean print finished at 261.08. The one-minute rule is gone. Same-state restarts need seen or off. See 2 for a mixed report that changes state. |
| 3. Lip, teeth and stop | Closed | At lips 9, 10, 11.5, 13 I got post targets 39, 40, 41.5, 43 and tooth windows 4.3 to 5.5, 5.3 to 6.5, 6.8 to 8.0, 8.3 to 9.5. Upright face and height agree. See the solid checks below. |
| 4. Eight jobs | Partly | Withdrawn and rejected. I got the old 988.48 cubic mm at seven places and zero at six with the default plate. The remaining advertised maximum still depends on plate length. See 3 and 4. |
| 5. Hold through peel | Closed | The 61 s disk pause prevents dispatch. A 62 s delay at the printer stops before out. I ran both tests and checked the 30 s guard against the 60 s firmware hold. Enabled says nothing about actual supply voltage. |
| 6. Silence during recovery | Closed | With the printer silent, the CLI tests for a trial and an interrupted move retain HANDS OFF and the open order. The plug advice takes precedence over the idle screen. |
| 7. Temporary joint | Closed | Sag first, solid edge against lip, equal ears, tongue ends at y -3. Cord clears the tabs starting at x 18.5 and 203. The stick is at tape height and the pencil lines are checked on both sides of each pull. The new block spans Y155 to 235. |
| 8. Daily limits | Partly | The note now covers force, motor, rear room, end code and height. Low 240 gave file 168 and threshold 68. Room 22 gives Y242. The 50 N pull and 65 N motor cases restrict the rear. See 5 for the boundary. |
| 9. Tape restart | Closed | I refused grip at Z200, checked still, removed the simulated plate, parked by hand and used bed 100 --empty. With the plate back, exchange --steps ended at Z100 with one finished and a clean bed plate. |

## What is good enough

- At both lateral offsets of 0.35 the flag first cut into the stop at 3.01 in a 0.01 sweep. At travel 3.00 and track 0.5 inward, lip 9 and bed front 2.5 gave 383.96 cubic mm of puller in the bed envelope and NO GO. Lip 9 with 1.4 and lip 10 with 2.4 cleared. At the minimum permitted reading in step 2c those last two leave only 0.1. Keep the physical stop test.
- Tooth tip to rib at the rear stops is 2.2. With the ladder down 0.4, my strip sweep in 0.05 steps near contact cleared a combined 2.0 shift. At 2.3 it intersected by 0.255 cubic mm, below the drawing check's threshold. Keep the tape and shortest plate. At clear the rib bottom is 26.6 against a nominal tooth top of 25. Hang lowers the bed another 12 past pawl contact. Grip travels 8 for about 7 of gap.
- The outer reference for the last blank is better. At six places and equal shrinkage of 0.36 percent it removes nearly 7 of drift at the last feet. Earlier feet can still ride on the following sheet. At the inner loading marks I found 14.46 cubic mm of overlap with the first foot held vertical at out (right foot reflected to the left, no lead), clear when swung up 30 degrees. A pivoting foot may still feed correctly. Check every blank as in 4.
- The feed gap of 30 at the front falls to 0.2 at the rear in the saved heavy-sheet case. Lay counts on magnetic capture across 1. Keep the independent front switches, the exit transition and the witness. The simulation stiffens the sheet under a print but disables contact for the print itself. It cannot prove head or rear clearance, adhesion or the safety of a loose part. The saved queue simulation stops on a missing blank and on doubled magnet strength.
- I got 8.2 N/mm across the ladder and 0.45 rail deflection at 80 N. At 0.4 Nm, 4 to 1, 9 mm radius, 1.2/1.5 current, factor 0.71 and 70 percent efficiency I get about 71 N. Use the scale and the 15 N margin. At 80 C the 0.6 silicone model gives 39 N mm against 177 holding. Keep the warm tests, all three braces and the gear restraint, and the proof pull.
- Base count from the drawing is 62 pieces and 129 screws, 43/4/78/2/2 by length. Longest listed print span is 250. I get $95.23 with existing UNO and tools, $97.23 with a separate $2 adapter. Verify screw pack quantities, compatible plates, tax and delivery before paying. The delivered $100 cap remains unproven. Extra plates cost more.
- Keep the one motor and modular track. The extra recovery commands earn their place. One shared rule for proving an order in the live watch and after restart would simplify maintenance. Astra gets the current and example images. A repeated frame or uncertainty falls back to a person. Keep exclusive use, the camera trials and a person present.

**Only the real machine can answer** fit and homing including bare-bed contact, report timing and marker behavior, warm adhesion, actual pull and jump, switch repeatability, landing and marker acceptance on every plate, and camera coverage. The reference printer is a partial envelope. I used only local evidence and did not verify published dimensions or live prices externally.

## Verdict

1. **Begin MEASURE as written? No.** It starts with powered bed commands. Fix 1 before those and 2 before trial. Passive dimensions and bare-sheet sag can proceed.
2. **Buy and print after every MEASURE gate passes? Ready to print: yes for the four-job base.** This is a hardware verdict after a safe go and a delivered basket at or below $100. Check the exact extended drawing first. The six-place, 274 mm combination is a no.
3. **Supervised TEST_PLAN in order as written? No.** Bench work away from the printer can proceed. Close 1 and 2 before powered printer work, apply 3 and 4 to extensions and settle 5 before the tower test. No unattended use.

1 MUST, 3 SHOULD, 1 COULD.

# System review 7 of 8373e5a

Ready to print: yes for the four-job hardware after a safe go. Fix 1 before powered use. All four original safety replays now stop correctly. A smaller window remains inside the send itself.

## MUST

### 1. The listener can warn before our start goes out

`control/x1cqueue/printer.py:33-38,56-58`

Reproduced. One order from another program. Line 57 checks `foreign`. Line 58 assigns a number, registers it, builds JSON and publishes. The listener can finish between those lines. It holds `s.lock`. The sender does not.

I ran the real `Printer.feed` on a second thread and let it finish as `_pub` entered JSON encoding. The in-memory receiver recorded the following order of events. No virtual time passed between warning and send.

| Command | Time | Heard and warned | Sent afterwards |
|---|---:|---|---|
| bed 245 | 1.84 s | project_file | G1 Z245 |
| run | 21.08 s | gcode_line | project_file |
| trial | 4.20 s | gcode_line | project_file |

For `run`, the other order was G90 / G1 Z245 F600. The clean look was correct. I let the world run without cutting power. Our file began 20 s later with the plate off the bed. The log said our job was `on None`. The warning and open orders survived. This proves dispatch after the warning and the simulated consequence. Whether the X1C accepts the file behind a jog, or stops at its marker check, remains untested.

I also got the warning before publication in a repeat test with two threads, a short Python switch interval and no trace hook. The listener answered once it saw a number in `own`. This is a narrow scheduling window. The repeat count says nothing about its frequency on a printer.

**Smallest repair.** Prepare the number and payload first. Under the same condition lock as `feed`, call `alone` for print orders, register `own` and call the QoS 0 publish. Release before waiting for the answer. In the copy all three sends disappeared. A second scheduling run showed no send after warning in 30,000 attempts. This protects the local decision only. Keep exclusive control of the printer.

## SHOULD

### 2. A stop can log AT REST after HANDS OFF

`control/x1cqueue/runner.py:150`, `control/x1cqueue/printer.py:218-234`, `control/x1cqueue/__main__.py:107-117`

Reproduced. One other program's start. I said no at the first question of `run`. During the first fresh report in `hands`, at 5.20 s, the listener warned HANDS OFF. The next log line said AT REST. The final JSON and the next `still` both said HANDS OFF and the order stayed on disk. The early return for `foreign` now comes before the report waits.

The simplest fix is to let `ending` give the only stop advice and save that result as the note. This removes a second query. If keeping both calls, check `p.foreign` again after the waits. I tried the latter and got HANDS OFF twice.

### 3. Ctrl+C while the first ladder reply is coming misses the stop

`control/x1cqueue/change.py:76-97`, `control/x1cqueue/__main__.py:220`, `firmware/changer/logic.h:10,50`

Reproduced with one allowed interrupt and no device fault. At 73.44 s the board accepted the feed. I interrupted 40 ms later, before `board.go` returned. The stop handler covers the polling loop only. Both `now` and a fast `still` 1.6 s later said AT REST. The ladder was then at 285 mm and kept going to 251 mm before the board stopped it. It began at 324.6 mm.

AT REST describes the printer. It already says to look for a stationary ladder, and recovery cuts 12 V first. Keep those precautions. Extend the existing stop handler over the initial send and reply too. In the copy the ladder stopped at 324.2 mm. A lost USB link still needs the board's watchdog.

### 4. In MEASURE B6 watch the jog happen before saying closed

`docs/MEASURE.md:58`, `control/x1cqueue/runner.py:424-428,453`, `docs/OPERATION.md:79`

Reproduced. One delayed jog in the prescribed Studio test. The answer came at 5.68 s. The queue now returned HANDS OFF at 6.48 s. I followed B6's shorter wording, saw the bed standing still at Z150 and said `closed` at 12.48 s. At 16.48 s `still` said AT REST. At 45.68 s the bed began moving to Z160. The idle reports were true throughout the wait.

The warning and OPERATION already require seeing the end. Match them in B6. Watch the bed actually move the requested distance and stop before `closed`. If the jog never appears, use the plug and `off`. No new command or timer.

## COULD

### 5. Allow 4 cm beyond the actual wall

`docs/BOM.md:31`, `cad/params.py:105`, `cad/parts.py:182-184`

Calculated, no fault. The rounded buying table plus 3 cm covers the nominal travel. Measured from the actual wall, the rail projects 31.8 mm with a 10 mm lip and 34.8 mm with a 13 mm lip, at all four lengths. The last term in the printed depth is a fixed 72 mm. Use `-STRIP_Y[0] + Y_BACK + 31` instead and round the buying advice up to 4 cm. The existing 1.05 m and 2 m table advice is enough.

## Review 6

| Finding | Result |
|---|---|
| 1. Order heard while ending | Closed. At grip, 65.08 s, both the last question and close kept project_file. Both stayed HANDS OFF on the next connection, also with SIGINT in that same call. See 2 for the separate log. |
| 2. Order during board or disk wait | Original cases closed. Zero sends in bed, run and trial. The broader rule still needs 1. |
| 3. Warning during a wait | Closed. Warning at 21.28 s, watch stopped at 22.08 s. Camera warning at 343 s, answer at 377 s. A warning cannot cancel an outside order. |
| 4. Mistaken seen | Closed. Both 40 s and 310 s trials rejected seen, stayed HANDS OFF and began on clean. Simulated power cycle, off and still also worked. |
| 5. Trial height | Closed in the procedure. Empty bed to 100 before the plate, battens away. Replayed from Z245 with the 60 mm trial. |
| 6. Moving depth | Covered for the rounded buying figures. See 5 for the actual wall. |

## Scope and verdict

I used an archive, World, the board logic and in-memory printer replies. 278 stock tests passed across other orders, old reports, lost or doubled messages, selected changes and starts, and shared dimensions. I also ran the replays above. I found no further wrong start from one switch, one restart, one witness answer or one old report. A bad plate plus a false clean answer remains two faults. I kept the ordered USB and single QoS 0 send assumptions. No hardware, network, external model, installation or commit.

The nine buying lines total $95.23 with the existing UNO. The print list totals 62 parts and 2,104 g. I checked 100 combinations of lengths, lips and place counts. Six places with 276 mm plates left at least 3.5 mm at the full switch. All five 274 mm cases failed there. No redraw needed. Keep both reports and the three open order records. Remove the duplicate stop advice first.

| Stage | Ready? |
|---|---|
| (a) MEASURE | Yes to passive work. Fix 1 before powered commands and follow 4 for the jog. |
| (b) Buying and printing after a safe go | **Ready to print: yes** for the four-job base if measured checks pass and delivered parts fit $100. |
| (c) Supervised TEST_PLAN | Yes to bench steps 1 to 3 with 12 V disconnected before recovery. Fix 1 before printer steps. Apply 2 and 3 before the stop tests. |
| (d) Extension | Yes through seven jobs under the measured limits, with the longer track checks and full-row retest. Extra plates cost more. Same control conditions. |

Only real trials can establish printer timing, marker and homing behavior, visibility of other orders, peel, bond, landing and camera coverage. No unattended release.

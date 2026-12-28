4 MUST, 1 SHOULD, 1 COULD.

# System review 6 of 31eb19c

Ready to print the four-job hardware after a safe go. I would fix the control paths below before powered use. The new rule for other programs is right. What matters now is when the program applies it.

## MUST

### 1. An order heard during an error can disappear before the next `still`

`control/x1cqueue/__main__.py:205-222`, `control/x1cqueue/printer.py:53-54,211-231`, `docs/TEST_PLAN.md:17`

Reproduced with the CLI. One fault, a second program's start. I followed test 5, including the planned no at grip. At 65.08 s the bed was at Z200, the ladder at -0.55 mm and the plate on the pawls. The printer accepted a project_file to begin 30 s later. I passed its reply through Printer.feed.

| Reply arrives | exchange --steps | Saved other | Next still |
|---|---|---|---|
| During fresh in the error handler's hands | HANDS OFF | empty | AT REST |
| While closing the connection after hands | AT REST | empty | AT REST |

In the second case I took the plate off as in the short recovery. The world logged `stranger on None`. In the first case the initial warning could save it if obeyed. There was no crash, missed reply or second command. A new invocation has a new connection. The successful path closes before checking foreign. Exceptions skip that close and check foreign while the listener is still running.

Use one exit path. Under the existing lock, get any final status, stop the listener, then save foreign and override any ok or AT REST with HANDS OFF before releasing the lock. No more queries after shutdown. Do this before the loop can replace p as well.

### 2. An order heard during the last check can be followed by our own command

`control/x1cqueue/printer.py:161-166,181-189`, `control/x1cqueue/runner.py:276,330-343,453-458`

Reproduced. One other program's order during the final board read. For bed, heard at 1.84 s, G1 Z245 sent at 2.04. For run, heard at 21.08, project_file sent at 21.28. During trial the same gap is the write of pending. In each case the check of foreign is on the near side of a wait. The later stop cannot recall the command.

For the consequence I used one ordinary G90 / G1 Z245 F600 from the other program at 21.08, an accurate clean look, and a printer that starts our accepted file 20 s later. Our command went out with the bed already passing Z102. At 41.40 it was at Z245 and the plate was off the bed. The world logged our job `on None` and the queue marked it printed. The world puts the strip on the lower ledges here. TEST_PLAN 4 expects it caught on the pawls. Either leaves the plate out of place. Whether the X1C accepts a file behind a move is unmeasured. I did not simulate its marker check or claim extrusion.

Call alone immediately before gcode and start, inside the existing try blocks for moves and _order, after every board and disk wait. A refusal there means nothing was sent. In a copy all three dispatches disappeared. This closes the observed gap. It cannot prevent an independent order after dispatch.

### 3. The warning to pull the plug can come after the print starts

`control/x1cqueue/printer.py:34-42,57-63,215-226`, `control/x1cqueue/runner.py:208-226,350-366`, `docs/OPERATION.md:33,79`

One order from another program in each replay. Unlike 2, no further command of ours was necessary. The listener already knew. The queue had yet to tell the person beside the machine.

- **Waiting for our start.** I used the project's late helper with an ordinary 40 s start delay. Our start went out at 21.08 s. One other G1 to Z245 arrived at 21.28. The plate left the bed. The printer began our job at about 61 s. The log showed our job on None. The first warning was at 162.20, after the queue marked it printed. The exception for a print already going on covers the wait before it begins too. No bad look, late report or restart.
- **Waiting for the camera.** In the bare question a correct simulated witness took 35 s, within the allowed 45. One second into that answer, at 343 s, the printer acknowledged another program's project_file. It began 20 s later. At 377 s, when the first warning arrived, the world had logged `stranger on None`. The bed was at Z20. No timeout or retry. A check just before calling the witness misses this case.

Give the existing nonblocking log a short warning directly on first detection in feed. No file writes or waits in that callback. Say to switch off now during a change **or while a start is still pending and the plate may have moved**. Check alone in _watch while the start is unconfirmed. Keep the open start recorded. In the copy that moved the pending warning to 22.08. A warning from the listener is still needed during blocking calls. A person can only interrupt a delayed order if warned in time. Keep exclusive control of the printer.

### 4. One mistaken `seen` releases a start that has yet to run

`control/x1cqueue/runner.py:419-430`, `control/x1cqueue/__main__.py:195-196`, `docs/OPERATION.md:80`

Reproduced. This is a wrong human recovery answer, separate from the camera questions. Review 11 listed the trust in this word. I tested its consequence with **one** wrong word and no timeout. I used trial, previous FINISH, the project's 40 s start with the new name after 3 s and a normal no at 11.2 s. The answer was HANDS OFF. The person mistook the new name with FINISH for proof and said seen. Two accurate reports confirmed the name. The CLI returned ok, cleared pending and still said AT REST at 11.2. After plate removal the trial began on None. I also got this after a timeout with a 310 s start.

The text already tells the person to look. If a wrong witness answer must be safe, remove seen as an override. Wait for agreed busy or use the existing power cycle and off when a whole print was missed. A very short missed print then needs manual reconciliation. In the copy, refusing seen kept both trials HANDS OFF and they began on clean. I also simulated switching off before the delayed start, then off and still. The queue returned AT REST. Explicit overrides like off --sure still assume an honest operator.

## SHOULD

### 5. Put the bed at the checked height before each trial

`docs/MEASURE.md:54-59,67-72,85-89`, `control/x1cqueue/runner.py:269-276`, `control/x1cqueue/gcodefile.py:89-101`, `control/x1cqueue/profiles/x1c_2025-10-31.start.gcode:29-34`

No fault needed. B6 leaves the bed around Z150 after jogs. C peels at low. D asks for a clean plate and the cards out but gives no starting Z. The file check uses hold, normally 100. Trial never brings the bed there. With the CLI I did bed 100, 175, 245, laid on a clean plate and sent a 60 mm trial. It was accepted at Z245. The first relative probe asks for 30 mm down with only about 5 mm left. The file checker's conservative way calculation from 245 gives a maximum of 290. That is a bound, not observed travel. G380 may stop on contact and no hard hit is proven. A taped strip may also meet the test battens.

Add one instruction for B, C and D. With previous work removed, move the empty bed to hold before putting the trial plate on. Keep the battens clear during printing. No new automatic motion.

## COULD

### 6. Give the moving depth in the buying table

`docs/BOM.md:33-36,42`, `cad/params.py:105`, `cad/parts.py:184` (RAIL_END)

Calculated, no fault. The table gives approximate track lengths. The outer end of the ladder goes farther. For the drawn lip, params prints 1026, 1341, 1656 and 1971 mm from the plate for four to seven jobs. A shelf or wall at the table's 1.95 m figure could stop the last 21 mm. The separate 2 m advice is good. Label the table as fixed track and point to the ladder number for unobstructed space.

## Review 5

| Finding | Status at 31eb19c |
|---|---|
| Old refusal | Closed for the reported replay. Random start and matching command remove deterministic reuse. Random numbers can still coincide. |
| Old busy skips begin | Closed. Both complete and partial old RUNNING restart cases passed. |
| All refill marks | Closed. OPERATION 67 and TEST_PLAN 3 cover each strip and an actual refill. |
| Exactly 80 N | Closed. At least 80 qualifies, subject to both pulls and the separate 15 N margin. |
| 276 mm | Closed. The conservative seven-job limit is clear even where a shorter plate fits. |

## Scope and judgment

- I used an archive of 31eb19c in the requested temporary folder. Local test worlds only. No hardware, network, external model, installation or commit. The only checkout edit is this report.
- **135 stock tests passed** in separate runs. All 47 old-report tests, 6 printer tests without services, 11 other-order tests, 42 change tests and 29 start tests. I also ran the focused replays above with the CLI or Runner and World. The devices and time were simulated. In 1 and the camera case I passed the foreign result through a real Printer.feed and carried its flag into World. I tested small changes only in the copy. For 1, moving the final check after close kept both replies and the next still at HANDS OFF. It does not cancel an external order. The person must still pull the plug.
- I found no further failure from one old, lost or doubled reply, one restart or one switch in those tests. No claim about arbitrary replay of a complete outgoing command. The design relies on an ordered USB stream and one publication at QoS 0. In four otherwise good rows, a false no at clean or bare stopped the queue, and correct answers printed on clean plates. A dirty blank or loose part plus a false yes takes two events. The printer's marker cannot establish cleanliness.
- Keep the two complete reports, switch history, reach, direct checks before dispatch, and the three open-order records. Removing before and over was sound. A single agreed busy result can serve both uses at runner.py:363-365 when both are needed in that iteration. No new state machine is needed.
- Hardware is unchanged. I checked the saved clearances, force runs, print list and procedures. 62 pieces, about 2.1 kg. I recalculated the switch window for 100 combinations of 3 to 6 places, 274 to 278 mm plates and 9 to 13 mm lips. With six places and 276 mm, the minimum was 3.5 mm. At 274 all five failed. Keep the measured checks before buying, the tape test and testing the full row after extension. I found no new reason to redraw a part.
- The nine purchase lines total $95.23 with the existing UNO, $97.23 with a separate $2 adapter. Tax, shipping and pack contents still determine whether the base fits $100 delivered. Extensions cost extra. I did not check live prices.
- Only hardware can settle actual homing and bare-bed contact, command acceptance and timing, the broadcast of other orders, heated bond, peel, landing, marker response and camera coverage. No unattended release.

## Verdict

| Stage | Ready? |
|---|---|
| (a) MEASURE as written | No to powered use until 1 to 4 are addressed. Passive sizes and sag can proceed. Include 5 before trials. |
| (b) Buying and printing after a safe go | **Ready to print: yes** for the four-job base with measured checks passed and delivered parts within $100. |
| (c) Supervised TEST_PLAN | Yes to isolated bench steps 1 to 3. No to the powered printer sequence until 1 to 4 are fixed and replayed. |
| (d) More plates | Yes to the modular hardware through seven jobs under the measured limits and retests. Same control conditions for use. |

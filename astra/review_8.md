0 MUST, 1 SHOULD, 0 COULD.

# System review 8 of 07ebc07

Ready to print: yes. All five points from review 7 are closed. I found one further route to a false AT REST in c1c629f. The repair in 07ebc07 holds. The remaining point concerns the ladder.

## SHOULD 1. A ladder order can still go out after the warning

`control/x1cqueue/change.py:79-83,145-148`, `control/x1cqueue/board.py:51-55`

Reproduced with one order from another program. After the last check in `heed`, the USB sender still has to build its line and checksum. I let the real `Printer.feed` finish on a second thread when `Board.go` entered the checksum. The trace recorded the warning, then the USB move, then X 0.20 s later. This happened at hook, grip, out, feed and park. The board model moved 3.52 mm, or 1.60 mm at grip.

In a separate full exchange, the other program ordered Z100 at feed. The bed went from Z245 to Z243 as the ladder went from 324.6 to 321.0 mm. Both moved together. The queue stopped, kept the other order and said HANDS OFF. No contact or wrong start in this replay. I forced the timing. This is before the USB write, separate from the time after handing a message to paho.

Smallest repair. Prepare the line first. For ladder moves during a change, check `printer.alone()` and hand the line to USB under the listener lock. Release before waiting for the reply. Always allow stop and look. In the copy this blocked all five movement commands. X still went out in all five. The write itself has a one-second timeout, so keep the reply wait outside the lock.

## Repaired during review 8

`control/x1cqueue/runner.py:39-43`, `control/x1cqueue/__main__.py:109,120,225`

Reproduced in c1c629f. One injected I/O error in the file lookup used by Python's generic `exists` made an existing queue look new. I used the standard Python implementation with a failing `stat` in the copy. I did not cause a real disk failure.

With a start due in 25 s, I said `no` just after dispatch. Saving the HANDS OFF note wrote an empty queue over the pending job. At 26.08 s `still` said AT REST. I removed the simulated plate. The job began at 46.08 s on no plate. The same failure affected `trial`. After Ctrl+C during `bed 245`, it could erase marker 201 at Z122.

07ebc07 reads directly and catches only FileNotFoundError. In the same nine replays, the six starts stayed pending and began on clean plates. All three bed moves kept their marker until Z245.

I then failed the actual file open once in each of nine runs. During advice this gave HANDS OFF. During the note it left the saved order intact. On entry to `still` it returned an error without clearance. No order was lost.

## Review 7

| Point | Result |
|---|---|
| 1. Printer dispatch | Closed. The warning during JSON encoding prevented all three sends, bed at 1.84 s, run at 21.08 s and trial at 4.20 s. |
| 2. Conflicting stop advice | Closed. The warning at 5.20 s was followed by HANDS OFF only. SIGINT during the final question or close kept the order for the next `still`. |
| 3. Ctrl+C before the first board reply | Closed. Interrupted 40 ms into feed. The ladder stopped at 324.18 mm from 324.60 and stayed there. |
| 4. MEASURE B6 | Closed. With the Studio jog delayed 40 s, `still` kept hands off at Z150. After I saw it stop at Z160 at 46.48 s, I used `closed` then `still`. With no jog, `off` refused until the simulated power cycle. The next `bed` required homing. |
| 5. Depth | Closed. In 100 combinations the printed depth matched the end of the moving rail to rounding. Maximum overhang was 34.8 mm. |

## Other checks

On 07ebc07, 247 stock tests passed across changes, disk, board, dimensions and 33 tests of other orders. All 97 tests of other orders passed on c1c629f. The independent thread test on 07ebc07 found no printer send after a warning in 30,000 attempts. I found no further false AT REST, wrong `ok`, lost order or wrong start by this queue.

A different program can itself start a job on the bare bed. In the earlier camera replay it did so when I ignored the immediate warning. The queue sent no start. Keep the rule of one operator and the power plug within reach.

## Verdict

| Stage | Ready? |
|---|---|
| (a) MEASURE | Yes, including the powered steps. |
| (b) Buying and printing after a go | Yes. The four-job base totals $95.23 with the existing UNO, before unconfirmed delivery costs and tax. Check the delivered basket against $100. |
| (c) Supervised TEST_PLAN | Yes, in order. Keep exclusive control and stay beside the machine. |
| (d) Extension | Yes, through seven jobs with plates at least 276 mm long and the stated track checks. Extra plates and track hardware cost more. |

This was a review of the design and simulated behavior. No printer, board, camera or outside service was contacted. No unattended use is cleared.

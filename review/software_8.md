# Review 8, software and procedures (commit 8270a61)

**0 MUST, 2 SHOULD, 4 COULD.** The repairs of round 11 do what Astra asked for: grip and peel, the track, the pull test, the heights. The new rule "time alone cancels no order" holds through timeout, restart, `no`, crash and `remove`. It has two holes, both in the few lines of `_watch` that decide about a start whose beginning nobody has seen. One forgets an order too early, the other never lets go of a print that is long finished. One rule for both repairs them, and I have tried it.

Experiments in a temporary copy (`Temp/x1clite-review-software8/control/tests/probe.py`, `test_probe2.py`). No printer, no board, no service, nothing changed but this file.

## SHOULD

### 1. A print that began and ended while no `run` was watching stays "may begin at any moment" for ever
`control/x1cqueue/runner.py:338` (`_watch`), `docs/OPERATION.md`, "When it stops", second point

- `_watch` accepts "our name, FINISH" of a job that it has not seen going on only if the printer was silent for more than 60 s **in this same run** (`deaf > 60`). `settled` would accept it after one minute, but `run` asks `settled` only when no job is active, and a queue job stays active.
- Two ordinary ways into it, both replayed:
  - The start comes after 400 s. `run` stopped after four minutes, as it should. The print then begins, ends well, the printer says FINISH with our name. The person types plain `run`, as OPERATION says.
  - `run` is ended (Ctrl+C, crash, computer restarted) in the seconds between the order and the first "PREPARE". The print runs to its end.
- What happens then, each time, also an hour and two hours later: four minutes of waiting, then "the printer did not start the job within 4 min (state FINISH ...). It may still do so at any moment", and "HANDS OFF, the plate stays where it is".

| Command, with the finished print on the bed | Answer |
|---|---|
| `run` | "did not start the job", every time, after 241 s |
| `run --clean`, `bed 175`, `exchange` | "still marked as printing: plain `run` finds out, or `remove 1` gives it up" |
| `remove 1` | refused: "nobody has seen it begin. HANDS OFF" |
| `off` | refused until the printer has been switched off at its plug; then it has to be homed, for which the print must come off first |
| `off --sure` | works |

- Nobody is hurt and no print is lost, and there is a way out. But all the texts say something false, and they send the person round in a circle. A warning that is plainly false is a warning that is ignored the next time.
- **Smallest repair:** see finding 2, the same lines. In OPERATION, one sentence: "`run` watches for four minutes each time; if the print has begun or ended in the meantime, start it again."

### 2. The printer's new name with its old state still fools `_watch`: the order is forgotten seconds before the print begins
`control/x1cqueue/runner.py:338` (`deaf > 60`), `:341` (`now - t0 > 30`)

- `settled` knows this case ("A first report may still join the new name to the old state: over has to last a minute"). `_watch` does not. It believes one single report. In my replays the new name shows 3 s before the new state; how long this takes on a real X1C, and whether it happens at all, I do not know.

| State before | Start comes | Fault | What the queue does |
|---|---|---|---|
| FAILED (last print cancelled) | 40 s late | none | "the print failed or was cancelled", job `failed`, `pending` empty, "The printer says that no job is running". Three seconds later it prints |
| the same with `trial` (MEASURE B 8: cancel, then the next trial) | 40 s late | none | the same |
| FINISH | when the network is back | 70 s without network from the order on | job `printed`, "**queue is empty**", no warning at all. Three seconds later it prints |
| FINISH, a second job waiting | the same | the same | job 1 `printed`, then a stop: "the printer is busy: PREPARE" |

- An outage of 70 s is short enough for the connection to survive. The order then goes out late, with our question for the status directly behind it: that is just the moment in which such a mixed report is likely.
- Why not a MUST: in the first two rows the text still says "touch nothing before bed and ladder have stood still for a minute", and the print begins within that minute. In the third row there is no such text, but it needs the outage and the mixed report together. No second order goes out in any of them, and the ladder does not move.
- **Smallest repair for 1 and 2, tried in the copy:** no `deaf`, no 30 s. Remember since when our name has been shown as over without a break, and believe it after 60 s, exactly as `settled` does:

```
over = (over or now) if ours and g in ('FINISH', 'FAILED') else None
if g == 'FINISH' and not e and not job['seen'] and over is not None and now - over > 60: ... job_seen=True, pending=''
if ours and g == 'FAILED' and (job['seen'] or now - over > 60): s._end(...)
```

  With it all seven late starts that I replayed end as `printed`, with the queue watching to the end, and both cases of finding 1 are settled by plain `run` after 61 s. `test_start.py`, `test_cli.py` and `test_lost.py` pass unchanged. Please add one test for each finding; the ones there use `settled` or a state without a change.

## COULD

### 3. The messages point to `remove`, and `remove` refuses
`control/x1cqueue/__main__.py:147, 159`, `runner.py:127`. As long as a start is pending, `bed`, `exchange` and `run --clean` answer "or `remove 1` gives it up". Typed, it says HANDS OFF. If `pending` is this job, say `UNSEEN + OFF` at once, as for a trial. Also: after `off --sure` the answer says "the bed's height is unknown now", although `--sure` is meant for a printer that says it knows it.

### 4. TEST_PLAN 2b: "the back of both teeth" has two answers, 6 and 12 mm
`docs/TEST_PLAN.md`, step 2b; `cad/parts.py:278`. The teeth lean. Their side toward the printer is upright only from 9 to 20 mm above the lower ledges (about 105 to 115 mm above the table); from there it slants 6.3 mm outward to the tip. From the line of the posts I calculate 6.0 at the upright part (the 6.1 of the text) and 12.3 at the tip, which is where a caliper from above arrives first. Whoever reads 12 is told that "the teeth stand too far out, whatever the gap says", and moves a switch that sits right. Add: "measured at the lower, upright part, 105 to 115 mm above the table, not at the tip". The straight edge has to be at least 275 mm long; the stick of MEASURE C (280 mm) will do if it is straight. BUILD's list of tools has neither.

### 5. TEST_PLAN 6: the gap cannot be looked at with the one command that is allowed
`docs/TEST_PLAN.md`, step 6. If the holder of `in` follows the front bar, "its gap of 2b" has to stay between 2.0 and 3.0. The gap is measured with the ladder at `in`, that is after `ladder in --alone`. The step allows only "the command of 2b" at the printer, which ends at `park`. Add `ladder in --alone` to it, in the same situation (no plate on the lower level, `bed 100`), 12 V plug out while the hand with the caliper is there, and the ladder back to `park` by hand.

### 6. TEST_PLAN 8: "`bed 100` refused: not homed" is true for one of the three questions
Replayed, printer switched off and on while the question is open, then the question answered:

| Question | `exchange` | `bed 100` before and after `off` |
|---|---|---|
| begin | stops, "no longer knows its last job" | refused, "not homed", as written |
| bare | stops at "low", the same reason | refused, but with "a plate change has stopped in the middle". `bed 175` says "not homed" |
| clean | ends with `ok` (nothing is ordered after it) | refused, "not homed" |

All three are safe. Say in the step at which question to do it (`bare` is the interesting one), and take `bed 175` for the proof.

## The rest of round 11, checked
- **`pending`.** It is on the disk before the order goes out. Crash or Ctrl+C after the order: it stays. Refused by the printer: cleared. `_still` stops before the order, or `no` in the last look: cleared, job waits again. Disk full while writing: no order goes out. Restart, `run --clean`, `trial`, `bed --empty`, `exchange`, `ladder --alone`, `remove`: all refuse. A crash in the second between the note and the order costs a needless switching off; that is the right side to err on.
- **`off`** is refused while the printer knows its height, and taken after it was off. Afterwards the way back in OPERATION works in the order written (homed, `bed 175`, `run --clean`).
- **Grip and peel as one question, HOLD 30 s:** I found no stop without a reason. A status that takes 0, 1, 2 or 4 s each time: two jobs with a change run through. One whole lost answer (20 s) at "peel": goes through. Two in a row: stops after 43 s, rightly. A network that needs 6 s for each answer is stopped earlier, before the first start ("too slowly for a start"), so it never comes as far as the grip.
- **MEASURE C.** Can be done as written, with the things named. Batten 122 mm, 13 to 35 mm in front, at most 55 mm inward (the rib begins at 62): agree with `params.py`. No clamp, and a way to see a joint that has crept.
- **MEASURE, table.** Names and numbers agree with `params.py`; 320 mm for the door is 319.65. `bed 150 300`, `bed 150 60`, `trial`, the cancelled print: the commands exist and do that.
- **BUILD 5.** Tape above, none below: clear now.
- **BUILD 7.4.** The order works (home, plate, 100, 150, 175). 40.0 = `LIP_OUT` + 30, y = 0 is a plate at its stops, the post ends at y = 0. A caliper reaches it: the top of the post is about 20 mm above the strip there, the jaws are longer. Sideways and lengthwise do not disturb each other.
- **TEST_PLAN 2b, 3, 5, 9.** The gap window 2.0 to 3.0 gives 5.5 to 6.5 at the teeth, inside the 5.3 to 6.5 asked for. 50.8 by the drawing lies inside 47 to 54. The rest for the blank in step 3 comes before the hand. Step 5 leads out again after the `no` at "grip".
- **Numbers.** `python params.py` prints the heights, marks (354 to 406, 669 to 721, 983 to 988), 102 and 122 mm that the documents name. `HOLDS` and the grip of 8 mm are the same in `logic.h`, `changer.py`, `change.py`. BOM: 95.23, and 99.43 with a copy of the UNO: right.
- **Tests, in the copy:** all files of `control/tests` but one, 859 tests, passed. Not run: `test_uno.py` (needs the compiled firmware); I compared the changed constants in `logic.h` and `changer.py` by reading. I did not repeat `check.py` or any simulation.

## Only a measurement can tell
- Whether the X1C ever shows the new name with the old state, and for how long. MEASURE B 5 could note it at no cost.
- How many seconds pass from the order to "PREPARE" with a large file.
- Whether the printer, switched on again after a start that never came, asks whether to go on with a print. OPERATION has the answer ready.

## Is it more complicated than it has to be?
`_watch` and `settled` answer the same question ("has this order come to its end?") with three different rules: 60 s of silence, 30 s since the order, 60 s of "over". That is where both findings come from. One rule is shorter and right. Otherwise I would take nothing away. It meets the request: under $100 by the prices named (delivery not shown, and BOM says so), more plates without new electronics, Astra as a witness, somebody in the room.

## Verdict
- **(a) Measuring: yes.** Repair 1 and 2 first (three lines): `trial` uses the same code, and MEASURE B 8 is a cancelled print followed by a new trial.
- **(b) Buying and printing after a "go": yes.** Nothing here changes a part.
- **(c) Supervised tests: yes,** after 1 and 2, in the order of TEST_PLAN; 4 and 5 are best put in before steps 2b and 6. Running unattended is not released, and that is right.

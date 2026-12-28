0 MUST, 0 SHOULD, 3 COULD.

# Review 14: software and procedures, state 6ec2fa3

The repair of Astra's review 7 is right. All five points are closed as far as software can close them. The new lock never blocked, the wider stop handler does no harm, and one place now says what a stop means for hands. I found no single fault that gives a wrong AT REST or `ok`, or that loses an order which was heard. Three small things are left. Number 1 is the only one that is worth a change in the program.

I worked in a temporary copy. No printer, board, camera or outside service. In the project only this file is new.

## COULD

### 1. If the queue's file cannot be read while a command ends, the answer says nothing about hands
`control/x1cqueue/__main__.py:108`, promised in `__main__.py:104` ("it is said all the same")

**How it happens.** `Store(HOME).ordered()` reads `queue.json`. If that fails, the exception leaves `ending`, and `main` puts it in the place of the whole answer. Reproduced in two ways:

| Fault | Answer | Note in `status` |
|---|---|---|
| reading fails once, after a "no" in `run` | `{"error": "[Errno 13] locked"}`: no `now`, and the reason of the stop is gone from the answer (it is still on the disk as `halt`) | the old one, "waiting for an answer" |
| reading fails during all of `ending`, and another program has ordered a print | the same. The order could not be written down, and the next `still` says AT REST | the old one |

**Faults needed.** One for a missing word, which is not a wrong word. Two for the AT REST: the order and the disk. There the listener has already given its warning with "plug". It is rare: the program tries for 3 seconds before it gives up on a locked file. It counts a little more since this commit, because before it `Runner.run` had said its own word first.

**Smallest repair** (tried in the copy, both cases then answer HANDS OFF, and the reason of the stop stays):

```python
            try: out['now'] = hands(p, *Store(HOME).ordered())
            except (OSError, ValueError) as e: out['now'] = 'HANDS OFF. What is still open cannot be read (%s). "python -m x1cqueue still" tells you' % e
```

This cannot save an order that no disk takes. I would add nothing for that.

### 2. "Nothing can be heard in between" is not quite true
`control/x1cqueue/printer.py:58` (comment), `review/HISTORY.md`, round 22

**How it happens.** With the real paho, `publish` only puts the message into a list. The listening thread itself sends it a moment later, and it reads before it writes. So it can still hear another program's order, give the warning, and then send ours. Reproduced with the real library: I made both meet on purpose 4000 times. In 2265 of them the warning came first and our order went out after it. The time between was 0.1 ms in the middle and 1.0 ms at most. 33 times ours was refused in time.

**Faults needed.** One, the other program's order in just that millisecond. I do not call it more than COULD. The answer that we hear needs a while over the network, and an order that the printer has accepted in that time can be heard by nobody. That gap is there with any program and is not smaller. What follows is covered: warning with "plug" at once, the watch stops, the order stays open on the disk. Keeping other programs away (OPERATION, "One hand on the printer") and the printer's own look at the plate are the real protection.

**Smallest repair.** Words only: "nothing is heard between the last look and handing it to the library. What the printer accepts while its answer is on the way cannot be seen by anybody." No new code. The lock is right and costs nothing.

### 3. `status` keeps an old HANDS OFF after `closed`, and an old question after Ctrl+C
`control/x1cqueue/runner.py:424-428` (`closed`), `429-436` (`off`), `__main__.py:117-119`

After `closed` was accepted, `status` still shows "HANDS OFF ... Another program has given the printer an order", until `still` or the next move. Reproduced for `closed`, read in the code for `off`. After a Ctrl+C at a question, `status` still shows that question under `ask`, although nothing runs any more (reproduced, it was so before this commit).

**Faults needed.** None. Both are wrong on the safe side, and `closed` itself sends the person to `still`. **Smallest repair:** `note=q._fresh()` in the two `q.set(...)` lines. It can also stay as it is.

## Your questions

### Can the lock around `publish` block?
No. In threaded mode `publish` never touches the network: it appends to a list and wakes the listening thread. Nobody holds a lock of the library while waiting for ours, and `on_connect` (listening thread) takes ours only for that moment. Measured with the real paho 2.2.0 at the broker of the tests:

| Situation | Slowest `_pub` | What else |
|---|---|---|
| 4000 orders, each against one of another program | 6 ms | every one heard |
| broker stops reading, 8000 questions of 400 bytes, 7620 wait inside paho | 9 ms | another program's order is heard after 0.9 ms, ours is refused |
| connection cut 30 times in 35 s, three threads at work (13291 orders, 3012 reports) | 21 ms | no thread hangs, it comes back |
| printer takes the connection, TLS never answers | 0.2 ms | |

(Two threads on the broker's side of one TLS connection crash Python 3.12. My rig therefore sends everything from one thread. The program is not concerned: after connecting, only paho's thread uses its connection.)

**Closing** takes 1.0 s as a rule, 3.6 s against a printer that never answers TLS. It took 57 s when thousands of messages waited in a full buffer, and Ctrl+C is ignored then. This program sends a few hundred bytes every few seconds, so its buffer does not fill. The ladder has been stopped before the closing begins. Nothing to do.

**Other threads.** `listen` only reads the queue's file and writes notes of its own. The log takes a line without waiting. I found no harmful race.

### Does the wider stop handler in `travel` do harm?
No. I put a Ctrl+C or a "no" at each of the first 13 moments around the order, for five ways of the ladder, and combined that with: order lost once, lost twice, carried out without an answer, given twice, refused, cable out.
- With the cable in, the ladder stood at once in every case.
- With the cable out it ran on for up to 74 mm. That is the board's own 3 s, as before.
- A "no" before the order sends nothing at all.
- A stop after a refusal does nothing to a ladder that stands: in `logic.h` X without a goal changes nothing, so the motor also keeps holding after "grip".
- Slow USB (by the code): at most one more second for the answer to the stop, and the stop itself is on its way by then. With the cable out the program tries to open the port again, about 6 s. Opening restarts the board, which stops the ladder as well.

### `ending` and the note
- After `exchange --steps`, ended by Ctrl+C at each of 8 questions, note and answer were the same words, and an AT REST from before was gone.
- **The process dies before `ending`:** I ended it there at each of the three questions of `exchange`, with an old AT REST and an old HANDS OFF as the note. `status` then shows "waiting for an answer", with the reason under `halt` and the step under `phase`. The old word never came back, because every way to a first movement writes a new note before it. Open moves, starts and orders of others are on the disk by then.
- With a silent printer the word comes when the question to it has timed out, about 20 s (by the code). `STOP` stands in the window at once.

### One fault
- Real `main`, real `Printer`, real paho, one order of another program and, in half of the runs, a real Ctrl+C at a random moment of `bed 150`: 16 sessions, the order was heard in 15. In all 15: HANDS OFF, written down, and the next `still` HANDS OFF.
- If the other order is heard between the last look (`_still`) and `_pub`, our start is refused and nothing goes out. The job is then marked `failed` instead of `waiting`, and has to be added again. Safe, and the reason is told. Leave it.
- I looked again at lost, late, doubled and old messages with the project's own tests (below), and found nothing new.

### Texts and numbers
- MEASURE B 6: now in the right order. The way out when the jog never comes (plug, then `off`) agrees with the program: `off` wants a printer that is not homed, and step 7 will then ask for homing.
- BOM, 4 cm: right. For 3 to 6 places and lips of 9 to 13 mm `params.py` gives 1025 to 1974 mm for the ladder. That is at most 2.9 cm more than the table, and 3.5 cm more than the real end of the wall. The formula is the same as `RAIL_END` in `parts.py`.

### What can be taken out?
Nothing that I would touch now. The second question about hands was the last piece that did the same work twice. The look for others in `_still` seems to repeat the one in `_pub`, but it is what keeps a job `waiting` instead of `failed`.

## Tests that I ran
Copy of 6ec2fa3, all passed: `test_other` 96, `test_printer` 44, `test_cli` 60, `test_change` 148, `test_no` 29, `test_disk` 26, `test_guard` 96, `test_lost` 61, `test_any_moment` 108, `test_answers` 53, `test_numbers` 3, `test_board` 36, `test_queue` 32, `test_start` 86, `test_old_reports` 47 (in parts, the computer was busy).
With the repair of finding 1: `test_cli` 60 `test_disk` 26 and 17 of `test_other` (the ones about the end of a command) passed.
Not run: `test_uno` (as told), `test_files`.

## Only the real printer can tell
As in review 13: whether it answers our own start a second time under another number, and how long an accepted order can wait before it is carried out.

## Verdict
- **(a) Measuring:** yes, now, also with powered parts.
- **(b) Buying and printing after a "go":** yes. Nothing here touches a part.
- **(c) Supervised tests:** yes, all steps in their order.

None of the three findings has to be repaired first. Number 1 is two lines and needs no further review round.

# Review 11: software and procedures, state b7b47fe

**1 MUST, 1 SHOULD, 3 COULD.**

**The class of single-message faults is closed for AT REST, `move` and `pending`.** I listed every place that believes something from outside (table below) and replayed 7128 sessions with the real CLI, real `Printer` and one fault each (in the sets `trial` and `bed` not every fault was reached). No late, doubled, lost, refused or old message made the program say AT REST or `ok`, or forget an order of its own, while a move or a start was still to come. Two things are left. **An order of another program**: the queue sees it, and then forgets it (finding 1). And the list of jobs: one old message can mark a running job failed, if the X1C sends parts of reports (finding 2; the answer is HANDS OFF then).

Work was done in a temporary copy. No printer, board, camera or outside service. Nothing else in the project was changed.

## MUST

### 1. An order of another program is seen, then answered with AT REST, or forgotten before the next change
`control/x1cqueue/printer.py:209-228` (`hands` never looks at `foreign`), `runner.py:285,289` (`forget` after one question), `runner.py:251` with `change.py:111` (first plate: forgotten without a word)

One fault in each case: one second user gives the printer one order. The printer's answer reaches us, so the program knows.

**a) AT REST while it comes.** I sent one order of a second program in the middle of a change.

| Moment, order | The queue stops because | `now`, and `still` right after it | Truth |
|---|---|---|---|
| "feed", bed to Z20 | "another program has given the printer an order" | AT REST, "every move of the bed that was ordered has been seen to end" | bed at Z242, on its way up |
| "out", the same | the same | AT REST | bed on its way up |
| "low", the same | the same | HANDS OFF (our own move), then `still` says AT REST | bed on its way up |
| "hook", or the look before a start: a print | the same (`project_file`) | AT REST | the print begins 30 s later |

OPERATION says "as long as it does not say AT REST, keep your hands out", and then sends the person to the finished plate. A print that begins homes the bed under their hands. Without the stop, a print started at the printer's **screen** while the bed cools gives the same: new name, old state for 25 s, "somebody else used the printer", AT REST.

**b) The change goes on.** The bed cools after print 1. Another program's print is accepted, and begins 90 s later. The queue writes one line into its log and asks the ordinary "begin", whose text does not mention it. The person sees a machine at rest and says ok. The bed and the ladder start, then the other print begins **with the ladder at 0 mm, inside the chamber**; with 130 s the ladder stands at 324 mm and the bed is bare. With 40 s it stops in time. With Astra as the witness it is the same. While the first "begin" of a row is open, the order is not even logged. For its own start the queue assumes that it "may begin at any moment, also after a long time"; for this one it does not. HISTORY, "Known", says that an order of another program is noticed and stops the ladder. That is true, but it ends there. The test `test_an_order_of_another_program_before_the_change...` uses only `gcode_line`, never a start.

**Smallest repair**, about ten lines, tried in a copy:
1. When the queue stops and `foreign` is set, write it into `queue.json`, like `move`. `hands` begins with: if `foreign`, HANDS OFF, with the name of the order. `settled` refuses as well, and `off` clears it.
2. In `_change` and `_begin`: `foreign == 'project_file'` stops the queue. A `gcode_line` may stay as it is: a person looks, and the empty move with our own marker waits behind it.
3. A gentler way out than the plug, by a person's word ("I have ended the other program, and seen its print or move end"). It is needed because a late answer to an order of our own earlier run also counts as `foreign`, and because MEASURE B 6 provokes such an order on purpose.
4. AT REST should claim only what it knows: every move that **this queue** has ordered. Then the line about the screen in OPERATION, "When it stops": after "somebody else used the printer", look at the screen for two minutes first.

With 1 and 2 all false AT REST and all collisions of a) and b) that come from another program were gone, and the four tests of `another_program` pass. The screen case needs 4.

## SHOULD

### 2. One old message is believed for up to five minutes if the X1C sends parts of reports
`printer.py:83` (300), `runner.py:367,377-378`. Nobody has shown yet whether it sends complete reports or parts. With parts, an old piece stays in the merged status until the next complete report, and `report` asks for one only after 300 s. `_watch` gives up earlier, after 120 s or 240 s. Reproduced, one fault each:
- While a print runs, one old piece with `gcode_state` IDLE or an empty `subtask_name`: after 120 s the job is marked **failed**, "the printer no longer says what it is doing", while it prints (9 of 169 sessions with prints of 260 s).
- After a start, one old complete report with the old name: after 240 s "the printer did not start the job within 4 min (state RUNNING ...)", while it prints (3 of 124).

The answer is HANDS OFF each time, so nobody is harmed, but the row ends and the list is wrong. **Repair: 60 instead of 300.** With that one number all 293 sessions of these two sets went through without a stop. With complete reports every second nothing changes.

## COULD

### 3. `status` can show an AT REST that is over
`runner.py:146,155`, `__main__.py:105`. AT REST is kept as the note. `bed Z` does not touch the note, so `status` in a second window shows `move: 201` and the note "AT REST ..." side by side while the bed moves (reproduced). OPERATION does say "for the moment in which it stopped". Repair: `Store.moving` clears the note when a move goes out.

### 4. `before`, `over` and `gone` could go
`runner.py:269,362-363,404-407,419,421`. They settle a print that began and ended while nobody watched, but only if the state before was IDLE or FAILED. From the second print of a row on it is always FINISH, and then `seen` is needed anyway. They are the hardest rule to understand, and rounds 12, 13, 15 and 17 each repaired something in them. Without them (`over` always false in a copy): normal rows, 100 trials and 60 killed runs gave the same results, and only tests that ask for exactly this rule failed. Price: after a restart in the first print since switching on, a person types `seen` once. If you keep them, nothing is unsafe.

### 5. Where the new refilling test stands
`docs/TEST_PLAN.md:14`. The new instruction ("At the end once more, loaded the way you will refill later") stands under "Passed when", behind seven conditions. It is something to do, so move it to "What". On the base track "half of the blanks" is one or two; the blank that was taken away can be the new one.

## What is believed, and how many faults make it wrong
"Agreed": two complete reports, each asked for after the one before, after a first hint.

| What happens | On whose word | Faults |
|---|---|---|
| `move` cleared: end of a move (`printer.py:201`), or later (`runner.py:412`) | own marker, agreed | 2 old reports; markers repeat only after six moves |
| `move` or `pending` cleared: refused | answer with our own number **and** command | 2 (needs the same random number) |
| `move` or `pending` cleared: nothing was sent (`printer.py:182`, `runner.py:319,322`) | the program itself | none possible from outside |
| `pending` cleared: it prints, or it is over | new name and BUSY, or another state than before, agreed | 2 |
| `pending` cleared: `seen` | a person, and the name agreed | **1 wrong word** |
| `move` and `pending` cleared: `off` | a person, and "not homed" in both of two reports | 2; with `--sure` **1 wrong word**, on purpose |
| job "printed" | seen going on, then FINISH agreed | 2 |
| job "failed" | FAILED or another name, agreed | 2 |
| job "failed": the printer makes no sense for 120 s | the merged status | **1** if it sends parts: finding 2 |
| no "begin" with a camera | BUSY agreed, at most 5 minutes old | 2 |
| bed cold enough | two single reports (`_cool`, `Change.run`) | 2 |
| bed moves, ladder moves, print starts | the last complete report (state, name, marker, homed), then the board, then "no" | 2 (somebody interferes **and** an old report hides it); **1** for another program's start: finding 1 |
| ladder has moved, plate is there | board: number of the line, restart count, switch counts, way in mm | 2 |
| ok to a question | number, one minute, never repeated | 1 wrong word; "bare" and "clean" also need the switches |
| AT REST | nothing open, idle three times | 2 for our own orders; **1** for others: finding 1 |
| all of it after a restart | `queue.json`, written before each order | 1: somebody deletes or restores the file |

A network that stands still and then delivers everything at once is one fault with many old reports, so "two agreeing reports" can both be old then. It does no harm: they come in order, a report from before our order cannot show its marker or its name as printing, and a new start of the program has a new connection.

## How I tested
- `feed`, `fresh`, `report`, `agreed`, `_pub`, `_ack`, `moves` and the whole CLI are the real ones, in virtual time, over a made-up connection with its own delay. A person follows OPERATION: `run`, `still` until AT REST, then hands in and the plate off, `run --clean`; after nine times HANDS OFF the plug and `off`. The world knows the truth at every AT REST, `ok`, cleared `move` or `pending`, and every job marked printed or failed. It also checks the plate under every print.
- Before use I broke the rule on purpose (one report instead of two): the harness found wrong verdicts at once.

| Fault | Sessions with it | Went through | False AT REST, `ok`, `move`, `pending` or plate |
|---|---|---|---|
| answer to an order lost, 3 to 200 s late, or doubled | 156 | 156 | 0 |
| order lost, refused, or carried out 2 to 400 s late | 167 | 81 | 0 |
| request for a report lost or late | 113 | 113 | 0 |
| one report lost, late or doubled | 1491 | 1459 | 0 |
| one old complete report, 3 to 330 s old | 1368 | 1269 | 0 |
| one old piece (state, name, marker, homed, error, temperature) | 1358 | 1244 | 0 (9 jobs wrongly failed: finding 2) |
| a refusal of an earlier program, or without a name | 963 | 840 | 0 |
| network stands still for 4 to 180 s, then delivers all | 672 | 631 | 0 |
| `trial`, and four `bed` in a row, each followed by `still` | 540, a fault reached in 298 | | 0 |
| `run` killed or Ctrl+C at a random moment, then the next `run` | 300 | 299 (one needed the plug) | 0 |

  Each set ran with several printers: start after 3 to 90 s, the new name up to 60 s before the new state, complete or partial reports, person or camera. "Went through" means without a stop; all others stopped and said so.
- The project's own tests in the copy: `test_board`, `test_lost`, `test_any_moment`, `test_no`, `test_numbers`: 237 passed.
- Not covered: a second copy of an **order** (absolute moves would send the bed back; QoS 0 over one connection does not do that), and real timing.

## Is it still simple enough?
Just. The rules are many. The rule of two reports is needed (without it my replay found wrong verdicts), and I found nothing to drop without a loss except finding 4. **A good row runs without a needless stop:** with delays of 0.05, 2 and 5 s, complete or partial reports, person or camera, there were two prints, the expected questions and no stop. Lost or late answers and lost requests never stop a row. One old report stops the row in 7 of 100 cases, by design (one report is enough to stop, two are needed to go on), and over a normal connection it does not happen. Since round 13 each repair added a rule for one more path; after finding 1 I would add no more.

## The changed sentences
- **OPERATION, refilling:** right and clear. `params.py` prints both numbers for each place, measured from the outer end, as the text says.
- **TEST_PLAN 3:** right in substance (finding 5). **TEST_PLAN 2 and 9, BUILD 6.9:** 80 N now means the same in all of them and in "Your own limits". 40 N too.
- **BOM, "More plates":** true. I ran `params.py` for six places, lips of 9 to 13 mm: with 274 mm all five say NO GO, with 275 mm two of five, with 276 and 277 mm none.

## Only the real printer can tell
Does it send complete reports or parts? Does it answer another program's order to everybody (MEASURE B 6), also a start from the slicer? How long after "accepted" does a print begin, and does the new name come before the new state? Does it ever repeat an answer?

## Verdict
- **(a) Measuring: yes.** Connect a second program only for MEASURE B 6, and close it again. After "another program ..." do not trust AT REST until finding 1 is repaired.
- **(b) Buying and printing after a "go": yes.** Nothing here changes a part.
- **(c) Supervised tests:** TEST_PLAN 1 to 3 (table, no printer): **yes, now. From step 4 on: after the repair of finding 1**, with a replay of a second program's start at every step. Take the one number of finding 2 along.

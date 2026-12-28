1 MUST, 0 SHOULD, 2 COULD.

# Review 13: software and procedures, state 9a8203d

The four repairs of Astra's review 6 are right, and three of them are complete. The first one (`ending`) has one gap left, at exactly the kind of moment this review was asked to look at: **one Ctrl+C in the second in which the connection closes.** It is repaired by writing the order down before the closing as well as after it. I tried that in a copy. Nothing else serious was found.

I worked in a temporary copy. No printer, board, camera or outside service. In the project only this file is new.

## MUST

### 1. Ctrl+C while a command ends: the order of another program is lost, and the next `still` says AT REST
`control/x1cqueue/__main__.py:103-108` (`ending`), `control/x1cqueue/printer.py:54` (`close`); `__main__.py:5` promises "Ctrl+C is safe at any time".

**How it happens.** Another program orders a print during `exchange`, `bed` or `trial`. The listener hears it and tells the person at once. The main thread stops by itself and goes to `ending`. There the order is still only in memory: it is written down after `p.close()`. Closing waits for the listening thread, and with the real paho library that takes **1.0 s**. A Ctrl+C in this second ends `close` with KeyboardInterrupt. That is caught neither by `except OSError` there nor before line 108, so:
- the order is not written down;
- the answer is only "stopped: by you ...", without `now`;
- `still`, which the documents prescribe next, answers **AT REST** while the other print is still to come.

Pressing Ctrl+C is what a person may well do on reading the sudden warning, and it falls into that second:

| Command (one order, **one** Ctrl+C) | Ctrl+C so long after the warning | Written down | Next `still` |
|---|---|---|---|
| `bed 245`, bed moving | 0.1 to 0.5 s | nothing | AT REST |
| `exchange`, 20 s after its begin | 0.5 to 0.9 s | nothing | AT REST |
| `exchange`, 60 s after its begin (in the middle of the change) | 0.1 to 0.5 s | nothing | AT REST |
| `trial`, start not yet seen | 0.7 to 1.1 s | nothing | AT REST |
| `run`, before the print | any | yes: `Runner.run` writes it before `ending` | HANDS OFF |

(The closing was 0.6 s in this rig. With the real 1.0 s the window is longer.)

A **double** Ctrl+C loses it in more cases: an order that came during our own print, where the row goes on by design, or during the wait of `bed Z N`. There it is still only in memory, however long ago it was heard. `run` and `trial` both lose it if the second press comes 0.3 or 0.6 s after the first. After `trial`, `still` says AT REST when our own print is over.

**How I checked it.** (a) Real `main`, `Printer.feed`, `_pub`, `fresh`, `hands` and `ending` over the test world in virtual time. (b) Real `main`, real `Printer`, **real paho-mqtt** at the project's own made-up broker, with a real interrupt 0, 0.15, 0.4 and 0.7 s into the closing: 4 of 4 lost, next `still` AT REST in all four.

**Faults needed.** One (the order of the other program). Ctrl+C is allowed. What speaks for a milder grade: the window is about a second, and the warning with "plug" has already been shown. I call it MUST all the same: it is Astra's finding 1 once more, the wrong answer comes from the very command that decides about hands, and in the middle of an `exchange` the ladder is inside.

**Smallest repair.** Write it down before the closing and after it. No new rule, about the same number of lines, in the `finally` of `ending`:

```python
        heard = lambda: p and Store(HOME).strange(p.foreign)          # before the closing, which takes a second, and again after it
        for f in (heard, p and p.close, b and b.close, heard):
            try: f and f()
            except OSError: pass                                      # it is said all the same
        if p and p.foreign:
            if 'ok' in out or ...                                     # as now
```

In the copy with this change, all cases of the table and all double presses keep the order, and the next `still` says HANDS OFF. An order that is itself heard in the closing second, with a Ctrl+C in that same second, would still be lost. That takes two coincidences, and I would add nothing for it. A test belongs to it: `close` raises KeyboardInterrupt after `foreign` was set, then `still` has to say HANDS OFF.

## COULD

### 2. An answer without `now` after a Ctrl+C in `ending`
`__main__.py:98-113`. If Ctrl+C comes while the last question or the closing goes on, the answer is "stopped: by you ..." without `now`. OPERATION and MEASURE say "read `now`". It is not wrong, because they also prescribe `still`. The text of `failed` for Ctrl+C could end with: `Before a hand goes in: "python -m x1cqueue still"`. Text only. Reproduced, no fault needed.

### 3. After a stop `run` asks the printer the same thing twice
`runner.py:150` calls `hands`, writes the note and logs it. Then `ending` calls `hands` again for `now`. So the window can show AT REST first and HANDS OFF a few seconds later, and `status` keeps the first of the two if a print from the printer's own screen begins in between (reasoned). `ending` alone could ask, and write its answer as the note. That takes one call out and gives `status` the same words after `exchange`, `bed` and `trial`. Not necessary, and some tests read the note directly after `Runner.run`.

## The waits
"Stops" means: warning at once, nothing of ours goes out afterwards, the order is written down, HANDS OFF.

| Wait | Order of another program | "no" | Late answer or report of our own | Error, Ctrl+C |
|---|---|---|---|---|
| connecting, first report | stops | next `heed` | an old answer to an earlier run looks like another program: HANDS OFF, `closed` leads out | HANDS OFF, "does not answer" |
| `begin`, `bare`, `clean`, step, ten seconds | stops within 1 s | within 1 s | nothing open | fine |
| camera or Astra, up to 45 s | warning at once, stops after the answer | after the answer | nothing open | fine |
| track full, cooling, upload | warning at once, stops after the piece that is going on | the same | nothing open | asked again, for an hour |
| last look at the board, then bed or start | `_pub` refuses it | read directly before | nothing sent | "nothing sent" is right |
| ladder on its way | stops the ladder | stops the ladder | not waited for | the board stops it after 3 s without a word |
| bed on its way | stops, `move` stays open | after the step | only its own marker counts, twice | `move` stays open |
| our start until it is seen | stops, `pending` stays open | stops, `pending` stays | only "going on" counts, twice | `pending` stays open |
| our print | warning at once, row ends after it (by design) | queue ends | twice | one Ctrl+C fine, **two: finding 1** |
| `bed Z N`, the N seconds | warning at once, error at the end | within 1 s | marker checked at the end | one Ctrl+C fine, **two: finding 1** |
| last question in `ending` | written down, overrides `ok` and AT REST | calmed, or stops the next command | twice | one Ctrl+C here is fine if nothing was heard before it |
| **closing the connection** | written down after it | the same | no longer matters | **finding 1** |
| disk (`pending`, `move`) | `_pub` looks after it | read after it | nothing sent | not written, not sent |
| between two commands, computer asleep, network away | nobody listens: not seen. Known; the question `begin` and AT REST both name it | kept as a file | open orders are on the disk | the same |

## What I checked, and how
- **One order of another program** (a start 40 s later, a move at once, a move 60 s later) at moments spread over `run`, `exchange`, `exchange --steps`, `trial`, `bed 150`, `bed 150 20`, `still`, `closed` and `off`, with the real `Printer` code: in about 730 sessions it was heard, and in **all** of them the answer was HANDS OFF, the order was written down, no order of ours followed it, and the warning came in the same moment. Outside our own print each command ended within 26 s. Then plug, `off`, `still`: AT REST every time.
- **Ctrl+C once or twice at a random moment, nobody else at the printer**, answers 0.2 to 4 s late, starts up to 40 s late: 274 sessions. `still` never said AT REST while something of ours was open.
- **Camera:** an order 1 s into an answer that took 35 s was told 34 s before the answer came.
- **Without `seen`:** a start that comes after 300 s. `trial`: `still` during the print settles it, otherwise plug, `off`, home, `bed 100`, next `trial`, good. `run`: a second plain `run` takes it up, "queue is empty". A print that nobody saw: `run`, `still` and `run --clean` refuse, then plug, `off`, home, `bed 175`, `run --clean`, good. No dead end, and the documents name each of these steps. Taking `seen` out was right.
- **MEASURE B to D and OPERATION**, read against the code: `bed 100` before each `trial` is accepted after every print that these parts ask for (at most 70 mm). B 6 with `closed` and `still` leads out. The plug advice is the same in OPERATION and in the program. The BOM table with "up to 3 cm farther" covers 1026, 1341, 1656 and 1971 mm.
- **The project's own tests** in the copy: `test_cli` 60, `test_printer` 44, `test_start` 86, `test_old_reports` 47: all passed. With the repair of finding 1: `test_cli` 60, `test_other` 91: all passed, no test has to change. Not run: the slow firmware test, `test_change`, `test_queue`, `test_guard`, `test_lost`, `test_any_moment`, `test_no`, `test_answers`, `test_disk`.

## Can something be taken out?
Only what stands in finding 3. `pending`, `move`, `other`, `closed` and `off` each settle something that nothing else can. I would add no rule.

## Only the real printer can tell
Whether it answers our own start a second time under another number. Since this round that would stop every print before it is seen to begin. MEASURE B 5 shows it on the first `trial`: "another program" although none is connected. It is harmless, but the queue could not be used until that is repaired.

## Verdict
- **(a) Measuring:** sizes and sag, yes, now. Powered parts, yes after finding 1 is repaired.
- **(b) Buying and printing after a "go":** yes. Nothing here touches a part.
- **(c) Supervised tests:** TEST_PLAN 1 to 3, yes, now. From step 4 on, yes after finding 1 is repaired.

The repair is a few lines in one place and has been run in a copy. With its test it needs no further review round.

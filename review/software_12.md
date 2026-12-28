# Review 12: software and procedures, state 74022d0

**0 MUST, 2 SHOULD, 2 COULD.**

**The repair of review 11 is right.** An order of another program that the queue hears between two prints or during a change stops everything, is written down, survives a restart, and only `closed` or `off` clears it. The rule with the state before a start is gone without a loss of safety. 60 s instead of 300 s does what it should. Two gaps are left, both about another program: one exception in the code that forgets its order (it can simply be taken out), and one sentence that gives the wrong advice in the middle of a change.

I worked in a temporary copy. No printer, board, camera or outside service. In the project only this file is new.

## SHOULD

### 1. A move of another program that comes during our print, or just after it, is still forgotten
`control/x1cqueue/runner.py:373-374`, `docs/OPERATION.md:33` ("Moves ... are the exception: they are over when it ends").

When our print ends, the queue drops every order of others that is not a start. It assumes that such a move is over. Nothing has shown that, and it is the opposite of the project's own rule, "open until seen to be over". Reproduced with the real commands and one job, one order "bed up to Z20" of another program:

| Order comes | Then | `run` | `still` | Truth |
|---|---|---|---|---|
| 2 or 20 s before the end of our print | carried out at its end | "queue is empty" | **AT REST** | the bed is moving up at that moment |
| the same | carried out 60 s later | "queue is empty" | **AT REST** | the move is still to come |
| **after** the end, before the queue has noticed the end (up to 1, 4 or 10 s, if a report takes 0.5, 2 or 5 s) | carried out 60 s later | "queue is empty" | **AT REST** | the same |
| long after the end: `run` was stopped during the print, and `still` hears the order | carried out 90 s later | first `still` says HANDS OFF and `other` is written down. Plain `run` then **clears `other` without a word**, "queue is empty" | **AT REST** | the bed goes to Z20 later |

In the last row the person has skipped `closed`. But plain `run` is what OPERATION prescribes after a stop during a print, and it must not do the work of `closed`.

Why not MUST: if the printer carries the order out at once, the bed has stopped again after some seconds, while it is still warm and the documents say wait. A hand is in danger only if the printer also holds the order back for minutes. No print starts on a wrong plate and the ladder is parked: our next move waits behind the other one.

**Smallest repair: delete the two lines 373 and 374**, and the sentence in OPERATION. This takes a rule out. In a second copy all cases above then end with HANDS OFF until `closed`. Price: whoever sends a move, a pause or a resume from another program during a print types `closed` once at its end. That is what "One hand on the printer" forbids anyway. (Turn the first line of the head comment in `test_other.py`, "moves of others do not count", around, and add the case.)

### 2. "Let it end" is the wrong advice when a change was interrupted
`control/x1cqueue/printer.py:210` (`OTHER`), `docs/OPERATION.md:79`.

After an order of another program both texts say: close that program, "if it began something, let it end, or cancel it at the printer's screen". That is right between two prints. In the middle of a change it is not: the ladder has stopped where it was, and the other print has not begun, so there is nothing yet to cancel. I gave a start of another program (begins 60 s later) at 13 moments, one per step, and let the person wait, as the text says:
- at "lay" and "park": **the bed goes up against the ladder**, which stands inside (`BAD: bed up against the ladder`);
- from "hang" to "feed", seven steps: the print begins **over a bed without a plate**. Only the printer's own look at the marker is left.

The queue's part is correct: it has stopped at once, and it cannot take that start back. But there is a minute in which a person beside the machine could prevent the damage, and the text tells them to wait. "The plug" stands there only for "a print that never appears".

**Smallest repair, text only**, one sentence in both places, before "If it began something": "If a plate change was going on, do not wait for it: switch the printer off at its plug now (then `off`, as below)." The way back from there exists and works: with the plug pulled at once at each of 12 steps, for a start and for a move, `off`, `still`, the way back and `run --clean` led to a good second print (24 of 24).

## COULD

### 3. An order that was given before the queue was connected
`control/x1cqueue/runner.py:231` (question "begin"). HISTORY says that an order of another program is noticed. That holds only while a command of ours is connected. A print that was sent from the slicer half a minute before `run` was started, and begins a minute later, is as invisible as one from the printer's screen. (Reasoned: it is the known screen case.) No rule can find it. A few words in the question "begin" would do: "..., nobody has started anything on the printer from another program or at its screen, and nobody has a hand in the machine."

### 4. The note in `status` can still be the old one
`runner.py:116-118` and `:51`. Reproduced: (a) the last note was AT REST, `still` hears a start of another program: `status` shows `other: project_file` beside the note "AT REST ..."; (b) after `bed 150` the note stays "the bed moves", also a minute after the move has been seen to end (`move: 0`). `still` itself is right in both cases, and OPERATION says that the note is for the moment of the stop. If you want to touch it: let `strange` and `moving` both empty an old AT REST / HANDS OFF note, instead of writing a sentence that gets old, too. Not necessary.

## Can something else be taken out?
- With finding 1 the list `Printer.STARTS` has only one purpose left: a later move does not hide the name of a start. That is useful to the person who reads it. Keep it, or let simply the first order stay.
- `pending`, `move`, `other` and the words `seen`, `closed`, `off` are each needed: every one belongs to something that only a person or a marker can settle. I found nothing else that could go without a loss, and I would add no rule.
- Not worth a rule: an order that comes in the milliseconds between "queue is empty" and the end of the connection, while somebody adds a job at the same moment, is lost (`__main__.py:206-208`, reasoned). The same for a start that is heard during our print, if the computer then crashes before the print ends: it is written down only at the stop. Both need two events at once.

## What I checked, and how
- **All combinations after a stop.** `pending`, `move`, `other` (none, move, start), job marked as printing, unfinished `phase`, with and without a board: 42 states, each once with the plug and once with "it was printed, nobody saw it", 84 ways. A made-up person did what OPERATION says for the answer of `still` (`closed`, `seen`, plug and `off`, `run`), then the way back and `run --clean`, or `trial` without a board. **All 84 came out, none stuck, no wrong movement;** the longest took 12 commands.
- **A printer that sends only parts**, with the real `feed`, `fresh`, `report` and `agreed` in virtual time, a complete report only when asked for and 0.2, 2 or 5 s late, prints of 400 s, person and camera: six rows, two prints each, no needless stop. No request falls into a way of the ladder (that would matter: the board stops the ladder after 3 s without a word).
- **One old piece** (state IDLE, FINISH, FAILED, empty or old name, "not homed") at 48 moments of such a row: all went through, both jobs `printed`. This was finding 2 of review 11.
- **`seen` instead of `before`:** a print that began and ended unseen ends in the text that names `seen`, and `seen`, then `run`, goes on. New price: a print that fails within the first second, before the queue has seen it going on, now needs `seen` or the plug, although the printer shows FAILED. That is rare and safe.
- **MEASURE B 6** read against the code: `bed 150 60` notices the order at the end of the minute, `closed` and `still` lead out. B 5, 7 and 8 fit as well. **TEST_PLAN 3**: the refilling test now stands under "What" and can be done as written.
- **The project's own tests** in the copy: `test_other` 69, `test_cli` 61, `test_printer` 44, `test_old_reports` 47: all passed. With the two lines of finding 1 deleted: `test_start` 86, `test_queue` 32, `test_other` 69: all passed, no test has to change.
- Not done again: the 7128 sessions of review 11 for our own orders, and the slow firmware test. The code for our own orders has changed only by what is described above.

## Only the real printer can tell
Does the printer hold back a move that it gets during a print, or carry it out at once? Does it send answers of its own that look like another program's order, for example when somebody presses pause at its screen? (Then a row would stop at the end of that print and ask for `closed`: harmless, but good to know. Try it once in MEASURE B 5: pause and resume at the screen.)

## Verdict
- **(a) Measuring: yes.**
- **(b) Buying and printing after a "go": yes.** Nothing here touches a part.
- **(c) Supervised tests: yes for TEST_PLAN 1 to 3 now, and from step 4 on after the two small repairs** (two lines deleted, one sentence added in two places). They need no new review round: finding 1 only removes code, and I have run it.

# Review 9, software and procedures (commit 71badbd)

**0 MUST, 1 SHOULD, 5 COULD.** I found nothing serious. The repairs of round 13 do what Astra asked for. I could not get a hand sent into the machine while a move of the bed, or an ordered start, was still on its way, except by a false `off` (finding 3). What is left is mostly wording, and one needless walk to the plug.

Experiments only in a temporary copy (`Temp/x1clite-review-software9/control/tests/probe_*.py`). No printer, no board, no service. Nothing changed in the project but this file.

## SHOULD

### 1. `still` never says the sentence that OPERATION tells the person to wait for
`docs/OPERATION.md:78-80, 86`, `control/x1cqueue/__main__.py:194`, `control/x1cqueue/printer.py:208`

- OPERATION: "`still` again, **until it says that the end has been seen**", and no hand "before `still` has said that the printer is at rest".
- What `still` answers when all is proven (replayed: network lost during `bed 200`, network back, `still`):

```
{"now": "The printer says that no job is running. A move that it has begun may still go on: touch nothing before bed and ladder have stood still for a minute. Then docs/OPERATION.md, ..."}
```

- So at the best possible outcome it says that a move may still go on. The words "end", "seen" and "at rest" are not in it. A careful person asks again and gets the same text for ever, or gives up and learns that this text means nothing. It is also the advice (wait a minute) that Astra's finding 1 showed to be worthless as a proof.
- When the end has NOT been seen, the program is silent for about 100 s first (105 s in the replay, no line in between). That looks as if it hangs. `bed`, `exchange` and `run` do the same in that situation.
- Nobody is hurt by it: when this text comes, the end really has been seen. But it is the one command that stands between a stop and a hand.
- **Smallest repair**, tried in the copy: in `still`, `out = dict(moves='every move of the bed that was ordered has been seen to end', now=...)`, and quote exactly this sentence in OPERATION. Give `lowered` one log line when it begins to wait ("waiting up to 100 s for the end of a move"). Say in OPERATION what a good answer looks like.

## COULD

### 2. Ctrl+C in the last look before a start leaves a start open that was never sent
`control/x1cqueue/runner.py:305-312`

- `_start` writes `pending` and "printing", then `_still` takes the last look, then the order goes out. `Halt` and `Away` in that look take the note back. Ctrl+C does not. (`Printer.moves` does it right: `except BaseException: s.tell(0)`.)
- Replayed: Ctrl+C in that look. Orders sent to the printer: none. `pending` set, job "printing". Plain `run` then waits 241 s and says "HANDS OFF, the plate stays", every time. The only way out is the plug, `off`, plate off, home again.
- The gap is normally about a second. With the network gone at that moment it is up to 20 s, and then somebody is likely to press Ctrl+C. It errs to the safe side, so only COULD, although the help says "Ctrl+C is safe at any time".
- **Smallest repair**, tried: `except BaseException` instead of `except Halt` in line 312. The job is "waiting" again, and the next `run` prints it. It stands before the order, so it can never forget one that went out. (A computer that dies in that second still leaves the note. That is right: nobody can know.)

### 3. `off` calls "not homed" a proof, but a `trial` can be started on a printer that was never homed
`control/x1cqueue/runner.py:261` (`trial`), `:412-421` (`off`)

- `off` believes the person because a printer that lost its power no longer knows its height. In `run` that holds: nothing starts there unless Z is homed. `trial` does not ask for it.
- Replayed: Z not homed, `trial`, `no` after 6 s, the start itself comes after 200 s. `off` typed **without** switching the printer off: accepted. `still`: "no job is running". The plate is taken away, the print begins on nothing.
- It needs a false word of the person and a very late start together. MEASURE has homed the printer before the first `trial`. But after a lost start, plug and `off` (MEASURE B 5), the next `trial` is just such a case.
- **Smallest repair**, tried: `homed(v)` beside `resting(v)` in `trial`, before the order.

### 4. The way on for a `trial` that nobody has seen begin is given for `run`
`docs/OPERATION.md:79`

- "This holds for `trial` without a board as well. [...] Plain `run` goes on watching, for four minutes each time." During MEASURE there is no `board`, no `heights` and no `reach`. Replayed: `run` answers only "heights are missing in config.json".
- `still` does the job: it clears the start as soon as the printer shows it going on.
- **Repair:** one half sentence: "after a `trial`: `still` instead of `run`".

### 5. Texts from before round 13
- `README.md:35`: "If computer, network, USB cable or board fail, everything stands still, because nobody sends the next step." The step that was already ordered may still come, minutes later. The same in `gcode/change.gcode:3` ("everything simply stands still"). It is the first page that everybody reads. Add: "after the step that was ordered last, and that one may come late".
- `docs/MEASURE.md:12` and `docs/TEST_PLAN.md:3`, the safety lines for the days when hands are in the printer most often, do not name `still`. The program's own answer does (`now`), so nobody is left without it. One sentence: "hands in only after the command has answered `ok`. After an error read `now`, and use `still`."

### 6. A bed that stands out by exactly 2.5 mm: MEASURE says go, `params.py` says NO GO
`docs/MEASURE.md:42`, `cad/params.py` (last lines)

- MEASURE A 11: "more than [...] 2.5 mm in front: no go". For the default lip of 10 mm the new rule for the stop allows 2.45: with `BED_FRONT=2.5` `params.py` prints NO GO, with 2.4 it does not. With a lip of 9 mm the limit is 1.45 (1.4 passes, 1.5 does not).
- `params.py` has the last word and errs to the safe side. **Repair:** write "2.4 mm" in MEASURE, and "1.4 with a lip of 9".

## What I tried and what held

| Tried | Result |
|---|---|
| 1540 commands (`bed`, `still`) in 220 random sequences: printer in order, but orders 0 to 400 s late, lost, refused, answer lost, network gone, Ctrl+C, first marker 0, 200, 201, 202 or 255 | whenever the answer was `ok` or without HANDS OFF, no move was on its way: 1051 times, no exception. 489 times HANDS OFF |
| 197 whole changes and rows with one such fault at a random order, start included, then `still`, then `run` | the same. No plate printed on twice, nothing "BAD" in the world's log. (One alarm of my first script was the empty order before the first move, which moves nothing) |
| Old markers | only 200 and 201 are ever used in turn, the other four are spare. An old one could be taken for ours only if the printer changed the order of what it was sent, which I did not test |
| Network gone during a move, then back | `still` settles it at once. No plug needed |
| Homed at the screen while a move is open | stays open (the marker is gone). `off` refuses and names `off --sure`. That is the right side to err on |
| Printer without power, real MQTT library | `still` ends with an error and HANDS OFF after 23 s |
| `move` cannot be written, program ends between note and order | nothing goes out, or it stays written down (`test_disk`, `test_cli`) |
| Order of the looks before "peel" | board, then the disk (`heed`), then the clock. If the disk takes long, the grip is too old and it stops. The board holds for 60 s and the limit is 30 s, so "motor on" from before the disk is still true. The look at the motor afterwards catches a late peel |
| TEST_PLAN 5: `no` at "grip", then its short way back | works as written: `bed 100` refused, `bed 100 --empty` taken, then a whole change |
| TEST_PLAN 8: printer off and on at "bare", then `ok` | stops at "low", `off` accepted, `bed 175` refused, as written |
| Numbers | OPERATION, MEASURE, TEST_PLAN, BUILD against `params.py`, also for lips of 9 and 13 mm and `Z_LOW` 240: they agree, but for finding 6. `"limits": {"y": [5, 242]}` is taken by the file check |
| BOM | 95.23 and 99.43 are right, seven jobs agree with `params.py`, the sum in yen as well |

**The rule "another state than before the order".** Does a good row stop needlessly? Not in ordinary use. The queue looks once a second and has to see PREPARE or RUNNING only once. A person is needed if the program ends between order and first look and the print then ends well (FINISH before, FINISH after, replayed: `seen` settles it), or if a start fails within a second after a print that had failed as well (replayed: plug and `off`). Both are rare, and both are errors to the right side. After IDLE or a different state plain `run` finds out by itself.

**Tests** in the copy, unchanged: all 879 in the 14 files other than `test_uno.py` passed. I did not run `test_uno.py` (compiled firmware) or the long simulations. The repairs of findings 1 to 3 were tried with my own replays only, not with the whole set of tests.

**More complicated than needed?** `still`, `seen` and `off` are three words for one question ("what became of my order?"). They could be one command that asks. I would not change it now: they are tested, and the messages name the right one, but for finding 4.

## Only the real printer can answer
1. Does the marker stay, and does the status show it, after network trouble and a print (MEASURE B 6)? How late do orders come at all?
2. Does the printer clear "Z is homed" only when it loses its power, or also when its motors rest for a long time? If the second, `off` proves less, and rows stop with "not homed". `bed 150 300` shows five minutes. One look after an hour or two would show more.
3. Which states does it show in the first seconds after a start, and does it join the new name to the old state?
4. Does it answer orders of other programs to everybody (B 6)?

## Verdict
- **(a) Measuring: yes, go.** Nothing stands in the way. Finding 1 and the sentence of finding 4 are worth the ten minutes first, because MEASURE is where `still` will be used for the first time.
- **(b) Buying and printing after a "go": yes**, from the side of software and procedures. The delivered price is still open, as BOM says.
- **(c) Supervised tests in the order of TEST_PLAN: yes**, with finding 1 repaired before step 4, the first in which bed and track meet. Unattended running: no, and nobody claims it.

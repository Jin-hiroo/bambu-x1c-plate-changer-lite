# Review 10, software and procedures (commit f6470fc)

**0 MUST, 1 SHOULD, 5 COULD.** I found nothing serious. The rule of two reports does what Astra asked for. In my replays no single late or doubled report ended a move, settled a start, moved something or brought a false AT REST. The one place where a single report still decides is `off`, and there a false word of a person has to come with it (finding 2).

Experiments only in a temporary copy (`Temp/x1clite-review-software10/`). No printer, no board, no service. Nothing changed in the project but this file.

My replays used two lines to the made-up printer: the one of `tests/test_old_reports.py`, and one of my own in which the real `Printer.fresh`, `report`, `agreed` and `feed` run on virtual time and every answer has a delay, can be lost, or comes in a burst.

## SHOULD

### 1. After making the track longer, the way back in front of the printer is missing
`docs/BOM.md:42`, against `docs/OPERATION.md` "Taking it away"

- BOM on a longer track: "track away from the printer ... Afterwards new marks (BUILD 2.2), the card and the one finger of BUILD 3.5, and TEST_PLAN 1 to 3 and the row of step 7 again". From step 3 on the table it goes straight to the row of step 7 at the printer.
- OPERATION says for every track that is put back: "BUILD 7 and TEST_PLAN steps 4 to 6 again". BOM does not mention it, and somebody who extends the track reads BOM.
- What is left out is the setting that everything hangs on: posts to strip 40.0 mm, at most 0.5 mm off (BUILD 7.4: "2 mm too far out, and a strip that comes down meets the teeth of the ladder"), and the tape on the teeth (step 5). `reach` does not notice it, because it only measures the ladder inside the track. The pencil lines on the anchors help, but the tape at the outer end of the track is in the wrong place now.
- **Smallest repair:** "... TEST_PLAN 1 to 3, then BUILD 7, TEST_PLAN 4 to 6 and the row of step 7 again, with the new number of plates."
- Checked by reading all four documents against each other.

## COULD

### 2. `off` takes its proof from one report
`control/x1cqueue/runner.py:422-426`

- Two reports are asked for, and both have to say "at rest". But only the second one is asked whether the printer has lost its height, and that is the proof.
- Replayed: a move is open on the disk (203), Z is homed, the printer was NOT switched off. One old report with `home_flag` 0 as the second answer: `off` is accepted, the move is forgotten, and the next word is AT REST. The same report as the first answer: refused, as it should be.
- It needs a person who says "off" without having pulled the plug, and an old report from before homing. So it is unlikely. But it is the only exception to "one rule for everything" (DESIGN), and `off` exists to catch exactly that person.
- **Smallest repair**, tried in the copy: keep both reports, and refuse if either of them says "homed". The replay is then refused. 17 tests of `test_cli.py` about `bed`, `off` and `still` pass.

### 3. The four spare markers would keep old reports out for nothing
`control/x1cqueue/printer.py:176`

- Six markers are allowed (200 to 205), but only 200 and 201 are used, in turn. So a report from the move before the last always shows just the number that is expected now. That is why Astra's first finding was possible.
- What is left after the repair: three old reports in a row end a move of a running program (replayed: `bed 245` answers `ok` at Z150, then AT REST). Two in a row are enough for `lowered`, after a restart. That is more than one fault, so it is no hole in the rule as it is written.
- **Smallest repair**, tried: `other = lambda n: 200 + (n - 199) % 6 if n in range(200, 206) else 200`. An old marker then only fits if it is six moves old, and all my replays of `bed` with one, two and three old reports end at Z245. One line of `test_old_reports.py` (`not w.old`) has to change, because its old report never fits any more. It does not help `lowered` when the old report shows the very number that is open.

### 4. A printer that does not answer a second request soon after the first can never finish a move
`control/x1cqueue/printer.py:63-77`

- `agreed` sends its second request at once after the first answer. If that one is ignored or lost, `fresh` waits 20 s in silence, and the next try begins from the start, with again two requests close together.
- Replayed: a printer that answers at most one request in 2 s and otherwise sends only parts. Every move ends in "the printer did not report the end of its moves". In MEASURE B 2 that means "No go, nothing else here will work", although the marker is there. The version before (1c62423) got further with the same printer, but also stopped later, at the next change.
- Nobody knows whether an X1C does this. If it sends complete reports by itself, as the comment in `feed` says, it does no harm: with complete reports each second and no answer to any request, a row of two passes.
- **Smallest repair**, tried: `fresh` asks again every 4 s while it waits. The printer with the 2 s limit then does the whole row (625 s instead of 519), and a lost answer costs 4 s instead of 20. `test_printer.py` and `test_lost.py` pass (100 tests).

### 5. With a slow printer the question "begin" goes in a circle, and nothing says why
`control/x1cqueue/runner.py:242-247, 267-282`, `control/x1cqueue/change.py:127`

- Before the first move there are now two requests more within the 90 s in which an answer is good (`SOON`). Replayed, first plate:

| Each answer takes | The person needs | Before this commit | Now |
|---|---|---|---|
| up to 5 s | 0 s | row passes | row passes |
| 3 s | 45 s | not run | row passes |
| 6 s | 45 s | stops: "answer too slowly for a start" | asked 41 times in 4000 s, never a stop |
| 15 s | 0 s | stops: "answer too slowly for a start" | asked 35 times in 4000 s, never a stop |

- It is safe: no print starts and nothing is damaged. But the person is asked again and again and reads only "too long since the last answer", as if they had been too slow.
- **Smallest repair:** after the third `Late` in a row stop with "the printer answers too slowly (N s for one report)". One line in the log when a complete report takes more than 5 s would help in MEASURE B as well.

### 6. The new NO GO line can show a negative number
`cad/params.py:106` (`FULL_AIR>=.4`)

- With `SLOTS` 6, `LIP_OUT` 10.8 and `PLATE_L` 275: "sits on a joint of the walls (-0.3 mm too near)". The answer is right, only the number confuses. Print `0.4 - FULL_AIR` instead.

## What the new rule costs in ordinary use

A row of two prints, answers after 0.3 s, against the version before:

| | Before | Now |
|---|---|---|
| Whole row | 518 s | 519 s |
| One change, from "begin" to "up" | 97 s | 103 s |
| Requests for a complete report | 41 | 68 |
| The same change with answers after 3 s / 5 s | 136 / 166 s | 178 / 236 s |

- **Between grip and peel nothing was added:** there is one request, as before (measured: "peel" goes out 1.0 s after the grip, 5.6 s with answers after 5 s). The two requests of `agreed` come after a move of the bed, not after one of the ladder. The 30 s of `HOLD` were kept with answers after 5 s, and with any one of 17 answers lost.
- **Before a start nothing was added either.** `PROOF` (5 s for printer and board together) is still what ends it with a slow printer: 5 s pass, 6 s do not. That is the same as before.
- **The watch notices the end** in every case I tried, but one: 160 s without any answer to a request, while parts still come. Then a good print is marked `failed` ("no longer says what it is doing (state FINISH ...)") and the queue stops. That is on the safe side, and rare.

## What I tried and what held

| Tried | Result |
|---|---|
| Two old complete reports in a row, 25 s old, at 37 moments of a row with two prints | 32 rows end well, 5 stop with a reason. Nothing settled that was not so, no print on a dirty plate, no false AT REST |
| Three in a row, 40 s old, at 37 moments | 27 end well, 10 stop with a reason, the rest as above |
| `lowered` after a restart with one old marker | waits for the real one |
| Complete reports each second by themselves; the same without answers to requests; each 5 s only; only answers and no parts | the row of two passes each time |
| Complete reports only every 15 s, nothing else | finding 5 |
| One lost answer, 17 different places in the row | the row passes each time, at most 31 s longer |
| Line silent for 15 s (6 moments) or 45 s (2 moments), then everything at once | the row passes each time |
| `FULL_AIR` for 2 to 6 places, lips of 9 to 13 mm, plates of 274 to 278 mm | NO GO only with 6 places, for 274 mm with every lip and for 275 mm with lips of 9 and 10 mm. With 276 at least 3.5 mm are left for every lip, so "at least 276" in BOM is right and a little on the safe side. 5 places keep at least 12.5 mm |
| `spread.md`, `params.py`, BOM and HISTORY about 5, 6 and 7 places | they agree. `spread.py` splits the two sizes correctly |
| TEST_PLAN 3, 5 and 7 with the real number of places | can be followed. The row of step 7 works because each `exchange` leaves a clean plate for the next one |
| 40 N in MEASURE C, TEST_PLAN 9 and OPERATION | means the same everywhere now |
| `seen` after a `trial` | points to `still` |
| BOM | 95.23 is right |

**Tests** in the copy, unchanged: `test_old_reports.py` and `test_start.py`, 117 passed. I did not run the other test files on the unchanged version, nor `check.py`, `spread.py` or the simulations again.

## What only the real printer can answer
- How long does it take to answer a request for a complete report, and does it answer two that come directly after each other? (MEASURE B 2, finding 4)
- Does it send complete reports by itself, and how often?
- Does an old state ever arrive after a newer one? If so, one or several in a row?
- Does `home_flag` really lose its Z bit when the power goes, and never at another time? (MEASURE B 2, already asked there)

## More complicated than needed?
No. `agreed` is seven lines, one place, and replaces rules that differed from case to case. With the markers of finding 3 it would be stronger without a new line.

## Verdict
- **(a) Measuring: yes.** Nothing stands in the way. Finding 4 is worth having before MEASURE B, because it could give a false "no go".
- **(b) Buying and printing after a "go": yes** for the base track. For a longer track repair the sentence of finding 1 first.
- **(c) Supervised tests: yes**, with the person beside the machine as TEST_PLAN says. Astra's two points against powered work are closed as far as software tests can show it.

# The queue: prints one file after the other and changes the plates

`x1cqueue` runs on a computer beside the printer (Windows, Linux, macOS; Python 3.10 or newer). It checks sliced files, sends them, watches the print, and changes the plate as `docs/DESIGN.md` says. One rule stands above all: **a print starts only if a clean plate is proven to be on the bed.** The switches have to prove it, and a person (or the camera) has to say so. Whatever interrupts, a person looks again.

## Set-up
1. `python -m pip install "paho-mqtt>=2" pyserial`. For pictures also `ffmpeg`.
2. Printer: LAN Only mode and Developer Mode on. For pictures also "LAN Only Liveview".
3. Arduino UNO: open `firmware/changer/changer.ino` in the Arduino IDE, choose "Arduino Uno", upload. Nothing has to be filled in.
4. Copy `config_example.json` to `~/.x1cqueue/config.json` and fill it in. (Another folder: environment variable `X1CQUEUE_HOME`.)

| Field | Meaning |
|---|---|
| `printer`, `serial`, `code` | address, serial number, access code from the printer's screen. The code can also stand in the environment variable `BAMBU_ACCESS_CODE`. It is shown in no message |
| `folder` | the printer's folder for the files, `cache` as delivered; `/` is its top folder |
| `board` | `usb`: the only UNO that is plugged in. Or its port, such as `COM3` or `/dev/ttyACM0`. Leave it out as long as there is no changer (`trial`) |
| `heights` | the measured bed heights of `docs/DESIGN.md`: hold, clear, file, hang, lay, low. Bigger is lower |
| `reach` | mm from where the switch `park` lets go to where `in` clicks, measured in `docs/TEST_PLAN.md` step 2b. If it is ever off by more than 1.0 mm the queue stops |
| `places` | how many finished plates the track holds |
| `max_grams` | heaviest print, 500 as delivered |
| `max_height` | highest print in mm, 160 as delivered. Less if the door opening is low (`python params.py` works it out, `docs/MEASURE.md` A 13) |
| `eyes` | `person`: you answer. `astra`: the camera's picture goes to GPT-6.3 Astra through the program `codex` (it leaves the house); if Astra cannot say, you are asked. It needs two example pictures (`photo keep`) |
| `ams`, `slots` | `true` and the AMS places (from 0) for the file's filaments 1, 2, ... Without an AMS: `false` |
| `ffmpeg` | the program's name or path |

## Commands
In this folder: `python -m x1cqueue COMMAND`. Without a command it explains them all. Every answer is one JSON object.

| Command | What it does |
|---|---|
| `check FILE...`, `add FILE...` | looks at sliced files; checks them and puts them into the queue (also during `run`) |
| `run`, `run --clean` | works until the queue is empty; `--clean`: you have taken the last print off yourself |
| `ok NUMBER`, `no` | answers in the window of `run`, or as a command in another one. `no` works at any time: the ladder stops at once, the bed ends its step, nothing new begins. If a hand is in danger, pull the plugs |
| `status`, `remove ID` | queue, open question, switches; takes a job out |
| `rail N`, `blanks N` | so many finished plates, so many blanks are on the track now |
| `exchange`, `exchange --steps` | one plate change without printing; `--steps`: waits for your `ok NUMBER` before every step |
| `photo`, `photo ask`, `photo keep bare`, `photo keep clean` | a picture; what Astra says about it; the picture becomes the example with which Astra compares |
| `bed Z`, `switches [N]` | for measuring and set-up. `bed` wants the ladder parked, and refuses to go up as long as a high print may stand on it (`bed Z --empty`: you say that none does). `bed Z SECONDS` waits, then looks whether the printer still shows the marker of the move |
| `ladder in out in park --alone` | ways of the ladder one after another, only with the track on a table away from the printer. `grip` only between `in` and `out` |
| `still` | **after every stop, before a hand goes in:** waits until every move of the bed that this queue has ordered has been seen to end, and says whether the printer is at rest |
| `closed` | another program had given the printer an order: you have closed it, and seen the end of what it ordered |
| `off` | you have switched the printer off at its plug because an ordered print never began, or an ordered move never ended: only this takes the order back (docs/OPERATION.md, "When it stops") |
| `trial FILE` | sends and prints one file without changer |

## Files it takes
Sliced `.gcode.3mf` with one plate, for the X1 Carbon with 0.4 mm nozzle; PLA, PETG or TPU; print sequence "by layer"; X 10 to 246, Y 5 to 250, at most 160 mm high, bed at most 80 C. For prints higher than 73 mm put the text of `gcode/end_x1c_lite.gcode` into the slicer as "Machine end G-code": it is Bambu's own, only the bed stops at Z 173. Every other line of the start and end code has to be the official one.

**New profile.** If Bambu changes its start or end code, files are refused with "unknown start code". Compare the new code with the old one first: does the bed go anywhere below `file`, does the head stay away from the front? Then save both, as they stand in the slicer, as `NAME.start.gcode` and `NAME.end.gcode` in `~/.x1cqueue/profiles`. The way of the bed is still followed through every file.

## Tests
They need no hardware and reach nothing outside of this computer. In this folder, each line one to two minutes but the last, two at once at most:

```
python -m pip install pytest "paho-mqtt>=2"
python -m pytest -q tests/test_files.py tests/test_board.py tests/test_cli.py
python -m pytest -q tests/test_change.py       (every proof missing once)
python -m pytest -q tests/test_guard.py        (something happens just before a step)
python -m pytest -q tests/test_lost.py         (lost, doubled, late orders and messages)
python -m pytest -q tests/test_any_moment.py   (network, cable, program fail at any moment)
python -m pytest -q tests/test_queue.py
python -m pytest -q tests/test_start.py
python -m pytest -q tests/test_old_reports.py  (one report of the printer comes late)
python -m pytest -q tests/test_other.py        (another program gives the printer an order at any moment)
python -m pytest -q tests/test_disk.py         (the disk is full at any moment)
python -m pytest -q tests/test_answers.py
python -m pytest -q tests/test_no.py
python -m pytest -q tests/test_printer.py      (the real MQTT library at a made-up printer)
python -m pytest -q tests/test_uno.py          (the compiled firmware beside its Python twin; about 10 minutes, one test at a time with -k: ways0 1, ways1 3 to 6, "not whole" 4)
```

The last one is skipped unless it is told where two things are. `arduino-cli compile -b arduino:avr:uno --output-dir OUT ../firmware/changer` makes `OUT/changer.ino.hex`; `npm install avr8js` in an empty folder brings the UNO made of software (Node.js needed). Then set `X1C_HEX` to the file and `X1C_AVR8JS` to that folder. The other tests use the board's logic in Python, `firmware/changer.py`; whoever changes it has to change `firmware/changer/logic.h` in the same way.

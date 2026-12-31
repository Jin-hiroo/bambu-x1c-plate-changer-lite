**Do not run the motor. Keep the changer's 12 V motor supply unplugged.** If the `out` switch fails, or the `in` switch sticks, this version can drive the gear into the solid end of the rail. A corrected version is being tested. Until it is here, please don't build or run this one.

# Bambu Lab X1 Carbon plate changer, lite: a plate changer for the Bambu Lab X1 Carbon for under $100

Prints one job after another: the finished plate goes out through the open door, a clean one comes in under it, and the next print starts only after switches **and** a second witness have confirmed both. The second witness is you, or the AI model Astra looking through the printer's own camera. **Somebody stays in the room in both cases:** running unattended is not released ([docs/OPERATION.md](docs/OPERATION.md)).

![overview](cad/out/img/overview.png)

**Status (2027-01-01): on hold, see the warning above.** On 2026-12-25 two independent reviewers, Claude and Astra, called the design ready to print ([review/HISTORY.md](review/HISTORY.md)). That no longer holds: this fault was found later. The design was checked by drawing checks, simulation and software tests only. **Nothing has been built or tried on a printer.** The largest open questions are whether the sizes of your printer are what the drawings expect, whether a plate that is laid down from above is accepted by the printer, and whether its firmware takes files and moves from the program. [docs/MEASURE.md](docs/MEASURE.md) is how to answer all three with a luggage scale and one printed part, without the motor. Please wait with it too: its numbers belong to the version you build.

| | |
|---|---|
| Parts to buy | about $95 for 4 jobs in a row, with the Arduino UNO of your electronics kit: 3 new plates included, without tax; shipping of three parts could not be seen ([docs/BOM.md](docs/BOM.md)) |
| Motors of its own | one stepper motor. The hard work, tearing the plate off the magnets, is done by the printer's bed |
| Electronics | Arduino UNO with a plug-on motor board, 7 ready-wired switches, 12 V supply with a plug. No soldering, no Wi-Fi, no mains wiring |
| More plates | per plate: one plate, one printed strip, 315 mm of printed track. No new motor, switch or program |
| Printed parts | about 2 kg PETG, no support, all fit the X1 Carbon |
| Prints | PLA, PETG, TPU; up to 160 mm high and 500 g. The door stays open |
| Changes to the printer | none. Two of the printer's feet stand in rings of the track, that is all |
| Space | 1.05 m in front of the printer for 4 jobs, 0.45 m wide |
| Print files | printed exactly as the slicer wrote them. Above 73 mm of height they need our end code, which is Bambu's own, only the bed stops higher |

## How it works
In front of the open door stands a track with two levels: finished plates above, blanks below. Every plate has a printed strip under its front lip. Between the levels slides a light frame, the ladder.

| Step | What happens | Must be proven before it goes on |
|---|---|---|
| clear, hook | the ladder slides in under the front of the finished plate | "in" pressed, nothing else |
| hang, grip | the bed goes down until the strip lies on two pawls at the door; the ladder's teeth take hold of its hook | no front switch pressed |
| peel | the bed goes on down: the plate comes off the magnets from front to rear | the plate has not come down |
| out | the ladder draws the plate out on the upper level and pushes the row on | it has pressed the switch outside anew; the counted way is right |
| show | the bed comes up where the camera sees it | the witness says that it is bare |
| low, feed | the bed goes down, the ladder comes back in and its falling feet push the next blank over the bed | both front switches pressed, just now |
| lay, park, up | the bed takes the blank, the ladder steps back, the bed carries the plate up past the pawls | both front switches have let go of it |
| look | | the witness says: one clean plate, straight and flat |

Only then the next print starts, and the printer's own marker check looks once more. If anything is missing, the queue stops. If computer, network, USB cable or board fail, everything stands still after the step that was ordered last (and that one may come late), because nobody sends the next step.

![side](cad/out/img/side_peel.png)

## Where to go
For reading only, until the corrected version is here.

| | |
|---|---|
| [docs/MEASURE.md](docs/MEASURE.md) | first: sizes, peeling, landing, go or no-go |
| [docs/BOM.md](docs/BOM.md) | what to buy, cost and depth for more plates |
| [docs/BUILD.md](docs/BUILD.md) | printing, assembly, wiring |
| [docs/TEST_PLAN.md](docs/TEST_PLAN.md) | from the first push by hand to a row of jobs |
| [docs/OPERATION.md](docs/OPERATION.md) | daily use, limits, messages, safety |
| [docs/VERIFICATION.md](docs/VERIFICATION.md) | what was checked, how, and what is still unknown |
| [docs/DECISIONS.md](docs/DECISIONS.md) | why it looks like this; Claude's and Astra's concepts compared |
| [docs/DESIGN.md](docs/DESIGN.md) | the contract between drawing, board and queue |

`cad/` drawings as Python code (CadQuery), ready STL and STEP files in `cad/out/`. `gcode/` the bed's moves and our end code. `firmware/` the program of the UNO, and the same logic in Python for the tests. `control/` the queue on your computer. `sim/` the simulation. `astra/` Astra's concept and reviews. `review/` later reviews, and what each changed.

## Checks
```
cd cad     && python params.py && python build.py && python check.py     # settings; files, sizes, support; collisions during a whole change
                  python spread.py                      # do the parts still fit when the printer measures differently?
cd control && python -m pytest -q tests                 # see control/README.md: about 850 tests, better in parts
cd sim     && python swap.py                            # 39 changes with forces: prints, magnets, friction, crooked blanks, about 25 min
                  python frame.py                       # is the ladder stiff enough, does the gear keep its teeth?
                  python glue.py                        # does the warm strip bend the plate?
                  python cosim.py                       # the real queue and board program move the simulated mechanism
```
Python 3.12 with `cadquery trimesh manifold3d shapely vtk mujoco numpy pytest paho-mqtt pyserial`.

## Is there something to buy instead?
Not for this price. The only ready plate changer for the X1 Carbon that could be found is the [OTTOeject](https://kb-3d.com/store/shop-full-build-kits/10402-ldo-ottoeject-mk1-print-automation-system-6975415155482.html) for $449 without plates. Kits that push the parts off **one** plate cost $140 to $180, for example [AutoClear One](https://www.3djake.com/pflieger-solutions/autoclear-one); they need parts that come off easily, and one that sticks ends the row. The $80 to $99 changers of Chitu and Swapmod fit only the A1 and A1 mini. **If you own the A1 mini as well and want a row of small jobs for the least work, buying the Chitu C1M for that printer is still the easier way.** ([research/market.md](research/market.md), 2026-12-24)

The sister project for the A1 mini: [bambu-a1mini-plate-changer-lite](https://github.com/Jin-hiroo/bambu-a1mini-plate-changer-lite). Files of others: [THIRD_PARTY.md](THIRD_PARTY.md).

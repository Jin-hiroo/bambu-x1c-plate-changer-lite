# Claude's concept for "x1c-lite", written before reading Astra's (2026-12-24)

> Kept as written, so that it can be compared with Astra's. What was built from both stands in [../README.md](../README.md) and [DECISIONS.md](DECISIONS.md).

Coordinates: X, Y as in the slicer (plate body 0 to 258, front tab to Y-10, rear tab to Y266), negative Y = in front of the printer. Z as in G-code: bigger = bed lower.

## First principles
Between two jobs: the finished plate leaves the magnets, goes out through the only opening (the front), a blank comes in the same way and lands in register, and somebody must know that both happened.

| Need | Cheapest thing that does it |
|---|---|
| Overcome the magnets (straight pull 230 to 380 N, sliding 80 to 110 N, ESTIMATE) | the bed's own Z drive, three lead screws. If the plate's front rests on something fixed and the bed goes 40 to 50 mm further down, the plate peels off from front to rear by itself. After that 5 to 20 N are enough to draw it out (CALCULATED, `sim/drag.py`; a heavy part at the very rear: up to 50 N) |
| Catch the plate's front only on the way down | two gravity pawls in front of the door: the new plate pushes them up when it rises to print, they fall back, and hold the plate when it comes down again |
| Move plates in and out, 305 mm | needs one motor of its own: nothing in this printer moves out of the door |
| N places for finished plates, N for blanks | one straight track in front of the printer with two storeys: finished plates above, blanks below. The depth for the finished row is needed anyway, so the blanks ride under it for nothing. No stack, no plate on a plate |
| Both directions with one motor | a light ladder slides between the storeys. Moving out, a tooth takes the finished plate along; moving in, falling pawls push every blank one place on, the first one into the printer |
| Door | stands open while the queue runs (90 degrees, left). So PLA, PETG, TPU only. No motor for the door |

## Chosen: "ladder"
One change is one stroke of the bed and one stroke of the ladder:
1. bed high (print done, cooled). Ladder goes in, its tooth stands ready under the front.
2. Bed down to Z245. At about Z205 the pawls catch the strip on the plate's front, the plate peels off.
3. Ladder out 305 mm: the finished plate goes out on the upper storey and pushes the ones before it.
4. Look: bed bare?
5. Ladder in 305 mm: the first blank hovers about 15 mm over the bed until it stands in its place, all others move up one place. Ladder back 40 mm.
6. Bed up: takes the blank from its supports, rear first, front last. The strip pushes the pawls up and passes.
7. Look again; the printer's own plate marker check and bed levelling look a third time. Start the next print.

One geared servo with a pinion on a printed rack, about 5 switches, ESP32, USB charger: the electronics of `lite`. Everything else is printed. Each further job: one plate with a printed strip, 305 mm of printed track, two pawls.

Limits: prints up to about 160 mm high; depth 1.2 m in front of the printer for 5 jobs.

## Rejected
| Idea | Why |
|---|---|
| Gripper that peels the plate itself | 80 to 180 N at the end of an arm; that is where the big design spends its money |
| Loop conveyor with a cross bar that goes round (finished on top, blank stack inside) | one direction only, elegant, but a stack scratches the print surfaces when the lowest plate is drawn from under the others, and needs belts, axles, bearings |
| Rack that is lifted (cassette) | small floor area, but the load hangs on a motor; second axis, frame, about $60 more |
| Pushing the parts off with the head | cheapest of all, but it is not a plate changer: one part that sticks ends the row |
| Gravity slides in or out | steel on plastic needs 15 to 20 degrees; heavy prints arrive fast |
| No motor at all, bed pulls a cord | the bed can only pull while it moves, and it has to stand still while the plate passes the door |

## Feared most
1. The geometry in front: how low the bed really goes, what stands beside its front edge, where the rear stops are. All from pictures.
2. Whether the plate lands within 1 mm of its place when it is laid down instead of pushed against the stops.
3. The strip on the plate's front: the head passes over it when it draws its first line at Y1. It must not stand higher than the plate.
4. Firmware: every bed move is one order over the network and needs Developer Mode.

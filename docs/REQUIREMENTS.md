# Requirements: "x1c-lite", a plate changer for the Bambu Lab X1 Carbon under $100

Owner's request (2026-12-24): "Start a X1 carbon budget project with same dev rule". "Same" is the finished budget project for the A1 mini ([bambu-a1mini-plate-changer-lite](https://github.com/Jin-hiroo/bambu-a1mini-plate-changer-lite)). Its requirements are carried over:
> A simpler, independent system for the X1 Carbon. At most $100, not counting the printer and the filament (carried over from the A1 mini; the owner named no new number). Plate extensibility is mandatory. Integrates with Astra. Prioritise simplicity, reliability, scalability, affordability and ease of assembly. Rethink the design from first principles instead of inheriting the complexity of the existing systems.

| No. | Requirement | How it is judged |
|---|---|---|
| R1 | N prepared plates give N print jobs in a row. Raising N needs no redesign, only more of the same cheap parts | parts and dollars per added plate, for supply AND collection |
| R2 | At most $100 for everything that is not the printer or filament: plates, screws, electronics, power supply, shipping where known. Tax is stated separately. If a sound design cannot meet it: the best design that fits, and what a little more money would buy | itemised, with source links |
| R3 | Printed parts must fit the X1 Carbon itself (256 x 256 x 250) | checked on the exported parts |
| R4 | Household tools only: screwdriver, hex key, hacksaw, file, drill if unavoidable; a caliper and a luggage scale to measure. No cutting service, no mains wiring, no soldering | step list |
| R5 | No permanent change to the printer. Removable in minutes | step list |
| R6 | A failed change must never lead to a print on a dirty, crooked or missing plate. A dead controller must mean "nothing starts". The printer's own safety features stay on | fault list with tests |
| R7 | Prints of varied shape on one plate must survive: no gripping of parts, no plate landing on another print | motion analysis |
| R8 | Independent of `lite/`, `changer/` and `x1c/`: no shared files at run time, those folders are read only | folder |
| R9 | A cheap go or no-go measurement for the largest risk before money is spent | MEASURE document |

Honesty rule: PUBLISHED, COMMUNITY (others measured it on real printers), CALCULATED, SIMULATED, ASSUMED and MEASURED are kept apart. Nothing here has been tested on hardware.

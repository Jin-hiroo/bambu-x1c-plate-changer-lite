# Parts to buy

For **4 jobs in a row**: 3 bought plates plus the plate that came with the printer. Prices were looked up on 2026-12-24, change often, and are without sales tax. Printer and filament (about 2 kg PETG) are not counted, as agreed. **Order nothing before [MEASURE.md](MEASURE.md) has ended with "go".**

**Already there, from your electronics kit ($0):** the Arduino UNO R3 with its USB cable.

| Part | Need | Price, USD | Seen at | How sure |
|---|---|---|---|---|
| Textured PEI plates 257 x 257 mm with marker, pack of 3 | 1 | 29.99 | [Amazon](https://www.amazon.com/dp/B0GCLKZ8J4) | read on a results page. Check first: marker for the X1, front lip and rear tab like the Bambu plate, and that a magnet sticks (it says "stainless") |
| CNC shield V3 with 4 drivers A4988 and heat sinks | 1 | 13.49 | [eBay](https://www.ebay.com/itm/198037536054) | from search results only; shipping not seen |
| Stepper motor NEMA17, 40 mm long, 0.4 Nm or more, 1.5 A, with cable | 1 | 12.99 | [Amazon](https://www.amazon.com/dp/B0FP1QQ1NT) | read; 9.13 plus shipping at [StepperOnline](https://www.omc-stepperonline.com/17hs15-1504s-x1.html) |
| Mechanical endstop with lever on a 40 x 16 mm board, with cable of 70 cm, pack of 5 | 2 packs, 7 used | 10.00 | [eBay](https://www.ebay.com/itm/5PCS-Endstop-Limit-Switch-Mechanical-End-Stop-Switch-With-Cable-For-3D-Printer/232757494996) | from search results only. [6 for 11.99](https://www.amazon.com/dp/B07PCN6T6F) with 1 m cable: then you need a second pack for the seventh |
| Power supply 12 V, 3 A, round plug 5.5 x 2.1 mm, **with a terminal adapter** ("female jack to screw terminals") | 1 | 9.99 | [Amazon](https://www.amazon.com/dp/B0GVJQMVLP) | read; ETL. Whether the adapter is in the box was not seen; alone about $2 |
| Flexible silicone that stands heat, tube of 3 oz (Permatex Ultra Black, 260 C). **No epoxy**, see BUILD 5 | 1 | 7.56 | [Walmart](https://www.walmart.com/ip/3820047188) | from search results only; the same shop also showed 6.64 |
| M3 hex socket screws, assortment with 8, 10, 12, 16 and 20 mm | 43, 4, 78, 2 and 2 used of 8, 10, 12, 16, 20 mm | 7.71 | [eBay](https://www.ebay.com/itm/366690962069) | from search results only. Where 12 mm run out, 10 mm does as well, never a longer one |
| Cable ties, 2.5 mm wide, at least 140 mm long (two in a row go around UNO and shield) | 25 | 1.50 | hardware store | estimate |
| Wire to lengthen two switch cables, 2 x 2 x 30 cm (jumper wires of the kit do as well), and 30 cm of two-wire cord for the 12 V, at least 0.5 mm2 (not jumper wire) | 1 | 2.00 | electronics shop | estimate |
| **Sum** | | **95.23** | | |

**$4.77 are left** for shipping of the eBay parts, which was not visible, and for the terminal adapter. That is tight: with sales tax it can go a few dollars over. **The $100 are shown for these prices, not for a delivered basket.** Before you pay, put everything into the baskets and check: how many pieces are in each pack (3 plates, 4 drivers with heat sinks, 2 x 5 switches), is the terminal adapter in the box of the supply, the shipping of the eBay parts, and the sum. If it is over $100, look for the same part elsewhere first; nothing in the table can be left out. A way to save if it does: the motor from StepperOnline in one order with anything else.

**Not in the sum:** tools (2.5 mm hex key, screwdriver, side cutters, caliper, ruler, set square, luggage scale to 50 kg for about $8, sandpaper, two clamps that open at least 60 mm), small things of the household for MEASURE (tape, cord, card, two battens, a stick of 280 mm), two jumper caps for `M0` and `M1` of the shield (usually in its bag), and the computer that runs the queue. If you want Astra to look at the bed, a Codex login on that computer and a small lamp.

**Without an UNO** the same shield with an UNO copy costs about $17.69 (search result), so $99.43 in all.

**In Japan** the plates decide: [Tinmorry 1,999 yen each](https://www.amazon.co.jp/dp/B0HCY183LB). Three of them 5,997, motor [2,266](https://www.amazon.co.jp/dp/B0F51FVWHF), supply [1,499](https://www.amazon.co.jp/dp/B07D74XPZC), drivers [1,199 for 5](https://www.amazon.co.jp/dp/B0CLR2KJC1), with about 1,000 for a bare shield, 1,900 for switches, 1,000 for screws, 1,000 for silicone and 200 for cable ties (these five are estimates): about 16,100 yen, tax included. At 155 yen per dollar (assumed) that is $104, about $94 without the 10 % tax.

## More plates
Set `SLOTS` in `cad/params.py`, where your measured sizes stand. **Before you buy or print anything for it:** `python params.py` (no line with `NO GO`) and `python check.py` (`unexpected clashes: 0`), with exactly this number and your plate. Then `build.py`, print the extra track, write the new `places` into `config.json`. Same motor, same switches, same board, same program.

| Jobs in a row | `SLOTS` | Track in front of the printer (fixed; the ladder comes out up to 4 cm farther: leave that free) | Extra parts to print | Extra cost over the base, about |
|---|---|---|---|---|
| **4** | 3 | 1.0 m | base | |
| 5 | 4 | 1.35 m | one set: 4 short walls, 2 ties, 4 joint plates, 4 short rails, 2 rungs, 2 feet, 1 strip | $17: 1 plate, 0 to 1 more pack of screws, a longer extension for the cable of `full` |
| 6 | 5 | 1.65 m | the same set twice | $33: 2 plates, screws, an extension for the cable of `full` |
| 7, **only with plates of at least 276 mm** (`PLATE_L`; shorter ones: 6 jobs are the end) | 6 | 1.95 m | the same set three times | $49: 3 plates, screws, the extension |

**Seven is the end of this track:** with more places the switch `full` would sit on a joint of the walls, and with six places and a plate shorter than 276 mm it does so with most lips. 276 mm is the simple rule; `params.py` calculates it for your sizes. For more jobs refill while it runs, see below.

(`SLOTS = 2` can be drawn too and passes the checks, but it saves only $4, and it is the one size that cannot be made longer later: its rails end at other places. Start with 3.)

**A finished track can be made longer later, and nothing printed before is thrown away.** The drive stays on: 12 V out, track away from the printer, ladder by hand to `out`; then its outer end is free, first the new rails onto the ladder, then the new walls from both sides, `full` to the new end. Afterwards new marks (BUILD 2.2), the card and the one finger of BUILD 3.5, and TEST_PLAN 1 to 3; then in front of the printer BUILD 7 (the distance from posts to strip!), TEST_PLAN 4 to 6 and the row of step 7 again, with the new number of plates. The drawn 6 places need 2 m of table. Every further place is the same set of short pieces, screwed to the outer end of the walls and of the ladder. The end piece `rung_end` and the switch `full` with its holder move to the new end: one of the new short walls (`wall_right_short_full`) has the window for it. Depth is the price for never putting a plate on a print. If the table is short, stay with a short track and **refill while it runs** ([OPERATION.md](OPERATION.md)): take finished plates from the outer end, push cleaned blanks in at the outer end below, tell the program with `rail N` and `blanks N`. The number of jobs then has no limit.

The motor pushes all plates of the row: about 3 N more for each finished plate with a print of 250 g (CALCULATED, friction 0.25). In the simulation three places take 23 N with ordinary prints.

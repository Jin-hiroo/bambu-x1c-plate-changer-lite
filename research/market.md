# Market, prices and control for the X1C plate changer

All pages seen 2026-12-24. **(search)** = only a search summary was seen, not the page. "Inference" = my reasoning, not a source. No printer was contacted.

Amazon prices come from search result pages served to Japan, so US shipping was not visible.

## Main findings

1. No plate changer for the X1C at or under $150 was found. The only one confirmed as purchasable is the OTTOeject at $449, without plates. Everything cheaper only pushes parts off one plate.
2. The stock X1C start G-code checks for the plate **after** heating, homing and nozzle wiping. A missing plate is therefore not caught in time. The check can be moved earlier.
3. One X1C owner on 01.12.00.00 reports that every FTPS upload fails with error 553. Test this on the real printer before designing around FTPS.
4. Raw `G1 Z` over MQTT is used on idle X1C printers, but soft limits may not apply.
5. Ordinary US multi-packs already add up to about $120 (B9).

## A. Existing products

| Product | X1C today | Price | Method and status |
|---|---|---|---|
| [LDO OTTOeject MK1](https://kb-3d.com/store/shop-full-build-kits/10402-ldo-ottoeject-mk1-print-automation-system-6975415155482.html) | Yes, on the [tested list](https://www.ottomat3d.com/pages/faq) | $449.00, in stock (11). Also $449.99 at [Filastruder](https://www.filastruder.com/products/ldo-ottoeject-mk1-print-automation-system) | External gantry opens the door, removes and stores the plate, loads a clean one. Plates and printed parts not included (search). |
| [Gan Fan Ren system](https://makerworld.com/en/models/1431656-universal-plate-change-system-for-p1s-x1c-consumab) | P1S/X1C | Not found | Servos, sensors, electric lifting door, front mounted. "Pre-sale" (search). MakerWorld blocked my fetch. Closest to our concept. |
| [AutoClear One](https://www.3djake.com/pflieger-solutions/autoclear-one) | P1S, X1C | EUR 141.66 without VAT or delivery, in stock (39) | Opens the door, pushes parts off. One plate. Powered from the 24 V AMS connector. Shop's [Japan delivery](https://www.3djake.com/swap-systems/swapmod-kit): from EUR 40.49. |
| [FarmLoop Stage 2 P/X](https://help.3d-farmers.com/getting-started/what-is-farmloop/) | P1P, P1S, P2S, X1C, X1E | CHF 130 sale, CHF 140 regular | Two linear actuators bend the plate, door opener, sweep. Needs FarmLoop Pro (about $10 to $15 a month, search) or compatible software. |
| [3DQue ejection kit](https://shop.3dque.com/products/printer-automation-kit) | P1P/P1S/X1C | $159 to $179 (search) | Special bed plus toolhead push. The [door opener](https://shop.3dque.com/products/autofarm3d-door-opener-for-bambu-lab-p1p-x1c-x1e-pre-sale) is a separate $199 (search); it was [$129 in August 2025](https://www.tomshardware.com/3d-printing/new-auto-ejection-tool-for-bambu-lab-print-farms-automatically-ejects-finished-3d-prints-from-the-machine-usd129-kit-includes-auto-door-opener-and-special-bed-surface-for-frictionless-part-ejection). Subscription software. |
| [Chitu PlateCycler C1](https://www.chitusystems.com/products/platecycler-c1-auto-plate-changer-for-bambu-lab-a1) | **No**, A1 only | [$99 with 4 plates](https://www.hackster.io/news/the-popular-chitu-platecycler-is-coming-to-the-bambu-a1-0301a3b8e1e3) (search) | C1M is the A1 mini version, about $80 (search). |
| Swapmod | **No**, A1 / A1 mini | [A1 mini kit](https://www.3djake.com/swap-systems/swapmod-kit) sold out; [A1 hardware](https://www.hictop3dprinter.com/products/swapper-diy-kit-for-bambu-lab-a1-hardware-bundle-screws-magnets-blade-cable-stl-files-sold-separately-build-your-own-automatic-plate-changer) $19.99 (search) | Uses the moving bed of the A1. |
| [FlyingBear APS](https://www.kickstarter.com/projects/fb-aps/infimech-aps-platform-auto-replacing-for-3d-printer) | **No**, Ghost7 only | $389 early bird (search) | Seven plate carousel. |

- **Bambu's own:** none found.
- **User reports:** almost none. AutoClear has one shop review (5 stars). FarmLoop's own troubleshooting index lists "plate scratched during push", "parts won't detach" and "toolhead cover pops off (P/X)".
- **Useful open code:** [Printloom](https://github.com/DasKlaus00/printloom) runs an X1C with an OTTOeject and was tested on the X1C.

## B. Prices

### B1. Plates (257 x 257 mm, double sided, no magnet sheet)

| Item | Price | Seen in the listing |
|---|---|---|
| [3-pack](https://www.amazon.com/dp/B0GCLKZ8J4) | **$29.99** | Label strip and square marker visible. Package 1.74 lb, about 263 g each. Stainless base claimed: **check that it is magnetic**. $11.14 shipping plus import charges to Japan. |
| [2-pack, gold](https://www.amazon.com/dp/B0FHQSBQ7B) | $18.99 | **No marker visible.** 9 left. $9.72 shipping plus import charges to Japan. |
| [2-pack "with identification code"](https://www.amazon.com/dp/B0F3CTPQ1H) | $25.99 | Marker claimed in the title. |
| [Single](https://www.amazon.com/dp/B0CBH3B8GT) | $13.99 | No marker visible in the main photo. |
| [Single, 0.77 mm, QR](https://www.amazon.com/dp/B0DJR5FP1X) | $15.98 | Marker stated to work on X1C. 13.4 oz (380 g). |
| [Tinmorry, Japan](https://www.amazon.co.jp/dp/B0HCY183LB) | JPY 1,999 | Single. |
| Bambu textured PEI, [US](https://us.store.bambulab.com/products/bambu-textured-pei-plate) | $37.99 (search) | Free US shipping over $49 (search). |
| Bambu dual texture PEI, [Japan](https://jp.store.bambulab.com/products/bambu-dual-texture-pei-plate) | JPY 4,780 shown | Variant for this price not confirmed. |

**Shape, from listing photos:**
- **Rear edge:** a centred tab with a long narrow slot. Scaled from the photo: about 68 mm wide, 8 mm deep, slot about 45 mm long (+/- 3 mm).
- **Front edge:** an offset strip about 10 mm deep and roughly 185 mm wide. It carries the marker, a label, and a small round hole or dot on one design.
- The rear tab matters: the start G-code wipes the nozzle on "exposed steel" at about X124 to 135, Y253 to 264.

### B2. Motors

| Item | US | Japan |
|---|---|---|
| NEMA17, 40 mm | [$12.99, 0.44 Nm](https://www.amazon.com/dp/B0FP1QQ1NT); [3 for $29.69, 0.41 Nm](https://www.amazon.com/dp/B0FHHT93RS) | [JPY 2,266, 0.4 Nm](https://www.amazon.co.jp/dp/B0F51FVWHF) |
| NEMA17, planetary 5.18:1 | [$35.99](https://www.amazon.com/dp/B0FHHW2VD8) | not checked |
| JGY-370 12 V worm | [2 for $15.97, 10 rpm](https://www.amazon.com/dp/B0CYFXS1YY) | [JPY 2,870, 10 rpm](https://www.amazon.co.jp/dp/B0H5MCY92V) |
| MG996R, 360 degrees | [5 for $21.00](https://www.amazon.com/dp/B0HCZDM2XX) | [JPY 4,409](https://www.amazon.co.jp/dp/B0HVSZ1YX5), quantity and angle vary |
| 25 kg cm servo | [$14.99](https://www.amazon.com/dp/B0CG678Y3D) | not checked |
| 35 kg cm servo | [$21.99](https://www.amazon.com/dp/B08N525FDV); [2 for $39.99](https://www.amazon.com/dp/B0C69KF77Q) | not checked |

No NEMA17 worm gearbox was found, only NEMA23 types from [$33.60](https://www.amazon.com/dp/B0G1YLFJDW).

### B3. Electronics

- **A4988:** [5 for $9.98](https://www.amazon.com/dp/B0F93ZXLGW); [5 for JPY 1,199](https://www.amazon.co.jp/dp/B0CLR2KJC1).
- **DRV8825:** [5 for $15.21](https://www.amazon.com/dp/B01NCE3ZW1).
- **TMC2209:** [2 for $11.99](https://www.amazon.com/dp/B0FKG2PZLZ); [2 for JPY 1,500](https://www.amazon.co.jp/dp/B0CFMHDMW7).
- **ESP32, 38 pin:** [3 for $17.99](https://www.amazon.com/dp/B0CNYK7WT2); [2 for JPY 1,614](https://www.amazon.co.jp/dp/B0H66BCZWT).
- **Expansion board:** [2 for $7.99](https://www.amazon.com/dp/B0G1S9CRLH); [screw terminal type $11.99](https://www.amazon.com/dp/B0BYS6THLF); [2 for JPY 1,370](https://www.amazon.co.jp/dp/B0HR9CV8GL).
- **MKS DLC32 V2.1:** [$19.89 plus $4.89 delivery](https://www.amazon.com/dp/B0GQT1WTS8), but the selected variant reads "Protect Cover", so it **may not be the board**. AliExpress [$14.33](https://www.aliexpress.us/item/3256811921315696.html) (search).

### B4. Power supplies

| Rating | US | Japan |
|---|---|---|
| 12 V 3 A | [$9.99, ETL](https://www.amazon.com/dp/B0GVJQMVLP) | [JPY 1,499, PSE](https://www.amazon.co.jp/dp/B07D74XPZC) |
| 24 V 2 A | [$13.99, UL claimed](https://www.amazon.com/dp/B0D28ZWGGF); [$17.99, ETL](https://www.amazon.com/dp/B0FPLW9TSK) | [JPY 1,800](https://www.amazon.co.jp/dp/B0DYY2N6DK), PSE not confirmed |
| 5 V 3 A | [$12.99, ETL](https://www.amazon.com/dp/B089GWVT61) | [JPY 1,780, PSE](https://www.amazon.co.jp/dp/B09HQNFPVF) |

### B5. Motion parts

- **GT2, 5 m plus 8 pulleys (20T, 5 mm):** [$13.99](https://www.amazon.com/dp/B07XG9JN5B). Japan: [2 m plus 2 pulleys, JPY 950](https://www.amazon.co.jp/dp/B0711ZHCNJ).
- **608ZZ:** [20 for $6.99](https://www.amazon.com/dp/B0DYNNW8N8); [20 for JPY 677](https://www.amazon.co.jp/dp/B0H4QCLMP3).
- **625ZZ:** [10 for $5.99](https://www.amazon.com/dp/B0GCZBM45C).
- **8 mm rod, 400 mm:** [2 for $11.99](https://www.amazon.com/dp/B0BQBX3SCB); [2 for JPY 1,480](https://www.amazon.co.jp/dp/B08XYLX1MB).
- **5 mm rod, 400 mm:** [2 for $8.09](https://www.amazon.com/dp/B0HPFPB22M); [10 for $17.99](https://www.amazon.com/dp/B0FYCGC7PW).

### B6. Aluminium

MonoTaRO tax-included prices. The result pages did not show the length for most items.

| Profile | MonoTaRO | US |
|---|---|---|
| Angle 10x10x1 | [JPY 417](https://www.monotaro.com/s/q-%E3%82%A2%E3%83%AB%E3%83%9F%E3%82%A2%E3%83%B3%E3%82%B0%E3%83%AB%2010x10x1/) | [Home Depot 1/2 in x 1/16 in, 8 ft, $13.98](https://www.homedepot.com/p/Everbilt-1-2-in-x-8-ft-1-16-in-Thick-Aluminum-Angle-6444/332733232) (search) |
| Angle 15x15x1.5 | [JPY 461 to 538](https://www.monotaro.com/s/q-%E3%82%A2%E3%83%AB%E3%83%9F%E3%82%A2%E3%83%B3%E3%82%B0%E3%83%AB%2015%2015/) (search) | Not found |
| Angle 20x20x2 | [JPY 1,208](https://www.monotaro.com/s/q-%E3%82%A2%E3%83%AB%E3%83%9F%E3%82%A2%E3%83%B3%E3%82%B0%E3%83%AB%2020x20x2/) | [Home Depot 1 in x 1/16 in, 4 ft, $12.98](https://www.homedepot.com/p/Everbilt-1-in-x-48-in-Aluminum-Angle-with-1-16-in-Thick-43090/202183477) (search) |
| Channel 10x10x1 | [10x10x1.6 from JPY 549](https://www.monotaro.com/s/q-%E3%82%A2%E3%83%AB%E3%83%9F%E3%83%81%E3%83%A3%E3%83%B3%E3%83%8D%E3%83%AB%2010x10x1/) | Not found |
| 2020, 1 m | Amazon Japan: [4 for JPY 2,477](https://www.amazon.co.jp/dp/B0C93M7Q9F) | [4 for $38.99](https://www.amazon.com/dp/B0D8B54WQ6) |

Amazon US angle is expensive ([two 36 in pieces, $26.99](https://www.amazon.com/dp/B0G4M4RJWF)).

### B7. Switches

- **KW12-3 with lever:** [10 for $6.29](https://www.amazon.com/dp/B07X142VGC).
- **Endstop modules with 1 m cable, no soldering:** [6 for $11.99](https://www.amazon.com/dp/B07PCN6T6F).
- **V-153-1C25, Japan:** [10 for JPY 1,191](https://www.amazon.co.jp/dp/B0DFWRXHQT).

### B8. Adhesive

- **3M VHB 5952:** 93 C long term, 149 C short term ([3M data sheet](https://multimedia.3m.com/mws/media/2369604O/3m-vhb-tape-5952-technical-data-sheet.pdf), search). [1/2 in x 15 ft, $9.95](https://www.amazon.com/dp/B01BT0A6MG); [12 mm x 10 m, JPY 1,632](https://www.amazon.co.jp/dp/B0CX522XR4). 80 C leaves little margin (inference).
- **J-B Weld Original:** 550 F (288 C), [$6.98 at Home Depot](https://www.homedepot.com/p/J-B-Weld-Two-1-oz-Twin-Tube-Cold-Weld-Epoxy-8265-s/100189012) (search). Better suited to 80 C (inference).

### B9. Budget check (US, before shipping and tax)

3 plates 29.99, one NEMA17 12.99, A4988 9.98, ESP32 17.99, 12 V supply 9.99, belt set 13.99, switches 6.29, 608 bearings 6.99, two 8 mm rods 11.99: **$120.20**. No frame or second motor included.

## C. X1C control

**Current firmware:** [01.12.01.00, 2026-10-21](https://wiki.bambulab.com/en/x1/manual/X1-X1C-firmware-release-history).

| Function | LAN Only plus Developer Mode |
|---|---|
| Official scope | [Bambu](https://wiki.bambulab.com/en/knowledge-sharing/enable-developer-mode): opens MQTT, live stream and FTP. Since 01.08.05.00, without Developer Mode, unauthorised commands are rejected. |
| FTPS | **At risk.** One X1C on 01.12.00.00: login and listing work, every upload returns [553](https://github.com/DMontgomery40/bambu-printer-mcp/pull/128), even after a card reformat. Bambu Studio still prints. No report found that confirms or refutes this on 01.12.01.00. |
| `project_file` start | In that same report, printing worked through Bambu's network plug-in. A direct MQTT start on 01.12 is not independently confirmed. |
| `gcode_line` | Printloom sends `G90 / G1 Z200` to the idle X1C. Its firmware version is not stated. |
| Status | MQTT login works on 01.12.00.00 (same report). |
| Camera | Local RTSPS [worked on 01.12.01.00](https://github.com/abdel-darwish-27/bambu-cloud-mcp/issues/70). LAN Only Liveview must be on. |

Without Developer Mode, a client on 01.12.01.00 triggers HMS [0500-0500-0001-0007](https://github.com/maziggy/bambuddy/issues/4062), "MQTT command verification failed".

**"Plate cleared" confirmation:** the 01.12.00.00 note covers only "after a **farm** print job completes", meaning Bambu Farm Manager. I found no report that it blocks a LAN start, and no documented setting to switch it off. [BamDude](https://docs.bamdude.top/features/printer-control/) states that the printer accepts a new print from FINISH, and that its own "clear plate" flag is server side only. Not verified for X1C on 01.12.

**Moving the bed when idle:**
- [Bambuddy](https://wiki.bambuddy.cool/features/printer-control/) jogs with `G91 / G1 Z / G90` and says soft endstops are not applied to MQTT G-code. It measured this on an H2D.
- BamDude says Z is usually not referenced after a print. It reads `home_flag` and asks for homing first.
- Homing raises the bed: never home with a gripper inside.
- Safer: put the bed move in the job's end G-code. The [stock end code](https://github.com/bambulab/BambuStudio/tree/master/resources/profiles/BBL/machine) already lowers the bed to part height + 98 mm, or Z248 for tall parts.

**Missing plate:**
- Bambu says the X1 [stops printing](https://wiki.bambulab.com/en/studio-handy/print-options) if the plate is missing or the wrong type, when detection is enabled.
- In the stock X1C start code (dated 2025-10-31) the order is: `M190` bed heat, nozzle heat and purge, `G28 Z`, nozzle wipe, then `M972 S5` ("check scanner clarity"). A [user](https://forum.bambulab.com/t/after-firmware-update-x1c-not-detecting-textured-pei-plate-id/153620) identifies that block as the plate check. It can be moved to just after "reset machine status", so it runs **before heating**. It still homes Z first.
- Another user reports that resuming after a missing plate stop [damaged plate and nozzle](https://forum.bambulab.com/t/build-plate-detection-before-heating-and-bed-calibration/2690). Cancel and restart instead.
- Codes: HMS [0C00-0300-0002-000C](https://wiki.bambulab.com/en/x1/troubleshooting/hmscode/0C00_0300_0002_000C) (marker not detected). [Error list](https://wiki.bambulab.com/en/hms/error-code): 0C00-8009 (marker not found), 0300-8006 (marker not detected), 0300-8019 (no plate placed), 0C00-800A and 0300-8011 (wrong plate). Which one the X1C sends is not confirmed. As decimal `print_error` values, 0C00-8009 = 201359369 and 0300-8019 = 50364441 (inference).

**Consequence:** use our own plate-present switch before sending any job; the marker check is only a second layer.

## D. Measurements

- **Magnet pull, X1C (the only measurement found):** a [forum user](https://forum.bambulab.com/t/build-plate-edge-lift-check-mag-sheet-field-strength/89650) pulled a 1 5/8 in washer (3/8 in hole) straight off the magnetic sheet. Photo values in grams:

| | Left | Centre | Right |
|---|---|---|---|
| Back | 575 | 740 | 640 |
| Middle | 200 | 740 | 120 |
| Front | 130 | 700 | 150 |

  The owner judged the sheet worn. The mean is 444 g over about 1,267 mm2. Scaled to a full plate, that is about 23 kgf (230 N) for a straight, all-at-once lift (inference). Peeling from one edge needs far less. **Sliding force: nothing found.**
- **Same photo:** top view of the bed in the chamber. Printed guides hide the rear corners; no scale.
- **Plate stops:** described only as registration tabs, [so low that plates slip over them](https://forum.bambulab.com/t/how-best-to-avoid-build-plate-misalignment/8002), low so that the nozzle clears them. No height given.

## Not found

1. Whole-plate pull-off force, and any sliding force.
2. Bed height over the door sill at lowest Z.
3. Gap between the plate's front strip and the closed door.
4. Shape and height of the rear plate stops.
5. Price, stock and shipping of the Gan Fan Ren kit.
6. Prices for JoBox and Printflow 3D, which are [named by a Bambuddy user](https://github.com/maziggy/bambuddy/issues/3575).
7. Independent reviews of AutoClear, FarmLoop or OTTOeject on an X1C.
8. A second FTPS result on 01.12, or any on 01.12.01.00.
9. X1C proof of a remote start from FINISH on 01.12.
10. Lowe's prices (blocked) and US shipping costs.

Items 2 to 4 need calipers on the owner's printer.

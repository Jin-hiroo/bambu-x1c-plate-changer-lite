# Return each plate to its own tray

Concept only. No hardware evidence. P = PUBLISHED, C = COMMUNITY, K = CALCULATED, S = SIMULATED, A = ASSUMED. Dimensions in mm. Source keys follow the supplied X1C facts. Identifiers are not measurements. All design quantities A unless marked.

The first tray is empty because its plate is printing. Return the entire job to that tray. Move the row sideways one pitch, take a blank and leave its tray empty for its return. No singulator, separate output rack, part contact or stack of prints. A printed stop at the last tray prevents wraparound.

Z gives a controlled gap and relative lift. It cannot move a sheet out through the door. XY can park or trip a low-force latch, but the head cannot pull from outside the chamber or lift independently of the bed. Keep all exchange hardware off the bed during probing and printing.

## Competing machines

All use the front opening. Prop the glass at its natural open stop with a removable printed stay (C about 90°, S8). PLA only (A). Keep door sensing and existing pause policy. If open-door operation pauses or requires confirmation, automatic running fails qualification. Never spoof the sensor. Costs K for five jobs including the stock sheet, using the basket below. Extra cost K per job before incremental freight, all added structure printed.

|Drive|Release, supply, collection and registration|Cost / extra|Likely failure|
|---|---|---|---|
|No added motor|Prewind separate falling filament weights. A bed-edge trip below the normal short-job range releases a tab clamp. Bed descends to peel, weight pulls onto an empty shelf. A counterweighted tower drops one detent to present the next individual blank. A second weight drives a tilted pusher to both rear stops, then Z rises to take the sheet. Each vacated shelf receives its own job.|$80.76 / $10.99 plus shelf, tower section and weight pair. Omit servo, supply and jack.|Unexpected Z excursion trips a stored-energy stroke. Tower imbalance changes every job.|
|Single continuous servo, preferred|Each tray is itself a tapered fork. Slide underneath to peel, then withdraw. Index the row, run the next tray in and strip the blank against both stops.|$90.63 / $10.99 plus fork, wheeled cradle, track pair and chain links.|Fork scuffs rubber or drags the new sheet forward.|
|Two continuous servos|Z peels against fixed retractable hooks. Powered pinch wheels on the margins draw onto a straight outbound train of pocketed carts. A second roller feeds from a higher sloping magazine through a thickness gate, rear edge first to both stops. A spring shoe lowers the front.|$99.96 / $10.99 plus cart, track pair and hopper extension. Add servo and jumper pack.|Double feed or wheel slip skews a sheet.|

The fork gives positive separation, no roller nip on a print, and short local peeling instead of hauling most of a sheet across the magnet. Its price is bench width.

## Proposed cycle

All commands, fixtures and limits below A unless marked. Plate coordinates follow S17, y positive inward from the body front. Z increases downwards. Set the bridge so its fork sole just skims the bare magnet at Z210. The quoted positions require a thickness correction from the owner's actual homed plate. Do not execute these as uncalibrated commands.

* Assemble keyed sections at most 200 × 180 × 45 with printed pins, captive sliding joints and snap locks. Clip bridge to base outside bed travel. Join cradles sideways at pitch 290. A printed weight and chain pull them through a two-pawl escapement. A rack under the bridge drives a crosspin through the active fork's transverse slot. Only a latched cradle unlocks travel. A rack cam alternates pickup and delivery. Lift off the stay, release base clips and slide away to remove. Fit and removal time unverified.
* Limit jobs to 100 high, 150 g total payload with a clear 15 perimeter around models. Account separately for purge lines. Exclude loose, rolling or top-heavy parts. Wait for matching running → finished, clean status, retained homing and P ≤35 °C (S24). Stock end parks P X100 Y265 and leaves Z at layer height +98 for this range, with reduced hold current (S12). Do not assume available Z thrust. Require fresh motion confirmation at every step (C S27 LAN Developer Mode and physical flags). No homing over a job.
* Move Z207. Empty fork advances to y −6 under the front lip. Lower bed to Z210, lifting the lip onto the nose. Advance to y232. Rounded, polished runners at x92–124 and 190–222 rise 0.08 per mm from a 1.4 nose. The stops oppose inward drag. A cam closes a compliant front-tab jaw clear of the marker. Lower to Z222 to break residual tail contact before retracting the fork and job together. Abort on sticking or displaced parts.
* At home, jaw stays on the finished tray. Verify bare bed and captured job. Loaded return releases exactly one pitch, empty return none. On the final tray omit indexing and stop. Set Z216. Bring the next fork with a clamped blank to y230. Side fences centre it. Raise bed to Z211.5. Advance to y232 under spring preload until both rear shoulders butt (P placement principle S19). A bridge-mounted floating front fence takes over from the opening jaw. Raise to Z210, withdraw fork under the restrained sheet and let the front follow the ramp down. Retract fence clear, check seating, raise to Z200 and recheck before start. This leaves room for P initial 30 descent and rear wipe to Y262.5 (S12).

### Checks and rejection limits

[check.py](check.py) uses P S17 outline 258 × 276. K both lanes have 10 lip. With a straight blank, top of fork under steel is K 1.4 + 0.08(232 − y). At Z211.5 rear shoulder gap K 0.82, rear tab gap K 0.18. Allow K 0.85 front travel on flattening. Magnetic snap and sag could consume all of this.

S minimum jamb margin 5.69 using P P1P width 315, A width 270, yaw ±1°, drift ±3 and centres 187–199. K nozzle reserve 83.31. A park nose 380 forward of body datum, beyond A 350 door reach. K travel 612, swept row width 2610. Interior and handle unverified. K slope 4.57° imposes 0.080 g downhill. Test mixed prints for slip at A ≤0.02 g acceleration.

[FS90R sheet](https://www.pololu.com/file/0J1867/FS90R.pdf) P stall 1.3 kgf·cm at 4.8 V. A quarter stall, 6:1 reduction, 55% efficiency and radius 8 give K 13.15 N. A 12 N vertical reaction, friction 0.2 each face and 2 N carriage drag predict K 7.81 N push. Fit a printed slip clutch at A 10 N. This protects the drive only. C washer readings (S18) cannot establish peel or allowable bed load.

## Permission to print

Independent host queue. Pico reads three printed spring contacts made from paired jumper tips at the drive (home, extended, index locked). Require transitions in order, bounded time and fresh challenge response. Test stuck, broken, skipped and power-loss cases. Loss or reboot disarms. No retained, buffered or retried starts. Send one job only after a new permit. Keep marker halt, levelling and firmware prompts. Never continue through an alarm.

Astra compares fresh camera views of bare bed and seated blank against references. Require a person to independently confirm the empty magnet, clean single sheet, both stops, flush edges, clear mechanism and intact output. Any uncertainty vetoes. A camera and travel switches cannot prove cleanliness or flatness. **Unattended R6 remains open.** Reject automatic release until deliberate debris, doubled, missing, stale-image and skew trials demonstrate independent coverage.

## Japan basket

P unit prices, K extensions. A ¥150/USD, existing host and bench. Filament excluded.

|Item|Cash|
|---|---:|
|[IdeaFormer DBS-QR-257](https://www.ideaformer-3d.com/products/ideaformer-double-sided-textured-pei-spring-steel-build-plate-with-qr-code-257-257mm-for-bambu-lab-x1-x1c-p1p-p1s-a1-3d-printer) 4 × $10.99|$43.96|
|Plate shipping allowance A|$20|
|[FS90R](https://akizukidenshi.com/catalog/g/g113206/) with horn|¥600|
|[Pico H](https://akizukidenshi.com/catalog/g/g118085) and [USB](https://akizukidenshi.com/catalog/g/g107607)|¥920 + ¥200|
|[Separate motor supply 5 V 2 A](https://akizukidenshi.com/catalog/g/g118205) and [terminal jack](https://akizukidenshi.com/catalog/g/g108849)|¥800 + ¥80|
|[10 plug leads](https://akizukidenshi.com/catalog/g/g103471/), common ground, no solder|¥800|
|[Akizuki freight](https://akizukidenshi.com/catalog/pages/news3.aspx)|¥600|
|Extra fasteners A|$0|

K **$90.63** including about $2.42 Japanese tax within ¥4,000 (A 10%). Import charges unknown. Plate freight plus import must stay under K $29.37. [Official X1 size](https://jp.store.bambulab.com/products/bambu-textured-pei-plate?id=51385480315172) P ¥5,014, out of stock. K four alone $133.71. Aftermarket P 257 square and advertised code require physical fit and correct native recognition. Never relabel.

## Three owner gates

* Before buying, manually sweep a printed fork coupon beneath the stock plate on a cold, stationary bed. Scale-test entry, withdrawal and tail separation. Reject above A 8 N horizontal or 12 N vertical, any scoring, bed movement or lost print.
* Gauge the complete path at proposed heights. Require A 3 clear below lip, 5 at sides, matching bridge height and unobstructed door.
* Measure rear stop overlap and actual landing with a blank. Require A ≥0.5 engagement at both stops before snap, flat wipe tab and ≤0.5 shift after withdrawal. Repeat with each purchased sheet. Failure of any gate retires this geometry.

# Everything needed for the X1 Carbon plate changer (`x1c-lite`, 4 jobs in a row)

The complete list: what to buy, what to print, what is there already. Prices and sources: [BOM.md](BOM.md). Printed parts in detail: [print_list.md](../cad/out/print_list.md). The list for the A1 mini: [FAIR_LIST.md](https://github.com/Jin-hiroo/bambu-a1mini-plate-changer-lite/blob/main/docs/FAIR_LIST.md) in `lite`.

**Already there:** Arduino UNO R3 with USB cable. **The A1 mini changer uses the same UNO:** if both machines are to stand at the same time, you need a second one, see section 9.

**Where:** "fair" = look for it at the 電子工作部品展. "shop" = more likely at a hardware store or online.

**When:** **1** = needed for [MEASURE.md](MEASURE.md), buy now. **2** = small and cheap; the plan says to wait for the "go" of MEASURE, but a good find at the fair is a small risk. **3** = only after MEASURE parts A to D have all ended with "go".

## 1. Rail

There is nothing to buy: no linear rail (リニアレール) and no aluminium angle. The whole track and the ladder that runs in it are printed.

## 2. Plates

| ✓ | Part | Need | When | Where | Check |
|---|---|---|---|---|---|
| [ ] | Textured PEI plate 257 x 257 mm for the X1 Carbon | 3 (the fourth came with the printer) | 3 | shop | marker (square code) for the X1, front lip and rear tab like the original, a magnet sticks. Front lip to rear tab as long as on your own plate, within 0.3 mm. Buy one first and measure it |

## 3. Electronics

| ✓ | Part | Need | Buy | When | Where | Check |
|---|---|---|---|---|---|---|
| [ ] | Endstop switch board with lever and cable (メカニカルエンドストップ) | 7 | 10 | 2 | fair | board **40 x 16 mm**, plain lever, cable about 70 cm |
| [ ] | CNC shield **V3** for the Arduino UNO (CNCシールド V3) | 1 | 1 | 3 | fair or shop | V3 for the UNO, not V4 for the Nano. Two jumper caps with it |
| [ ] | Stepper driver **A4988** with heat sink (ステッピングモータードライバ) | 1 | 2 or more | 3 | fair or shop | plugged in the wrong way round it burns, so take a spare |
| [ ] | Stepper motor **NEMA17** (ステッピングモーター), with cable | 1 | 1 | 3 | fair or shop | 42 x 42 mm, body **40 mm** long, **0.4 Nm or more**, 1.5 A, 1.8 degrees per step, shaft 5 mm **with a flat (Dカット)**, 4-pin plug that fits the shield (2.54 mm) |
| [ ] | Power supply (ACアダプター) **12 V, 3 A**, round plug 5.5 x 2.1 mm, PSE mark | 1 | 1 | 3 | fair or shop | plus on the inside is usual; check it before connecting |
| [ ] | Adapter from the round plug to screw terminals (DCジャック 端子台 変換) | 1 | 1 | 3 | fair | 5.5 x 2.1 mm, socket side. Not needed if the supply comes with one |
| [ ] | Two-wire cord for the 12 V (2芯コード) | 30 cm | 1 m | 2 | fair | at least **0.5 mm2**. No jumper wire |
| [ ] | Wire to lengthen two switch cables | 2 x 2 x 30 cm | 2 m | 2 | fair | thin wire or jumper wires do. The 13 of the kit are used up by the A1 mini |

## 4. Screws and small parts

All screws are M3 hex socket (六角穴付きボルト). Length without the head. **Never take a longer one than written:** it comes out on the other side, where plates and gear pass. No nuts: the screws cut their own thread into the print.

| ✓ | Part | Need | Buy | When | Where |
|---|---|---|---|---|---|
| [ ] | M3 x 8 | 43 | 50 | 2 | fair or shop |
| [ ] | M3 x 10 | 4 | 10 | 2 | fair or shop |
| [ ] | M3 x 12 | 78 | 100 | 2 | fair or shop |
| [ ] | M3 x 16 | 2 | from the pack for the A1 mini | 2 | fair or shop |
| [ ] | M3 x 20 | 2 | 5 | 2 | fair or shop |
| [ ] | Cable ties (結束バンド), 2.5 mm wide, at least 140 mm long | 25 | 50 | 2 | fair or shop |
| [ ] | Insulating tape (絶縁テープ) | 1 | 1 | 2 | fair or shop |
| [ ] | **Flexible** silicone that stands heat (耐熱シリコーン), such as Permatex Ultra Black, 260 C | 1 tube, about 85 g | 1 | 3 | shop |

The silicone holds the printed strips on the plates. **No epoxy and no instant glue:** the plate would bend when it gets warm.

## 5. Printed parts

| ✓ | Part | Need | Buy | When |
|---|---|---|---|---|
| [ ] | PETG filament | about 1.82 kg (sliced) for 62 pieces | 3 rolls of 1 kg: two cover it with only about 180 g to spare, less than two failed walls, and test prints come on top | 1: one roll. The other two: 3 |

PLA does not do: it creeps at the warm door.

Sliced in Bambu Studio 02.09.02.65 on 2026-12-26 with the settings of the print list, Bambu PETG HF, 0.4 mm nozzle. Failed prints and test prints are not included. About 43 to 44 hours on 17 to 26 beds.

**Do not trust auto-arrange with the long parts:** on 3 of 17 beds it put a part or its brim over the edge or into the blocked front left corner, without a warning. Print `rung` diagonally, as the file is drawn; turned straight it does not fit. `rung_end` has more room diagonally too. Leave a few millimetres to the edge of the bed.

## 6. For measuring

| ✓ | Part | Need | When | Where |
|---|---|---|---|---|
| [ ] | Luggage scale to 50 kg (ラゲッジスケール) | 1, the same as for the A1 mini | 1 | fair or shop |
| [ ] | Double-sided mounting tape (両面テープ), **0.5 to 0.7 mm** thick, firm acrylic core for car trims (アクリルフォーム, 車外装用) | 1 roll, cut to 5 mm width | 1 | shop. No soft white foam |
| [ ] | Wooden batten (角材) 20 x 20 mm | 2 pieces of 55 mm | 1 | shop |
| [ ] | Strong cord, a straight stick of 280 mm, card 0.5 mm thick, paper tape, books | a little | 1 | at home |

## 7. Tools

| ✓ | Tool | For |
|---|---|---|
| [ ] | Caliper (ノギス), jaws at least 25 mm long; ruler; set square (スコヤ) | measuring, placing the track |
| [ ] | Straight edge of 280 mm or more (直定規) | checking strips and teeth |
| [ ] | Hex key 2.5 mm, best with a ball head (ボールポイント六角レンチ) | 129 screws, a few in a narrow place |
| [ ] | Small dry screwdriver, side cutters (ニッパー) | setting the motor's strength, cable ties |
| [ ] | 2 clamps (クランプ) that open at least 60 mm | test of the glued strips |
| [ ] | Sandpaper 240 (紙やすり), alcohol for cleaning | strips and plates before gluing |
| [ ] | A weight of about 1 kg | on the silicone for 24 hours |

No soldering, no sawing. Also needed: a computer that stays on beside the printer, with a free USB port.

**Room:** 1.05 m in front of the printer and 0.45 m wide, on the same table; the ladder comes out up to 4 cm farther.

## 8. Cost

| Part | Yen, about |
|---|---|
| 3 plates at 1,999 (Tinmorry) | 5,997 |
| Motor | 2,266 |
| 12 V supply | 1,499 |
| A4988 drivers, pack of 5 | 1,199 |
| CNC shield (estimate) | 1,000 |
| 7 switches, bought as 10 (estimate) | 1,900 |
| Screws (estimate) | 1,000 |
| Silicone (estimate) | 1,000 |
| Cable ties (estimate) | 200 |
| **Sum**, tax included | **16,100** |

Prices were looked up on 2026-12-24. Not in the sum: shipping, filament, tools, section 6, terminal adapter, wires, a second UNO.

## 9. If you build both machines

| Part | A1 mini | X1 Carbon | Buy together |
|---|---|---|---|
| Arduino UNO R3 with USB cable | 1 | 1 | **1 more**, you have one. A copy (互換機) does |
| Endstop switch boards | 5 | 7 | 15, all from one lot |
| M3 x 16 | 35 | 2 | 50 |
| Cable ties, 2.5 to 3.6 mm wide, 140 to 200 mm long | 16 | 25 | 100 |
| PETG | 0.79 kg | 1.82 kg | 3 rolls of 1 kg cover both with about 390 g to spare; a fourth is only a reserve |
| Luggage scale | 1 | 1 | 1 |

The other parts are not shared: the servo is only for the A1 mini, motor, shield, driver and 12 V supply only for the X1 Carbon. The plates of the two printers have different sizes.

## 10. Do not buy

Linear rails, aluminium angle, V-slot or 2020 extrusion, belts, bearings, servo, ESP32, relays, optical sensors, breadboard, a 24 V supply, epoxy.

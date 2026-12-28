# Third-party material

| Files | Origin | License |
|---|---|---|
| `control/x1cqueue/profiles/*.gcode` | the printer maker's start and end code, from the profiles of [Bambu Studio](https://github.com/bambulab/BambuStudio) | [AGPL-3.0](LICENSES/AGPL-3.0.txt) |
| `control/tests/real/*.gcode.3mf` | test cubes sliced with Bambu Studio or [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer); they contain the same start and end code and profile settings | [AGPL-3.0](LICENSES/AGPL-3.0.txt) for that code |
| `gcode/end_x1c_lite.gcode` | Bambu's end code, changed on 2026-12-24: the bed stops higher | [AGPL-3.0](LICENSES/AGPL-3.0.txt) |
| `research/frame.png` | sections of Bambu Lab's P1P frame model | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `research/plate.png` | sections of the plate model `bbl-3dp-X1.stl` from Bambu Studio | [AGPL-3.0](LICENSES/AGPL-3.0.txt) |

`research/frame.py` and `research/plate.py` read those two models. The models are not in this repository, so the scripts do not run without them; their pictures are here.

"""Batch 38 verification stills (453-456): Taihe terrace gutter openings & seated cheek walls, Taihedian chiwen full sculpted geometry restoration, Taihe South Door exterior steps grounded on terrace, Nine-Dragon Screen backing wall & Imperial Garden cypress clearance."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (453, "三台排水明沟阶口让位与垂带落座近景", PALACE, (28.0, -142.0, 9.5), (0.0, -118.0, 3.2), 38.0, False, "宫城"),
    (454, "太和殿正脊吻兽与剑把完整几何复原近景", PALACE, (22.0, -108.0, 36.0), (0.0, -88.0, 33.2), 55.0, False, "宫城"),
    (455, "太和南门外接阶落座三台连座近景", PALACE, (9.5, -108.5, 11.2), (0.0, -101.0, 8.6), 42.0, False, "宫城"),
    (456, "宁寿宫九龙壁背墙让位与御园堆秀山柏树复核", PALACE, (295.0, 102.0, 5.2), (295.0, 117.0, 2.0), 38.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(38, VIEWS)

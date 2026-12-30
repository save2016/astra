"""Batch 26 stills (369-376): Six roofs single exposed ornaments & Three Gardens height hierarchy."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

SHOTS = [
    (369, "坤宁宫正脊中缝与两端外露近景", PALACE, (18.0, 276.0, 26.0), (0.0, 296.0, 22.0), 36.0, False, "宫城"),
    (370, "坤宁宫正脊中缝与两端外露灰模", PALACE, (18.0, 276.0, 26.0), (0.0, 296.0, 22.0), 36.0, True, "宫城"),
    (371, "文渊阁黑瓦绿剪边脊饰中缝与两端近景", PALACE, (238.0, -184.0, 20.5), (255.0, -165.0, 16.5), 36.0, False, "宫城"),
    (372, "文渊阁黑瓦绿剪边脊饰中缝与两端灰模", PALACE, (238.0, -184.0, 20.5), (255.0, -165.0, 16.5), 36.0, True, "宫城"),
    (373, "御景亭唯一外露宝顶近景", PALACE, (36.0, 426.0, 19.5), (48.0, 438.5, 16.8), 38.0, False, "宫城"),
    (374, "慈宁宫花园临溪亭唯一外露宝顶近景", PALACE, (-330.0, 29.0, 11.8), (-342.0, 41.0, 9.2), 38.0, False, "宫城"),
    (375, "建福宫花园延春阁唯一外露宝顶近景", PALACE, (-278.0, 391.0, 19.2), (-296.0, 409.0, 16.2), 36.0, False, "宫城"),
    (376, "乾隆花园符望阁抬升后唯一外露宝顶近景", PALACE, (228.0, 398.0, 21.0), (246.0, 417.0, 18.0), 36.0, False, "宫城"),
]

render_shots(26, SHOTS)
print("Batch 26 stills 369-376 complete.")

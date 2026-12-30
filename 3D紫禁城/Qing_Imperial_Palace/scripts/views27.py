"""Batch 27 stills (377-384): Taihedian doorway/throne/caisson sightlines, chiwen ends, gable brackets, Zhonghedian & Baohedian."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

SHOTS = [
    (377, "太和殿正脊东西两端正吻全环境对照", PALACE, (0.0, -108.0, 36.5), (0.0, -75.0, 32.5), 32.0, False, "宫城"),
    (378, "太和殿正脊东西两端正吻全环境灰模", PALACE, (0.0, -108.0, 36.5), (0.0, -75.0, 32.5), 32.0, True, "宫城"),
    (379, "太和殿门口望向宝座视线静图", PALACE, (0.0, -89.5, 11.2), (0.0, -75.0, 11.5), 26.0, False, "宫城"),
    (380, "太和殿御座区仰望藻井视线静图", PALACE, (0.0, -82.0, 11.5), (0.0, -75.0, 21.5), 24.0, False, "宫城"),
    (381, "太和殿东山内柱与梁架斗栱无穿模近景", PALACE, (12.0, -82.0, 15.0), (25.0, -75.0, 17.6), 28.0, False, "宫城"),
    (382, "太和殿东山内柱与梁架斗栱无穿模灰模", PALACE, (12.0, -82.0, 15.0), (25.0, -75.0, 17.6), 28.0, True, "宫城"),
    (383, "中和殿内四柱与宝座肩舆近景", PALACE, (0.0, -24.5, 10.6), (0.0, -14.0, 10.4), 26.0, False, "宫城"),
    (384, "保和殿七扇座屏与宴仪净区边界近景", PALACE, (0.0, 34.0, 10.8), (0.0, 45.6, 10.5), 26.0, False, "宫城"),
]

render_shots(27, SHOTS)
print("Batch 27 stills 377-384 complete.")

"""Batch 30 stills (401-408): Nine-Dragon Screen & Huangjimen lions/splay walls, Wenyuange square pool, Changyinge 3 trapdoors/windlass & Yueshilou sightline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

SHOTS = [
    (401, "宁寿宫九龙壁与皇极门八字影壁铜狮根部近景", PALACE, (282.0, 114.0, 3.5), (298.0, 126.0, 1.8), 32.0, False, "宫城"),
    (402, "宁寿宫九龙壁与皇极门八字影壁铜狮根部灰模", PALACE, (282.0, 114.0, 3.5), (298.0, 126.0, 1.8), 32.0, True, "宫城"),
    (403, "文渊阁方池四边石栏与中桥口实测近景", PALACE, (236.0, -196.0, 6.5), (255.0, -183.0, 1.2), 32.0, False, "宫城"),
    (404, "文渊阁方池四边石栏与中桥口灰模", PALACE, (236.0, -196.0, 6.5), (255.0, -183.0, 1.2), 32.0, True, "宫城"),
    (405, "畅音阁寿台三口地井盖板近景", PALACE, (336.0, 299.0, 4.2), (344.0, 290.2, 1.5), 34.0, False, "宫城"),
    (406, "畅音阁福台顶层天井绞盘支承特写", PALACE, (334.0, 304.0, 15.8), (344.0, 291.0, 16.2), 32.0, False, "宫城"),
    (407, "畅音阁福台顶层天井绞盘支承灰模", PALACE, (334.0, 304.0, 15.8), (344.0, 291.0, 16.2), 32.0, True, "宫城"),
    (408, "阅是楼二层看戏廊望向畅音阁三层戏台视线", PALACE, (344.0, 318.0, 6.8), (344.0, 292.0, 7.8), 26.0, False, "宫城"),
]

render_shots(30, SHOTS)
print("Batch 30 stills 401-408 complete.")

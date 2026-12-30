"""Batch 28 stills (385-392): Qianqinggong plaque, Yangxindian throne/curtain, 12 courtyards well pavilion, Qianqiuting & Wanchunting unobstructed views."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

SHOTS = [
    (385, "乾清宫正大光明匾额与东西仙楼近景", PALACE, (0.0, 196.0, 5.6), (0.0, 207.5, 6.2), 26.0, False, "宫城"),
    (386, "养心殿御案至窗棂与东暖阁帘剖视", PALACE, (-101.0, 199.5, 3.8), (-94.0, 205.2, 4.2), 26.0, False, "宫城"),
    (387, "养心殿御案至窗棂与东暖阁帘灰模", PALACE, (-101.0, 199.5, 3.8), (-94.0, 205.2, 4.2), 26.0, True, "宫城"),
    (388, "御花园千秋亭无遮挡全形与落地近景", PALACE, (-12.0, 368.0, 9.5), (-24.5, 386.0, 3.5), 28.0, False, "宫城"),
    (389, "御花园千秋亭无遮挡全形与落地灰模", PALACE, (-12.0, 368.0, 9.5), (-24.5, 386.0, 3.5), 28.0, True, "宫城"),
    (390, "御花园万春亭无遮挡全形与落地近景", PALACE, (12.0, 368.0, 9.5), (24.5, 386.0, 3.5), 28.0, False, "宫城"),
    (391, "御花园万春亭无遮挡全形与落地灰模", PALACE, (12.0, 368.0, 9.5), (24.5, 386.0, 3.5), 28.0, True, "宫城"),
    (392, "东六宫景仁宫院落井亭与影壁近景", PALACE, (72.0, 194.0, 7.5), (96.0, 205.0, 2.5), 30.0, False, "宫城"),
]

render_shots(28, SHOTS)
print("Batch 28 stills 385-392 complete.")

"""Batch 29 stills (393-400): Palace walls merlon vs inner parapet, corner tower wings, horse ramp, moat bridge & culvert grate."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

SHOTS = [
    (393, "东城墙垛身瞭望口与内宇墙高差剖视", PALACE, (392.0, -180.0, 14.5), (376.5, -150.0, 10.5), 35.0, False, "宫城"),
    (394, "东城墙垛身瞭望口与内宇墙高差灰模", PALACE, (392.0, -180.0, 14.5), (376.5, -150.0, 10.5), 35.0, True, "宫城"),
    (395, "西南角楼内外不对称抱厦俯斜视", PALACE, (-348.0, -452.0, 26.0), (-376.5, -480.0, 15.0), 32.0, False, "宫城"),
    (396, "西南角楼内外不对称抱厦灰模", PALACE, (-348.0, -452.0, 26.0), (-376.5, -480.0, 15.0), 32.0, True, "宫城"),
    (397, "东墙内马道坡脚坡中至墙顶通行近景", PALACE, (348.0, -295.0, 8.5), (370.5, -276.0, 5.0), 32.0, False, "宫城"),
    (398, "午门护城河三券石桥水面与券口近景", PALACE, (28.0, -545.0, 5.5), (0.0, -525.0, 0.5), 35.0, False, "宫城"),
    (399, "午门东涵洞闸口栅条与驳岸剖面近景", PALACE, (68.0, -548.0, 4.2), (56.0, -504.0, -0.2), 40.0, False, "宫城"),
    (400, "午门东涵洞闸口栅条与驳岸剖面灰模", PALACE, (68.0, -548.0, 4.2), (56.0, -504.0, -0.2), 40.0, True, "宫城"),
]

render_shots(29, SHOTS)
print("Batch 29 stills 393-400 complete.")

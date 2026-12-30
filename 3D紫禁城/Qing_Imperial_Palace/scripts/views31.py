"""Batch 31 stills (409-414): Full-city common-datum aerial, Beijing central axis alignment, western outer precincts (Wuying/Cining/Shoukang)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE
from render_batch_stills import render_shots

SHOTS = [
    (409, "宫城四垣三套尺寸与四角楼控制点俯视", PALACE, (0.0, -40.0, 1280.0), (0.0, 0.0, 0.0), 32.0, False, "宫城"),
    (410, "北京城全城同基准中轴对位俯视", CITY, (0.0, -120.0, 1580.0), (0.0, -80.0, 0.0), 30.0, False, "北京城"),
    (411, "北京城全城同基准中轴对位灰模", CITY, (0.0, -120.0, 1580.0), (0.0, -80.0, 0.0), 30.0, True, "北京城"),
    (412, "西侧慈宁宫花园与西城墙内皮净距俯斜视", PALACE, (-260.0, -40.0, 120.0), (-340.0, 60.0, 5.0), 35.0, False, "宫城"),
    (413, "西侧武英殿与外围院落现状俯斜视", PALACE, (-160.0, -340.0, 95.0), (-255.0, -210.0, 5.0), 35.0, False, "宫城"),
    (414, "神武门至景山北中轴衔接俯斜视", CITY, (120.0, 480.0, 110.0), (0.0, 600.0, 5.0), 35.0, False, "北京城"),
]

render_shots(31, SHOTS)
print("Batch 31 stills 409-414 complete.")

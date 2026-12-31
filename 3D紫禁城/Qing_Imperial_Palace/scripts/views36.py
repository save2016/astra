"""Batch 36 verification stills (444-448): manifold Three Terraces & lower stairs, drain outfall north of Inner Golden Water River, Imperial Garden migrated walkway & seated cypresses, Yangxindian cleared rear wall, palace overview."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (444, "三台流形台芯与暗沟留孔及御路下层衔接近景", PALACE, (18.0, -128.0, 7.5), (0.0, -110.0, 2.2), 42.0, False, "宫城"),
    (445, "三台暗沟内金水河北岸铜栅出水口近景", PALACE, (33.0, -384.0, 1.8), (28.0, -378.8, -0.8), 45.0, False, "宫城"),
    (446, "御花园甬路石基与古柏齐地避让红墙近景", PALACE, (45.0, 415.0, 6.0), (59.5, 427.5, 3.2), 38.0, False, "宫城"),
    (447, "养心殿前殿隔扇与后墙通道清理后近景", PALACE, (-98.0, 203.0, 4.2), (-98.0, 211.5, 3.2), 36.0, False, "宫城"),
    (448, "紫禁城外朝三台与内廷全景复核", PALACE, (145.0, -195.0, 92.0), (0.0, 20.0, 10.0), 32.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(36, VIEWS)

"""Batch 46 verification stills (485-488): Donghuamen wing wall & East Wall north seamless Y=-198.5 butt joint, Imperial Garden north red wall stepped over Z=0.16 royal road, Yangxin Hall Y=214.28 balustrade panels & Chuangtang sub-base flush seating, and Taihemen south carved royal ramp seated on Z=0.161 royal road."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (485, "东华门接墙1与东墙北段Y=-198.5无缝对接与堞墙齐平近景", PALACE, (397.0, -184.0, 14.5), (376.5, -198.5, 8.5), 42.0, False, "宫城"),
    (486, "御花园北墙跨Z=0.16中轴御路分段落座清零近景", PALACE, (12.0, 408.0, 5.0), (0.0, 421.0, 1.8), 38.0, False, "宫城"),
    (487, "养心殿Y=214.28望柱间栏板分段与穿堂台基齐平近景", PALACE, (-74.0, 219.0, 4.2), (-86.0, 214.28, 1.8), 36.0, False, "宫城"),
    (488, "太和门南御路石底端坐落Z=0.161中轴御路清零近景", PALACE, (8.5, -356.0, 3.2), (0.0, -348.5, 0.8), 40.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(46, VIEWS)

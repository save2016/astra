"""Batch 43 verification stills (473-476): Qianqinggong sundial/measure full clearance, Wumen connecting wall x South Wall East 2 mm joint, Tianyi Gate 3-clash clearance (marble, yellow tile, ground), and Tianyi Gate south wing wall seating overview."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (473, "乾清宫月台日晷嘉量北移15cm完全清零近景", PALACE, (24.0, 174.0, 7.0), (4.0, 187.6, 3.2), 45.0, False, "宫城"),
    (474, "午门接墙1与南墙东段2mm伸缩缝清零近景", PALACE, (76.0, -498.0, 12.0), (61.5, -476.5, 5.5), 42.0, False, "宫城"),
    (475, "天一门券门影壁与御花园黄瓦台基三穿插清零近景", PALACE, (18.0, 350.0, 7.5), (0.0, 368.0, 2.5), 38.0, False, "宫城"),
    (476, "御花园天一门南翼墙落座与地坪衔接总览", PALACE, (-28.0, 352.0, 9.0), (-8.0, 368.0, 2.5), 36.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(43, VIEWS)

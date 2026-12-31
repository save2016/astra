"""Batch 44 verification stills (477-480): Inner Court steps/platform seated on Z=0.16 central royal road, Qianqinggong north balustrade panels between marble posts, Rear Three Palaces avenue balustrade panels between marble posts, and Jiaotaidian/Kunninggong connecting terrace overview."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (477, "坤宁门内廷接阶与台身坐落御路铺地清零近景", PALACE, (18.0, 316.0, 7.5), (0.0, 330.0, 1.5), 40.0, False, "宫城"),
    (478, "乾清宫北侧望柱间栏板分段清零近景", PALACE, (24.0, 238.0, 7.0), (14.0, 223.8, 3.2), 45.0, False, "宫城"),
    (479, "后三宫连台收口与望柱间栏板分段清零近景", PALACE, (22.0, 272.0, 7.5), (10.0, 280.2, 3.2), 42.0, False, "宫城"),
    (480, "交泰殿与坤宁宫连台栏板衔接总览", PALACE, (-34.0, 250.0, 12.0), (0.0, 274.0, 3.5), 36.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(44, VIEWS)

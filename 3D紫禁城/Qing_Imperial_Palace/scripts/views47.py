"""Batch 47 verification stills (489-492): Yangxin Hall front stone slab stepped around Chuangtang terrace & plinths, Yangxin Hall interior floor & column seating verification, Imperial Garden pavilion terrace with original Z=-0.10 buried foundation restored, and Wumen south moat bridge north abutment documentation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (489, "养心殿前殿地坪石台绕让穿堂台基与柱础清零近景", PALACE, (-84.0, 219.5, 4.5), (-96.0, 211.0, 1.8), 38.0, False, "宫城"),
    (490, "养心殿前殿金砖地面与主柱落座核验近景", PALACE, (-98.0, 195.0, 4.2), (-98.0, 206.0, 2.2), 34.0, False, "宫城"),
    (491, "御花园亭阁台基原Z=-0.10地下基础复原总览", PALACE, (52.0, 408.0, 7.5), (36.0, 422.0, 1.2), 38.0, False, "宫城"),
    (492, "午门南护城河桥北桥台与宫城南广场衔接建档留证", PALACE, (20.0, -514.0, 6.5), (0.0, -501.0, 0.8), 40.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(47, VIEWS)

"""Batch 39 verification stills (457-460): Taihedian chiwen zero-self-intersection restoration, Baohedian north main stairs solid substructure, Taihedian restored Hexi gold collars & ritual pedestals, Imperial Garden restored curbs & Duixiushan lanterns."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (457, "太和殿正吻去自交复原近景", PALACE, (21.5, -106.0, 35.8), (0.0, -75.0, 33.4), 52.0, False, "宫城"),
    (458, "保和殿北主踏跺实底承托近景", PALACE, (24.0, 96.0, 10.5), (0.0, 68.0, 3.8), 38.0, False, "宫城"),
    (459, "太和殿重檐箍头金带与月台礼器复原", PALACE, (28.0, -118.0, 18.5), (6.0, -90.0, 15.0), 36.0, False, "宫城"),
    (460, "御花园路缘石与堆秀山石灯复核", PALACE, (42.0, 416.0, 5.5), (48.0, 430.0, 2.5), 38.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(39, VIEWS)

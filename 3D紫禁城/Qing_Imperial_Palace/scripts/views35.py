"""Batch 35 verification stills (439-443): Taihe eave-interior zero-real-clash, Tianyimen & pebble walk, Three Terraces flights, Duixiushan forecourt, West & Inner Court overview."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (439, "太和殿重檐内外檐和玺斗栱交接近景", PALACE, (24.0, -104.0, 22.5), (14.0, -88.0, 19.2), 45.0, False, "宫城"),
    (440, "御花园天一门券门影壁与花石子路衔接近景", PALACE, (8.5, 349.0, 3.6), (0.0, 362.0, 1.4), 40.0, False, "宫城"),
    (441, "三台连座与太和殿南中层踏跺垂带近景", PALACE, (-8.0, -124.0, 6.2), (-14.0, -108.0, 3.8), 42.0, False, "宫城"),
    (442, "御花园堆秀山石龙水法与山前铺石近景", PALACE, (42.0, 421.0, 3.5), (48.0, 430.0, 1.6), 40.0, False, "宫城"),
    (443, "紫禁城宫城外朝内廷西区全景复核", PALACE, (-165.0, -210.0, 95.0), (0.0, -40.0, 10.0), 32.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(35, VIEWS)

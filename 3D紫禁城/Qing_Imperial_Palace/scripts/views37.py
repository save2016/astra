"""Batch 37 verification stills (449-452): Taihedian full-thickness Hexi & seated lower dougong/chiwen, Yangxindian split porch podium & InnerCourt_marble support, Cining/Imperial Garden grounded piers & lanterns, Jingyixuan exterior plaque & Zhonghedian terrace base."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (449, "太和殿全厚度和玺下斗栱与正脊吻兽落座近景", PALACE, (24.0, -108.0, 21.0), (0.0, -88.0, 18.0), 42.0, False, "宫城"),
    (450, "养心殿抱厦台座拆分落座内廷大理石支承近景", PALACE, (-106.0, 184.0, 4.5), (-98.0, 196.5, 2.2), 38.0, False, "宫城"),
    (451, "慈宁花园临溪亭落地桥墩与御园堆秀山石灯复核", PALACE, (-335.0, 28.0, 6.5), (-345.0, 38.0, 2.0), 40.0, False, "宫城"),
    (452, "建福宫静怡轩外移匾额与中和殿台座落位全景", PALACE, (-246.0, 393.0, 6.2), (-246.0, 405.0, 4.5), 40.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(37, VIEWS)

"""Batch 42 verification stills (469-472): Qianqinggong terrace ritual sundial/measure clearance, Qinan Hall portico plinth above terrace, City Wall 2 mm ground seam, and Jiaotaidian restored treasure tables."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (469, "乾清宫月台日晷嘉量龟鹤与望柱清零近景", PALACE, (26.0, 172.0, 7.5), (4.0, 188.0, 3.5), 42.0, False, "宫城"),
    (470, "钦安殿三间抱厦台基落座清零近景", PALACE, (14.0, 374.0, 5.0), (0.0, 388.0, 2.5), 40.0, False, "宫城"),
    (471, "宫城城墙与宫城地坪2mm接缝清零近景", PALACE, (-355.0, 20.0, 8.0), (-376.5, 40.0, 2.0), 42.0, False, "宫城"),
    (472, "交泰殿二十五宝盝案座尺幅复原内景复核", PALACE, (0.0, 241.0, 5.0), (4.0, 249.5, 4.0), 32.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(42, VIEWS)

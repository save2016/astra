"""Batch 34 verification stills (434-438): Changyinge open 3-well shafts, Baohe zero-clash, Taihe eave zero-clash, West precincts clean, Three Terraces drains."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (434, "畅音阁寿台三口地井开口贯通近景", PALACE, (336.5, 297.5, 4.2), (344.0, 290.2, 1.0), 34.0, False, "宫城"),
    (435, "保和殿金柱空心柱础斗栱与座屏冠饰清零验证", PALACE, (-8.5, 36.5, 11.2), (0.0, 44.8, 11.6), 28.0, False, "宫城"),
    (436, "太和殿重檐和玺箍头金带与正吻剑把清零验证", PALACE, (44.0, -112.0, 24.5), (0.0, -75.0, 23.0), 36.0, False, "宫城"),
    (437, "西侧慈宁门与寿康门残留清除及V6_FL_4避让验证", PALACE, (-312.0, 8.0, 26.0), (-268.0, 62.0, 4.0), 32.0, False, "宫城"),
    (438, "太和殿三台明沟收水口与月台礼器空心石框验证", PALACE, (28.0, -124.0, 18.0), (0.0, -96.0, 8.2), 34.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(34, VIEWS)

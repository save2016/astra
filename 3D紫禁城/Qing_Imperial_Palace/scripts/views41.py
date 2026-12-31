"""Batch 41 verification stills (465-468): Three Terraces side-stair masonry seam clearance, Imperial Garden pond & walkway shrub relocation, Duixiushan rockery ground clearance, and Shenwumen/Donghuamen/Xihuamen gate terrace top seam."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (465, "太和殿南中上层侧阶与三台连座2mm接缝清零近景", PALACE, (24.0, -118.0, 9.5), (14.0, -103.0, 5.5), 42.0, False, "宫城"),
    (466, "御花园甬路与池畔花木移位清零穿插近景", PALACE, (14.0, 342.0, 4.5), (0.0, 355.0, 1.2), 40.0, False, "宫城"),
    (467, "堆秀山叠石底面齐平与池畔无穿插复核近景", PALACE, (26.0, 412.0, 5.5), (42.0, 430.0, 2.0), 40.0, False, "宫城"),
    (468, "神武门城台顶面与压顶石接缝清零近景", PALACE, (32.0, 498.0, 16.0), (0.0, 476.0, 11.0), 45.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(41, VIEWS)

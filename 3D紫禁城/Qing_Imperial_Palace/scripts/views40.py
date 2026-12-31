"""Batch 40 verification stills (461-464): Nine-Dragon Screen backing wall clearance, Tianyimen bronze lions & narrowed curb, Duixiushan fountains/lanterns/paving clearance, and Wumen-South Wall East 2 mm expansion seam."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (461, "九龙壁背墙退让清零穿插近景", PALACE, (295.0, 108.0, 3.2), (295.0, 117.0, 1.8), 42.0, False, "宫城"),
    (462, "天一门铜狮与御园路缘收窄避让近景", PALACE, (10.5, 353.0, 3.0), (0.0, 361.5, 1.2), 40.0, False, "宫城"),
    (463, "堆秀山石龙水法石灯与山前铺石清零近景", PALACE, (39.0, 418.0, 4.5), (46.0, 428.5, 1.5), 40.0, False, "宫城"),
    (464, "午门接墙与南墙东段接缝清零近景", PALACE, (72.0, -496.0, 14.0), (61.5, -476.5, 5.5), 45.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(40, VIEWS)

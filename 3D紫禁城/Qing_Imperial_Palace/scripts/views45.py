"""Batch 45 verification stills (481-484): Wumen wing wall & South Wall east seamless X=61.50 butt joint with aligned parapets, Yangxin Rear Sleeping Hall doorway lintel & ceiling clearance, Taihemen jamb plinth clearance, and Qianqingmen jamb plinth clearance."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (481, "午门接墙1与南墙东段X=61.50无缝对接与堞墙宇墙齐平近景", PALACE, (75.0, -497.0, 14.5), (61.5, -476.5, 8.5), 42.0, False, "宫城"),
    (482, "养心殿后寝通道门洞过梁与隔断梁顶清零近景", PALACE, (-95.0, 227.0, 4.2), (-98.0, 222.0, 5.6), 24.0, False, "宫城"),
    (483, "太和门通道门框柱础内缩避让原生柱础近景", PALACE, (-10.5, -317.5, 5.2), (-3.5, -323.5, 3.6), 40.0, False, "宫城"),
    (484, "乾清门通道门框柱础内缩避让原生柱础近景", PALACE, (-9.5, 156.0, 4.2), (-2.5, 150.3, 2.6), 40.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(45, VIEWS)

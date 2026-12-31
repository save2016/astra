"""Batch 48 verification stills (493-496): Yangxin Hall rear wall restored to solid non-overlapping wall (shrunk 7->6), OuterDefenses_dark_stone gate-top copings seated on Donghuamen/Shenwumen (gap=0.0m), ImperialGarden_yellow_tile wall coping seated on Tianyi Gate/north wall (gap=0.000-0.001m), and Taihe Hall lower dougong brackets cantilevered on eaves architrave (gap=0.0001m)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (493, "养心殿后墙通道实体复原与穿堂门槛柱础避让近景", PALACE, (-88.0, 217.5, 4.5), (-98.0, 211.7, 3.2), 36.0, False, "宫城"),
    (494, "东华门城台顶面OuterDefenses_dark_stone压顶落座核验", PALACE, (406.0, -206.0, 21.0), (376.0, -220.0, 10.8), 38.0, False, "宫城"),
    (495, "御花园天一门墙顶琉璃瓦压顶实支承落座核验", PALACE, (12.0, 405.0, 8.5), (0.0, 421.0, 4.3), 40.0, False, "宫城"),
    (496, "太和殿下檐斗栱坐落承檐枋与悬挑出檐结构核验", PALACE, (16.0, -162.0, 19.5), (4.0, -148.0, 17.5), 42.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(48, VIEWS)

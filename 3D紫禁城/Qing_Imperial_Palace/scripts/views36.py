"""Batch 36 verification stills (444-448): Manifold Three Terraces & 36 native drain voids, Wenyuange widened pond opening, Moat & culvert ground recesses, East/West terrace flights & piers, Full palace & moat overview."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import PALACE
from render_batch_stills import render_shots

VIEWS = [
    (444, "三台流形台芯与暗沟收水口原生留孔近景", PALACE, (32.0, -118.0, 14.5), (14.0, -96.0, 6.2), 38.0, False, "宫城"),
    (445, "文渊阁方池与地坪原生拓宽开口近景", PALACE, (255.0, -214.0, 12.0), (255.0, -183.0, 1.0), 36.0, False, "宫城"),
    (446, "护城河石砌驳岸与午门南护城河桥地坪衔接", PALACE, (-34.0, -545.0, 18.0), (0.0, -502.0, 0.5), 34.0, False, "宫城"),
    (447, "三台连台东中层踏跺与望柱避让近景", PALACE, (36.0, -34.0, 9.5), (22.0, -27.0, 4.5), 40.0, False, "宫城"),
    (448, "紫禁城宫城外朝内廷与护城河全景复核", PALACE, (-260.0, -480.0, 180.0), (0.0, -60.0, 8.0), 28.0, False, "宫城"),
]

if __name__ == "__main__":
    render_shots(36, VIEWS)

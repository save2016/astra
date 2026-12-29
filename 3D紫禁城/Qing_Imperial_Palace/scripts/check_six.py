"""Ray probes in the delivered assembly. Records actual locations in metres."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from court_test import Review, csvfile, near
from six_courts import COURTS


class Residences(Review):
    def members(self):
        return [
            o
            for c in bpy.data.collections
            if c.name.startswith(("B0_", "B1_"))
            for o in c.objects
        ]


r = Residences(12)
r.inventory(lambda o: ("东" if o.location.x > 0 else "西") + "六宫·街巷与铺地")
rows = []
paths = []


def path(n, key, positions):
    errors = []
    for x, y, z in positions:
        hit = r.scene.ray_cast(r.graph, (x, y, z + 1.92), (0, 0, -1), distance=2.05)
        ok = hit[0] and near(hit[1].z, z)
        obj = hit[4].name if hit[0] else ""
        paths.append(
            (
                n,
                key,
                round(x, 4),
                round(y, 4),
                z,
                round(hit[1].z, 4),
                obj,
                "通过" if ok else "失败",
            )
        )
        if not ok:
            errors.append(paths[-1])
    r.check(n, key, (len(positions), errors[:2]), not errors)


for short, caption, x, y, b, n, form, dx, rear in COURTS:
    name = short + "宫"
    sy = y - b
    main = r.objects[name + "·前殿"]
    roof = "庑殿" if short in ("景阳", "咸福") else "歇山"
    rows.append(
        (
            name,
            x,
            y,
            sy,
            sy + 4.51,
            y - 1,
            y + b - 7.63,
            n,
            roof,
            form,
            x - 22.228,
            x + 22.228,
            15.18,
            "南",
            "两进",
        )
    )
    r.check(
        name,
        "两进、配殿、屋顶与开间",
        (main["面阔间数"], main["屋顶"]),
        main["面阔间数"] == n
        and main["屋顶"] == roof
        and all(
            name + "·" + key in r.objects
            for key in ["后殿", "西前配殿", "东前配殿", "西后配殿", "东后配殿"]
        ),
    )
    r.check(
        name,
        "门额与独立影壁",
        form,
        r.objects[name + "门额题字"]["题文"] == caption + "門"
        and r.objects[name + "影壁"]["类别"] == form,
    )
    r.check(
        name,
        "影壁截断中轴视线",
        r.first((x, sy + 2, 1.65), (x, sy + 6, 1.65)),
        r.first((x, sy + 2, 1.65), (x, sy + 6, 1.65)) == name + "影壁",
    )
    for offset in [-0.61, 0, 0.61]:
        path(
            name,
            "过门" + str(offset),
            [
                (x + offset, sy + dy, 0.233 if abs(dy) < 0.18 else 0.12)
                for dy in [-1, -0.35, 0, 0.36, 1.82, 2.4]
            ],
        )
    for sign in [-1, 1]:
        path(
            name,
            "折向与绕屏" + str(sign),
            [(x + sign * i * 0.51, sy + 2.6, 0.12) for i in range(8)]
            + [(x + sign * 3.57, sy + 2.6 + i * 0.41, 0.12) for i in range(13)],
        )
        path(
            name,
            "卡墙至后院" + str(sign),
            [
                (x + sign * 15.18 + u, y + j * 0.8, 0.12)
                for j in range(-12, 12)
                for u in [-0.39, 0.39]
            ],
        )
        z = r.level(main.name, x + sign * main["柱轴宽"] / 2, y - 1 - 4.5, 0.96, 0.18)
        r.check(name, "前檐角柱础" + str(sign), z, near(z, 1.02))
        peaks = [
            r.level(main.name, x + 0.15, y - 1 + sign * j, 15, -13) for j in [0.1, 3.6, 5.72]
        ]
        r.check(
            name, "坡面向外下降" + str(sign), peaks, all(peaks) and peaks[0] > peaks[1] > peaks[2]
        )
    path(
        name,
        "前殿踏步及门槛",
        [(x, y - 6.135 - (j - 0.5) * 0.37, 1.02 - 0.18 * j) for j in range(1, 5)]
        + [(x, y - 4.75, 1.129), (x, y - 1, 1.052)],
    )
    r.hinges(name + "门扇")
for s, ys in [(1, [225, 291]), (-1, [298])]:
    for y in ys:
        for off in [-0.54, 0, 0.54]:
            hits = [
                r.first((s * 43, y + off, h), (s * 198, y + off, h)) for h in [0.55, 1.71, 2.23]
            ]
            r.check("内廷侧口", str((s, y, off)), hits, not any(hits))
    for off in [-0.55, 0, 0.55]:
        hits = [
            r.first((s * 133 + off, lo, h), (s * 133 + off, hi, h))
            for lo, hi in ([(157, 357)] if s > 0 else [(242, 411)])
            for h in [0.55, 1.75]
        ]
        r.check("长街", str((s, off)), hits, not any(hits))
csvfile(
    "院落定位12",
    [
        "院名",
        "轴X",
        "院中Y",
        "门Y",
        "影壁Y",
        "前殿Y",
        "后殿Y",
        "面阔间",
        "顶式",
        "影壁",
        "西配殿X",
        "东配殿X",
        "卡门偏距",
        "朝向",
        "进数",
    ],
    rows,
)
csvfile("走行12", ["院", "段", "X", "Y", "预计Z", "实测Z", "首碰", "判定"], paths)
r.finish([a + "宫·前殿" for a, *_ in COURTS])

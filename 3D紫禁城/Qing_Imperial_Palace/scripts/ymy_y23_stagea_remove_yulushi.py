"""Y23 Stage A: 按清代礼制等级撤除 Y22 在园林/书斋 8 栋殿宇月台上新增的御路石，仅保留 4 处核心礼仪殿宇。

保留（4 处）：
  - YMY_勤政亲贤_正殿
  - YMY_含经堂_正殿
  - YMY_蓬岛瑶台_中岛主殿
  - YMY_方壶胜境_临水月台（中央石台）

撤除（8 处，园林/书斋性质，按清代礼制不应设丹陛御路石）：
  - YMY_如园_敦素堂、YMY_如园_深宁堂、YMY_玉玲珑馆_正殿、YMY_思永斋_正殿
  - YMY_平湖秋月_主殿、YMY_接秀山房_主殿、YMY_曲院风荷_主殿、YMY_涵虚朗鉴_主殿

用法：blender -b --python scripts/ymy_y23_stagea_remove_yulushi.py
"""
import sys
from pathlib import Path
import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import MOD_DIR, save_module

GAP = 0.0004

REMOVE_PLAN = [
    ("长春园与西洋楼.blend", "YMY_如园_敦素堂", 1195.800, 1211.200, 72.964, 77.564, 1.480, 3.30, 3.10, 0.22),
    ("长春园与西洋楼.blend", "YMY_如园_深宁堂", 1229.900, 1242.100, 73.464, 77.264, 1.500, 2.90, 2.50, 0.20),
    ("长春园与西洋楼.blend", "YMY_玉玲珑馆_正殿", 1062.000, 1077.000, 311.500, 316.500, 1.380, 3.50, 3.40, 0.24),
    ("长春园与西洋楼.blend", "YMY_思永斋_正殿", 622.500, 638.500, 208.708, 213.508, 1.420, 3.70, 3.20, 0.23),
    ("福海与四十景.blend", "YMY_涵虚朗鉴_主殿", 341.486, 344.886, 532.400, 546.000, 1.300, 2.30, 3.90, 0.19),
    ("福海与四十景.blend", "YMY_接秀山房_主殿", 370.130, 381.630, 218.572, 221.772, 1.200, 2.70, 2.10, 0.18),
    ("福海与四十景.blend", "YMY_平湖秋月_主殿", -119.970, -108.570, 586.734, 589.734, 1.250, 2.50, 1.90, 0.17),
    ("福海与四十景.blend", "YMY_曲院风荷_主殿", -345.600, -334.400, -38.528, -35.328, 1.200, 2.80, 2.20, 0.20),
]


def get_components(bm):
    seen = set()
    comps = []
    for v in bm.verts:
        if v.index in seen:
            continue
        comp = []
        stack = [v]
        seen.add(v.index)
        while stack:
            c = stack.pop()
            comp.append(c)
            for e in c.link_edges:
                w = e.other_vert(c)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        comps.append(comp)
    return comps


def main():
    total = 0
    for mod in sorted(set(p[0] for p in REMOVE_PLAN)):
        path = MOD_DIR / mod
        bpy.ops.wm.open_mainfile(filepath=str(path))
        print("MODULE", mod)
        for m, name, x0, x1, y0, y1, zt, sx, sy, sz in REMOVE_PLAN:
            if m != mod:
                continue
            obj = bpy.data.objects[name]
            cx = (x0 + x1) / 2.0
            cy = (y0 + y1) / 2.0
            cz = zt + GAP + sz / 2.0
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            comps = get_components(bm)
            before = len(comps)
            matched = []
            for comp in comps:
                xs = [v.co.x for v in comp]
                ys = [v.co.y for v in comp]
                zs = [v.co.z for v in comp]
                ccx = 0.5 * (min(xs) + max(xs))
                ccy = 0.5 * (min(ys) + max(ys))
                ccz = 0.5 * (min(zs) + max(zs))
                dsx = max(xs) - min(xs)
                dsy = max(ys) - min(ys)
                dsz = max(zs) - min(zs)
                if (
                    len(comp) == 8
                    and abs(ccx - cx) < 0.01
                    and abs(ccy - cy) < 0.01
                    and abs(ccz - cz) < 0.01
                    and abs(dsx - sx) < 0.01
                    and abs(dsy - sy) < 0.01
                    and abs(dsz - sz) < 0.01
                ):
                    matched.append(comp)
            assert len(matched) == 1, (name, len(matched))
            bmesh.ops.delete(bm, geom=matched[0], context="VERTS")
            after = len(get_components(bm))
            assert after == before - 1, (name, before, after)
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
            total += 1
            print(f"  REMOVED {name}: 御路石 {sx}x{sy}x{sz} @ ({cx:.3f},{cy:.3f}) 部件 {before} -> {after}")
        size = save_module(path)
        print(f"SAVED {mod}: {size/1024:.1f} KiB")
    print("TOTAL REMOVED", total)


if __name__ == "__main__":
    main()

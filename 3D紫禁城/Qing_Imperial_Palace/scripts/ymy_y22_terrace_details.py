"""Y22 Stage B（Y23 Stage A 按清代礼制修编）: 仅在核心礼仪殿宇既有月台台面上保留中路御路石（4 处），不扩大占地、不挪楼。

Y23 Stage A 依大黄 Y22 独立复核撤除 8 处园林/书斋御路石（如园敦素堂、如园深宁堂、玉玲珑馆正殿、思永斋正殿、涵虚朗鉴主殿、接秀山房主殿、平湖秋月主殿、曲院风荷主殿），见 scripts/ymy_y23_stagea_remove_yulushi.py。

出处：清代殿宇月台中路铺御路石属台基石作常见做法（《中国古建筑瓦石营法》台基石作，二手文献，原书页码未核）；
逐栋是否原设御路石、尺寸多少，均未能核实。所有御路石尺寸为【示意尺寸】，按月台进深与面阔比例推定。
御路石底面与月台顶面之间留 GAP=0.4 mm。
用法：blender -b --python scripts/ymy_y22_terrace_details.py
"""
import sys
from pathlib import Path
import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import MOD_DIR, add_box, save_module

GAP = 0.0004

# (模块, 对象, 月台范围 x0,x1,y0,y1, 月台顶 z, 御路石 sx, sy, sz)  —— 尺寸均为【示意尺寸】
PLAN = [
    ("长春园与西洋楼.blend", "YMY_含经堂_正殿", 850.720, 882.720, 298.042, 307.042, 1.700, 4.60, 6.20, 0.26),
    ("福海与四十景.blend", "YMY_蓬岛瑶台_中岛主殿", 84.800, 99.200, 330.784, 334.184, 1.400, 3.10, 2.30, 0.21),
    ("九州与正大光明.blend", "YMY_勤政亲贤_正殿", -410.970, -396.970, -292.446, -288.846, 1.300, 3.00, 2.40, 0.20),
    ("福海与四十景.blend", "YMY_方壶胜境_临水月台", 262.980, 296.180, 712.420, 723.620, 0.800, 5.20, 4.40, 0.30),
]


def count_parts(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data)
    seen = set(); n = 0
    for v in bm.verts:
        if v.index in seen:
            continue
        n += 1
        stack = [v]; seen.add(v.index)
        while stack:
            c = stack.pop()
            for e in c.link_edges:
                w = e.other_vert(c)
                if w.index not in seen:
                    seen.add(w.index); stack.append(w)
    bm.free()
    return n


def main():
    total = 0
    for mod in sorted(set(p[0] for p in PLAN)):
        path = MOD_DIR / mod
        bpy.ops.wm.open_mainfile(filepath=str(path))
        print("MODULE", mod)
        for m, name, x0, x1, y0, y1, zt, sx, sy, sz in PLAN:
            if m != mod:
                continue
            obj = bpy.data.objects[name]
            before = count_parts(obj)
            cx = (x0 + x1) / 2.0
            cy = (y0 + y1) / 2.0
            # 御路石须完全落在月台范围之内
            assert x0 + 0.3 <= cx - sx / 2 and cx + sx / 2 <= x1 - 0.3, name
            assert y0 + 0.2 <= cy - sy / 2 and cy + sy / 2 <= y1 - 0.2, name
            bm = bmesh.new(); bm.from_mesh(obj.data)
            old_faces = len(bm.faces)
            add_box(bm, cx, cy, zt + GAP, sx, sy, sz)
            marble_idx = next(i for i, s in enumerate(obj.material_slots) if s.material and s.material.name == "YMY_Marble")
            bm.faces.ensure_lookup_table()
            for f in bm.faces:
                if f.index >= old_faces:
                    f.material_index = marble_idx
            bm.to_mesh(obj.data); bm.free(); obj.data.update()
            after = count_parts(obj)
            assert after == before + 1, (name, before, after)
            total += 1
            print(f"  {name}: 御路石 {sx}x{sy}x{sz} @ ({cx:.3f},{cy:.3f}) 部件 {before} -> {after}")
        size = save_module(path)
        print(f"SAVED {mod}: {size/1024:.1f} KiB")
    print("TOTAL ADDED", total)


if __name__ == "__main__":
    main()

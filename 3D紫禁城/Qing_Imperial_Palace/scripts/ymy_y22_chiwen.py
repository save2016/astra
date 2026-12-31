"""Y22 Stage B: 在既有正脊两端增设清式大式屋脊吻兽【方盒示意】构件（正吻，高等级殿宇另加背兽；方盒体块示意，非雕饰造型）。

出处：清式大式殿宇正脊两端设正吻（龙吻），吻后设背兽，见《工部工程做法则例》屋脊瓦作通制
（转引梁思成《清式营造则例》、刘大可《中国古建筑瓦石营法》，原书页码未核）。
圆明园各殿原构已毁，逐栋吻兽形制与尺寸未能核实；本脚本所有吻兽尺寸一律为【示意尺寸】，
按殿宇等级（正脊长度、是否重檐/二层）分档推定，不代表实测。
只在既有正脊顶面之上加构件（GAP=0.4 mm），不扩大任何建筑占地，不移动任何建筑。
硬山顶（如大宫门朝房、含经堂东西配殿）按小式不做吻兽，卷棚顶无正脊亦不做。
用法：blender -b --python scripts/ymy_y22_chiwen.py   （重建三个建筑模块并保存）
"""
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import MOD_DIR, add_box, get_mat, save_module

GAP = 0.0004

# (模块文件, 对象名, 正吻沿脊长, 正吻厚, 正吻高, 背兽或None)  —— 尺寸均为【示意尺寸】
PLAN = [
    # 前朝宫廷区
    ("九州与正大光明.blend", "YMY_正大光明殿", 1.30, 0.62, 1.90, (0.90, 0.62, 0.46)),
    ("九州与正大光明.blend", "YMY_大宫门_正门", 1.10, 0.56, 1.62, (0.80, 0.56, 0.42)),
    ("九州与正大光明.blend", "YMY_正大光明_出入贤良门", 1.00, 0.52, 1.46, (0.74, 0.52, 0.40)),
    ("九州与正大光明.blend", "YMY_勤政亲贤_正殿", 0.96, 0.50, 1.38, (0.70, 0.50, 0.38)),
    ("九州与正大光明.blend", "YMY_勤政亲贤_后殿", 0.84, 0.46, 1.18, None),
    ("九州与正大光明.blend", "YMY_正大光明_东配殿", 0.78, 0.44, 1.08, None),
    ("九州与正大光明.blend", "YMY_正大光明_西配殿", 0.78, 0.44, 1.08, None),
    # 福海诸景
    ("福海与四十景.blend", "YMY_方壶胜境_中阁", 1.20, 0.60, 1.76, (0.86, 0.60, 0.44)),
    ("福海与四十景.blend", "YMY_蓬岛瑶台_中岛主殿", 1.04, 0.54, 1.52, (0.76, 0.54, 0.40)),
    ("福海与四十景.blend", "YMY_方壶胜境_东阁", 0.88, 0.48, 1.26, None),
    ("福海与四十景.blend", "YMY_方壶胜境_西阁", 0.88, 0.48, 1.26, None),
    ("福海与四十景.blend", "YMY_廓然大公_双鹤斋", 0.92, 0.50, 1.32, None),
    ("福海与四十景.blend", "YMY_涵虚朗鉴_主殿", 0.86, 0.48, 1.22, None),
    ("福海与四十景.blend", "YMY_夹镜鸣琴_主楼", 0.80, 0.46, 1.12, None),
    ("福海与四十景.blend", "YMY_方壶胜境_后殿", 0.82, 0.46, 1.16, None),
    ("福海与四十景.blend", "YMY_四宜书屋_主殿", 0.76, 0.44, 1.04, None),
    ("福海与四十景.blend", "YMY_平湖秋月_主殿", 0.74, 0.42, 1.00, None),
    ("福海与四十景.blend", "YMY_接秀山房_主殿", 0.70, 0.42, 0.94, None),
    ("福海与四十景.blend", "YMY_曲院风荷_主殿", 0.68, 0.40, 0.90, None),
    ("福海与四十景.blend", "YMY_蓬岛瑶台_中岛南殿", 0.66, 0.40, 0.86, None),
    # 长春园中式诸景
    ("长春园与西洋楼.blend", "YMY_含经堂_正殿", 1.26, 0.60, 1.84, (0.88, 0.60, 0.46)),
    ("长春园与西洋楼.blend", "YMY_含经堂_淳化轩", 1.02, 0.54, 1.48, (0.76, 0.54, 0.42)),
    ("长春园与西洋楼.blend", "YMY_思永斋_正殿", 1.06, 0.56, 1.56, (0.78, 0.56, 0.42)),
    ("长春园与西洋楼.blend", "YMY_玉玲珑馆_正殿", 0.98, 0.52, 1.42, None),
    ("长春园与西洋楼.blend", "YMY_澹怀堂_正殿", 0.94, 0.50, 1.36, None),
    ("长春园与西洋楼.blend", "YMY_如园_敦素堂", 0.90, 0.48, 1.28, None),
    ("长春园与西洋楼.blend", "YMY_如园_深宁堂", 0.82, 0.46, 1.14, None),
    ("长春园与西洋楼.blend", "YMY_如园_明漪楼", 0.80, 0.46, 1.10, None),
    ("长春园与西洋楼.blend", "YMY_含经堂_蕴真斋", 0.78, 0.44, 1.06, None),
    ("长春园与西洋楼.blend", "YMY_思永斋_后照楼", 0.84, 0.46, 1.20, None),
    ("长春园与西洋楼.blend", "YMY_玉玲珑馆_映翠楼南厅", 0.76, 0.44, 1.02, None),
    ("长春园与西洋楼.blend", "YMY_茜园_朗吟阁", 0.74, 0.42, 0.98, None),
    ("长春园与西洋楼.blend", "YMY_茜园_朗润堂正殿", 0.72, 0.42, 0.96, None),
    ("长春园与西洋楼.blend", "YMY_泽兰堂_正殿", 0.70, 0.42, 0.92, None),
    ("长春园与西洋楼.blend", "YMY_映清斋_正斋", 0.68, 0.40, 0.88, None),
    ("长春园与西洋楼.blend", "YMY_含经堂_南门殿", 0.86, 0.48, 1.24, None),
    ("长春园与西洋楼.blend", "YMY_思永斋_宫门", 0.66, 0.40, 0.84, None),
    ("长春园与西洋楼.blend", "YMY_澹怀堂_宫门", 0.64, 0.40, 0.82, None),
    ("长春园与西洋楼.blend", "YMY_如园_如园宫门", 0.60, 0.38, 0.76, None),
    ("长春园与西洋楼.blend", "YMY_鉴园_正殿", 0.62, 0.38, 0.80, None),
]


def loose_components(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    seen = set()
    comps = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]
        comp = [v]
        seen.add(v.index)
        while stack:
            c = stack.pop()
            for e in c.link_edges:
                w = e.other_vert(c)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
                    comp.append(w)
        mats = set()
        for c in comp:
            for f in c.link_faces:
                m = obj.material_slots[f.material_index].material
                if m:
                    mats.add(m.name)
        pts = [obj.matrix_world @ c.co for c in comp]
        comps.append({
            "mats": mats, "nv": len(comp),
            "min": Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            "max": Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
        })
    bm.free()
    return comps


def add_chiwen(obj, kl, kt, kh, beast):
    comps = loose_components(obj)
    gold = [c for c in comps if "YMY_Gold" in c["mats"] and c["nv"] == 8]
    if len(gold) != 1:
        raise RuntimeError(f"{obj.name}: 期望 1 条正脊，实得 {len(gold)}")
    r = gold[0]
    # 幂等保护：若正脊上方已有构件则拒绝重复添加
    for c in comps:
        if c is r:
            continue
        if c["min"].z >= r["max"].z - 0.001 and c["min"].z <= r["max"].z + 0.01:
            raise RuntimeError(f"{obj.name}: 正脊上已有构件，疑似重复执行")
    dx = r["max"].x - r["min"].x
    dy = r["max"].y - r["min"].y
    along_x = dx >= dy
    L = dx if along_x else dy
    a0 = r["min"].x if along_x else r["min"].y
    a1 = r["max"].x if along_x else r["max"].y
    cross = (r["min"].y + r["max"].y) / 2 if along_x else (r["min"].x + r["max"].x) / 2
    z_top = r["max"].z + GAP
    need = 2 * kl + (2 * (beast[0] + GAP) if beast else 0) + 0.2
    if L < need:
        raise RuntimeError(f"{obj.name}: 正脊长 {L:.2f} 不足以容纳吻兽 {need:.2f}")

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    n_before = len(loose_components(obj))
    added = 0
    for sgn in (-1.0, 1.0):
        end = a0 if sgn < 0 else a1
        kc = end - sgn * kl / 2.0  # 吻外侧面与正脊端头齐平
        if along_x:
            add_box(bm, kc, cross, z_top, kl, kt, kh)
        else:
            add_box(bm, cross, kc, z_top, kt, kl, kh)
        added += 1
        if beast:
            bl, bt, bh = beast
            bc = end - sgn * (kl + GAP + bl / 2.0)
            if along_x:
                add_box(bm, bc, cross, z_top, bl, bt, bh)
            else:
                add_box(bm, cross, bc, z_top, bt, bl, bh)
            added += 1
    # 材质：沿用正脊所用的 YMY_Gold 槽
    gold_idx = next(i for i, s in enumerate(obj.material_slots) if s.material and s.material.name == "YMY_Gold")
    bm.faces.ensure_lookup_table()
    old_faces = len(obj.data.polygons)
    for f in bm.faces:
        if f.index >= old_faces:
            f.material_index = gold_idx
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    n_after = len(loose_components(obj))
    print(f"  {obj.name}: 正脊长 {L:.2f} m, 沿{'X' if along_x else 'Y'}, 部件 {n_before} -> {n_after} (+{added})")
    assert n_after == n_before + added
    return added


def main():
    total = 0
    for mod in sorted(set(p[0] for p in PLAN)):
        path = MOD_DIR / mod
        bpy.ops.wm.open_mainfile(filepath=str(path))
        print("MODULE", mod)
        for m, name, kl, kt, kh, beast in PLAN:
            if m != mod:
                continue
            obj = bpy.data.objects.get(name)
            if obj is None:
                raise RuntimeError("missing " + name)
            total += add_chiwen(obj, kl, kt, kh, beast)
        size = save_module(path)
        print(f"SAVED {mod}: {size/1024:.1f} KiB")
    print("TOTAL ADDED", total)


if __name__ == "__main__":
    main()

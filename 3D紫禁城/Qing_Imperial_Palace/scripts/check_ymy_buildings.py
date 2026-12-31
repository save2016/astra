"""Batch Y7 Strict Buildings, 40/40 Views, Bridges, Template Repetition & 远瀛观 Visibility Check."""

import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LAKEBED_Z, LAND_Z, MOD_DIR, ROOT

ENTRY = ROOT / "blender" / "圆明三园_结构校核.blend"
CC_MOD = MOD_DIR / "长春园与西洋楼.blend"

FORTY_VIEWS_TOKENS = [
    "正大光明", "勤政亲贤", "九洲清晏", "镂月开云", "天然图画", "碧桐书院", "慈云普护",
    "上下天光", "杏花春馆", "坦坦荡荡", "茹古涵今", "长春仙馆", "万方安和", "武陵春色",
    "山高水长", "月地云居", "鸿慈永祜", "汇芳书院", "日天琳宇", "澹泊宁静", "映水兰香",
    "水木明瑟", "濂溪乐处", "多稼如云", "鱼跃鸢飞", "北远山村", "西峰秀色", "四宜书屋",
    "方壶胜境", "澡身浴德", "平湖秋月", "蓬岛瑶台", "接秀山房", "别有洞天", "夹镜鸣琴",
    "涵虚朗鉴", "廓然大公", "坐石临流", "曲院风荷", "洞天深处",
]


def find_layer_col(layer_col, name):
    if layer_col.collection.name == name:
        return layer_col
    for ch in layer_col.children:
        r = find_layer_col(ch, name)
        if r is not None:
            return r
    return None


def main():
    fails = 0
    total = 0

    def check(name, actual, expected, note, ok):
        nonlocal fails, total
        total += 1
        tag = "PASS" if ok else "FAIL"
        if not ok:
            fails += 1
        print(f"  [{tag}] {name}: actual={actual} | expected={expected} ({note})")

    print("=== Y7 BUILDINGS, 40/40 VIEWS, BRIDGES & 远瀛观 CHECKS ===")

    # First check 远瀛观 in 长春园与西洋楼.blend directly
    bpy.ops.wm.open_mainfile(filepath=str(CC_MOD))
    yyg_m = bpy.data.objects.get("YMY_1783_西洋楼_远瀛观")
    col_m = bpy.data.collections.get("1780后添建")
    lc_m = find_layer_col(bpy.context.view_layer.layer_collection, "1780后添建")
    ok_cc_yyg = (
        yyg_m is not None and (not yyg_m.hide_viewport) and (not yyg_m.hide_render)
        and col_m is not None and (not col_m.hide_viewport) and (not col_m.hide_render)
        and lc_m is not None and (not lc_m.exclude)
    )
    check("远瀛观在长春园模块中可见", f"obj={yyg_m is not None}, col_vis={col_m and not col_m.hide_viewport}, lc_excl={lc_m.exclude if lc_m else None}", "全部可见且不排除", "1783年添建, 大爷爷决定保留显示", ok_cc_yyg)

    # Now open main entry file
    bpy.ops.wm.open_mainfile(filepath=str(ENTRY))
    yyg = bpy.data.objects.get("YMY_1783_西洋楼_远瀛观")
    col_e = bpy.data.collections.get("1780后添建")
    lc_e = find_layer_col(bpy.context.view_layer.layer_collection, "1780后添建")
    ok_e_yyg = (
        yyg is not None and (not yyg.hide_viewport) and (not yyg.hide_render)
        and col_e is not None and (not col_e.hide_viewport) and (not col_e.hide_render)
        and lc_e is not None and (not lc_e.exclude)
    )
    check("远瀛观在总装入口中可见", f"obj={yyg is not None}, col_vis={col_e and not col_e.hide_viewport}, lc_excl={lc_e.exclude if lc_e else None}", "全部可见且不排除", "圆明三园_结构校核.blend", ok_e_yyg)

    # 40/40 Views completeness
    obj_names = [o.name for o in bpy.data.objects if o.type == "MESH"]
    missing = [tok for tok in FORTY_VIEWS_TOKENS if not any(tok in nm for nm in obj_names)]
    check("圆明园四十景完整度", f"{40 - len(missing)}/40", "40/40", f"缺:{','.join(missing) or '无'}", len(missing) == 0)

    # 鸿慈永祜 true NW location check (NOT at 日光琳宇 -989.6, 380.8!)
    hy = next((o for o in bpy.data.objects if "鸿慈永祜" in o.name), None)
    if hy:
        mw = hy.matrix_world
        xs = [(mw @ v.co).x for v in hy.data.vertices]
        ys = [(mw @ v.co).y for v in hy.data.vertices]
        hcx, hcy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
        ok_hy = hcx < -1050.0 and hcy > 500.0
        check("鸿慈永祜归位西北角", f"({hcx:.1f}, {hcy:.1f})", "x<-1050, y>500", "已脱离日光琳宇坐标", ok_hy)
    else:
        check("鸿慈永祜归位西北角", "MISSING", "x<-1050, y>500", "缺失", False)

    # Every bridge spans water!
    water = bpy.data.objects.get("YMY_Water_1780_Network")
    mw_w = water.matrix_world
    wbvh = BVHTree.FromPolygons([mw_w @ v.co for v in water.data.vertices], [tuple(p.vertices) for p in water.data.polygons])
    bridges = [o for o in bpy.data.objects if o.type == "MESH" and ("桥" in o.name)]
    dry_bridges = []
    for br in bridges:
        mw = br.matrix_world
        pts = [mw @ v.co for v in br.data.vertices]
        # Sample along bridge principal XY span
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
        hit_cnt = 0
        for p in pts:
            if wbvh.ray_cast(Vector((p.x, p.y, 2.0)), Vector((0, 0, -1)), 5.0)[0] is not None:
                hit_cnt += 1
        if hit_cnt == 0:
            dry_bridges.append(br.name)
    check("全园石桥跨水检查(零旱桥)", f"{len(bridges) - len(dry_bridges)}/{len(bridges)}跨水", f"{len(bridges)}/{len(bridges)}", f"旱桥:{','.join(dry_bridges) or '无'}", len(dry_bridges) == 0 and len(bridges) >= 14)

    # Template repetition metric (visible buildings, excluding terrain/water/hills/walls/bridges)
    skip_p = ("YMY_Water", "YMY_Park_", "YMY_Outer_", "YMY_Hill_", "YMY_Stone_", "YMY_桥_")
    blds = [
        o for o in bpy.data.objects
        if o.type == "MESH" and not o.hide_viewport and not any(o.name.startswith(p) for p in skip_p) and ("桥" not in o.name)
    ]
    sigs = Counter((len(o.data.vertices), len(o.data.polygons)) for o in blds)
    repeated = sum(c for c in sigs.values() if c > 1)
    rep_pct = (repeated / max(len(blds), 1)) * 100.0
    check("建筑模板重复率(v,f签名)", f"{repeated}/{len(blds)} ({rep_pct:.1f}%), unique={len(sigs)}", "<25% (Y6为91.0%)", "逐景独立多建筑平面", rep_pct < 25.0)

    print(f"BUILDINGS CHECK SUMMARY: {total - fails}/{total} PASS")
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()

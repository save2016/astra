"""Batch Y7: 绮春园与正觉寺 (all dry buildings strictly on real OSM dry islands/banks,
individualized multi-building complexes, ZERO water overlaps, 残桥 spanning real water)."""

import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import (
    LAND_Z,
    MOD_DIR,
    add_corridor_parts,
    add_hall_parts,
    add_paifang_parts,
    add_pavilion_parts,
    add_wall_loop_parts,
    build_arch_bridge,
    clear_scene,
    get_or_create_collection,
    load_osm,
    merge_part_bmeshes,
    new_parts,
    save_module,
)


def lm_xy(osm, name, fallback):
    lm = osm["landmarks"].get(name)
    return (lm["x"], lm["y"]) if lm else fallback


def build_qichun_module():
    clear_scene()
    osm = load_osm()
    col_root = get_or_create_collection("YMY_05_Qichun_Zhengjuesi")
    col_qc = get_or_create_collection("YMY_绮春园", col_root)
    col_zj = get_or_create_collection("YMY_正觉寺", col_root)

    # =========================================================================
    # 1. 正觉寺 (绮春园西南侧独成格局: 山门 + 天王殿 + 三圣殿 + 最上楼 + 寺墙)
    # =========================================================================
    ss_x, ss_y = lm_xy(osm, "三圣殿", (527.68, -642.18))
    zs_x, zs_y = lm_xy(osm, "最上楼", (518.14, -588.58))
    p = new_parts()
    add_hall_parts(p, ss_x, ss_y - 46.0, LAND_Z, 16.0, 8.5, 4.2, 2.8, 0.8, "xieshan", "YMY_GreyTile", bays=3)  # 山门
    add_hall_parts(p, ss_x, ss_y - 24.0, LAND_Z, 20.0, 10.5, 4.4, 3.0, 0.9, "xieshan", "YMY_GreyTile", bays=5)  # 天王殿
    add_hall_parts(p, ss_x, ss_y, LAND_Z, 26.0, 13.5, 5.0, 3.8, 1.1, "xieshan", "YMY_YellowTile", bays=5)  # 三圣殿
    add_hall_parts(p, zs_x, zs_y, LAND_Z, 26.0, 12.0, 4.8, 4.2, 1.0, "xieshan", "YMY_GreyTile", double_eave=True, bays=7)  # 最上楼
    add_corridor_parts(p, (ss_x - 16.0, ss_y - 24.0), (ss_x - 16.0, ss_y), LAND_Z, 2.5, 3.0)
    add_corridor_parts(p, (ss_x + 16.0, ss_y - 24.0), (ss_x + 16.0, ss_y), LAND_Z, 2.5, 3.0)
    add_wall_loop_parts(p, [
        (ss_x - 32.0, ss_y - 54.0), (ss_x - 10.0, ss_y - 54.0)
    ], LAND_Z, 3.3, 0.65, "YMY_RedWall", closed=False)
    add_wall_loop_parts(p, [
        (ss_x + 10.0, ss_y - 54.0), (ss_x + 28.0, ss_y - 54.0), (ss_x + 28.0, zs_y + 16.0),
        (ss_x - 32.0, zs_y + 16.0), (ss_x - 32.0, ss_y - 54.0)
    ], LAND_Z, 3.3, 0.65, "YMY_RedWall", closed=False)
    merge_part_bmeshes("YMY_正觉寺_四进佛寺群", p, col_zj)

    # =========================================================================
    # 2. 绮春园主轴与诸景 (全部严格落座于 OSM 实测干岛/干岸, 零压水!)
    # =========================================================================
    # 2.1 绮春园宫门 (verified dry: 480, -586)
    p = new_parts()
    add_hall_parts(p, 480.0, -586.0, LAND_Z, 22.0, 10.5, 4.6, 3.4, 1.0, "xieshan", "YMY_YellowTile", bays=5)
    add_paifang_parts(p, 480.0, -604.0, LAND_Z, 14.0, 7.2, rot_z=0.0, tile_mat="YMY_YellowTile")
    merge_part_bmeshes("YMY_绮春园_新宫门群", p, col_qc)

    # 2.2 迎晖殿 (verified dry: 470, -502)
    p = new_parts()
    add_hall_parts(p, 470.0, -502.0, LAND_Z, 26.0, 12.5, 4.8, 3.5, 1.0, "xieshan", "YMY_GreyTile", bays=5)
    add_hall_parts(p, 452.0, -512.0, LAND_Z, 12.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    add_hall_parts(p, 488.0, -512.0, LAND_Z, 12.0, 7.0, 3.6, 2.3, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
    merge_part_bmeshes("YMY_绮春园_迎晖殿院落", p, col_qc)

    # 2.3 鉴碧亭 (verified dry island bank: 650, -445 — iconic double-eave square/octagonal pavilion)
    p = new_parts()
    add_pavilion_parts(p, 650.0, -445.0, LAND_Z, radius=5.2, eave_h=4.0, roof_h=3.4, platform_h=0.85, sides=8, tile_mat="YMY_GreenTile", double_eave=True)
    merge_part_bmeshes("YMY_绮春园_鉴碧亭", p, col_qc)

    # 2.4 敷春堂 (绮春园主殿院落, strictly inside dry OSM island 468, -425)
    p = new_parts()
    add_hall_parts(p, 468.0, -418.0, LAND_Z, 26.0, 12.0, 5.0, 3.6, 1.05, "xieshan", "YMY_GreyTile", bays=7)
    add_hall_parts(p, 468.0, -440.0, LAND_Z, 19.0, 9.0, 4.1, 2.8, 0.85, "yingshan", "YMY_GreyTile", bays=5)
    add_corridor_parts(p, (451.0, -440.0), (451.0, -418.0), LAND_Z, 2.5, 3.0)
    add_corridor_parts(p, (485.0, -440.0), (485.0, -418.0), LAND_Z, 2.5, 3.0)
    add_wall_loop_parts(p, [
        (444.0, -448.0), (492.0, -448.0), (492.0, -404.0), (444.0, -404.0)
    ], LAND_Z, 2.8, 0.6, "YMY_RedWall", closed=True)
    merge_part_bmeshes("YMY_绮春园_敷春堂主院落", p, col_qc)

    # 2.5 绮春园其余 5 景 (全部实测干岛, 各自独立平面)
    qc_specs = [
        ("YMY_天心水面_水榭院落", 578.2, -434.7, 18.0, 9.0, 5, 6, False),
        ("YMY_春泽斋_院落",       441.8, -198.7, 20.0, 10.0, 5, 8, True),
        ("YMY_展诗应律_院落",     538.2, -218.6, 20.0, 10.0, 5, 6, False),
        ("YMY_庄严法界_佛院",     555.7, -318.7, 19.0, 10.0, 5, 4, True),
        ("YMY_生冬室_院落",       424.7, -269.7, 17.0,  9.0, 3, 6, False),
    ]
    for idx, (nm, cx, cy, ml, md, bays, psides, dbl) in enumerate(qc_specs):
        p = new_parts()
        add_hall_parts(p, cx, cy + 4.0, LAND_Z, ml, md, 4.3, 3.0, 0.85, "xieshan", "YMY_YellowTile" if "佛院" in nm else "YMY_GreyTile", double_eave=dbl, bays=bays)
        add_hall_parts(p, cx - 11.0, cy - 8.0, LAND_Z, 11.0 + (idx % 2) * 2.0, 6.5, 3.5, 2.2, 0.7, "yingshan", "YMY_GreyTile", rot_z=math.pi / 2, bays=3)
        add_pavilion_parts(p, cx + 11.0, cy - 8.0, LAND_Z, radius=3.2 + (idx % 3) * 0.25, eave_h=3.2, roof_h=2.4, sides=psides, tile_mat="YMY_GreenTile")
        merge_part_bmeshes(nm, p, col_qc)

    # 2.6 残桥 (绮春园湖心石桥, OSM实测点位, 真正跨水!)
    cq_x, cq_y = lm_xy(osm, "残桥", (629.2, -462.8))
    build_arch_bridge(col_qc, "YMY_桥_绮春园残桥", (cq_x - 14.0, cq_y - 10.0), (cq_x + 14.0, cq_y + 10.0), width=4.6, arch_h=1.6, z0=LAND_Z)

    out_path = MOD_DIR / "绮春园与正觉寺.blend"
    size = save_module(out_path)
    print(f"BUILT Y7 {out_path.name}: {size/1024:.1f} KiB, objects={len(bpy.data.objects)}")


if __name__ == "__main__":
    build_qichun_module()

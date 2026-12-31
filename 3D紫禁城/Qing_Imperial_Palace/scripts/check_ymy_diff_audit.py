"""Batch Y12 Permanent Cause-Grouped Diff Audit & Anti-Template Gate (vs Y7 540a100).
Upgrades Y11 gate with:
  1. Dual part-level matching vs Y7 (540a100):
     - Name/proximity matcher (2.5 m)
     - 1-to-1 greedy spatial position matcher (3.0 m, matching 大黄's independent audit)
     Requires 100% coverage of the UNION of changed objects across both matchers.
  2. Explicit MUST_REGISTER regression list including Y11 missed objects:
     YMY_廓然大公_双鹤斋, YMY_澹怀堂_正殿 (+ Y10's 3 previously missed objects).
  3. Normalization (strip object names, counts, numbers, punctuation) + pairwise similarity gate (< 0.80).
  4. Real code-evidence verification (file + symbol + literal parameter pattern must exist in repo code).
  5. Per-region & per-scene repetition report using 大黄's exact (v, f, sorted_dims@0.1m) metric.
Generates logs/ymy_y12_diff_audit.md.
"""

import difflib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import LOG_DIR, ROOT

SKIP_PREFIX = (
    "YMY_Outer_Ground", "YMY_Park_", "YMY_Water_", "YMY_Hill_",
    "YMY_Outer_Wall", "YMY_Stone_Embankment",
)

CC7_PREFIX = tuple(f"YMY_{s}_" for s in ("思永斋", "茜园", "泽兰堂", "玉玲珑馆", "映清斋", "如园", "鉴园"))
NW10_PREFIX = tuple(f"YMY_{s}_" for s in ("日天琳宇", "水木明瑟", "鱼跃鸢飞", "多稼如云", "北远山村", "映水兰香", "武陵春色", "汇芳书院", "月地云居", "洞天深处"))
QC4_PREFIX = ("YMY_绮春园_敷春堂", "YMY_春泽斋_", "YMY_展诗应律_", "YMY_生冬室_")
ZJS_PREFIX = ("YMY_正觉寺_",)
FH_PREFIX = tuple(f"YMY_{s}_" for s in ("方壶胜境", "蓬岛瑶台", "涵虚朗鉴", "接秀山房", "别有洞天", "夹镜鸣琴", "平湖秋月", "廓然大公", "澡身浴德", "四宜书屋", "曲院风荷"))
JZ_PREFIX = tuple(f"YMY_{s}_" for s in ("九洲清晏", "镂月开云", "天然图画", "碧桐书院", "慈云普护", "上下天光", "杏花春馆", "坦坦荡荡", "茹古涵今"))

MUST_REGISTER = (
    "YMY_桥_碧桐书院桥",
    "YMY_桥_镂月开云桥",
    "YMY_玉玲珑馆_映翠楼南厅",
    "YMY_廓然大公_双鹤斋",
    "YMY_澹怀堂_正殿",
)


def extract_live_parts():
    data = {}
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        if obj.type != "MESH" or obj.name.startswith(SKIP_PREFIX):
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        visited = set()
        parts = []
        for v in bm.verts:
            if v.index in visited:
                continue
            stack = [v]
            comp = []
            visited.add(v.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        stack.append(ov)
            xs = [c.co.x for c in comp]
            ys = [c.co.y for c in comp]
            zs = [c.co.z for c in comp]
            nf = len({f.index for c in comp for f in c.link_faces})
            parts.append({
                "nv": len(comp),
                "nf": nf,
                "cx": round(0.5 * (min(xs) + max(xs)), 4),
                "cy": round(0.5 * (min(ys) + max(ys)), 4),
                "cz": round(0.5 * (min(zs) + max(zs)), 4),
                "sx": round(max(xs) - min(xs), 4),
                "sy": round(max(ys) - min(ys), 4),
                "sz": round(max(zs) - min(zs), 4),
            })
        bm.free()
        data[obj.name] = parts
    return data


def match_diff(base_dict, cur_dict, max_dxy=2.5, max_dz=2.5):
    base_all = [(o, p) for o, pl in base_dict.items() for p in pl]
    by_obj = defaultdict(list)
    matched = 0
    shrunk = 0
    grown = 0
    for oname, pl in cur_dict.items():
        for idx, p in enumerate(pl):
            best = None
            bd = 999.0
            for ob, pb in base_all:
                dxy = math.hypot(p["cx"] - pb["cx"], p["cy"] - pb["cy"])
                if dxy > max_dxy:
                    continue
                dz = abs(p["cz"] - pb["cz"])
                if dz > max_dz:
                    continue
                sc = dxy + dz + (0.0 if p["nv"] == pb["nv"] else 0.5)
                if sc < bd:
                    bd = sc
                    best = (ob, pb, dxy, dz)
            if not best:
                continue
            matched += 1
            ob, pb, dxy, dz = best
            dsx = (p["sx"] - pb["sx"]) / max(1e-4, pb["sx"]) * 100.0
            dsy = (p["sy"] - pb["sy"]) / max(1e-4, pb["sy"]) * 100.0
            dsz = (p["sz"] - pb["sz"]) / max(1e-4, pb["sz"]) * 100.0
            if dsx < -1.0 or dsy < -1.0 or dsz < -1.0:
                shrunk += 1
            if dsx > 1.0 or dsy > 1.0 or dsz > 1.0:
                grown += 1
            if any(abs(v) > 1.0 for v in (dsx, dsy, dsz)):
                by_obj[oname].append({
                    "part_idx": idx,
                    "base_obj": ob, "nv": p["nv"], "base_nv": pb["nv"],
                    "dsx": round(dsx, 1), "dsy": round(dsy, 1), "dsz": round(dsz, 1),
                })
    return by_obj, {"matched": matched, "shrunk": shrunk, "grown": grown}


def match_diff_spatial_1to1(base_dict, cur_dict, max_dxy=3.0, max_dz=3.0):
    """1-to-1 greedy spatial matcher (3.0 m neighborhood, matching 大黄's independent audit)."""
    base_list = [(o, p) for o, pl in base_dict.items() for p in pl]
    grid = defaultdict(list)
    for idx7, (ob, pb) in enumerate(base_list):
        grid[(int(math.floor(pb["cx"] / 10.0)), int(math.floor(pb["cy"] / 10.0)))].append((idx7, ob, pb))

    used = set()
    by_obj = defaultdict(list)
    matched = 0
    shrunk = 0
    grown = 0
    for oname, pl in cur_dict.items():
        for idx, p in enumerate(pl):
            gx, gy = int(math.floor(p["cx"] / 10.0)), int(math.floor(p["cy"] / 10.0))
            best = None
            best_sc = 1e9
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for idx7, ob, pb in grid.get((gx + dx, gy + dy), ()):
                        if idx7 in used:
                            continue
                        dxy = math.hypot(p["cx"] - pb["cx"], p["cy"] - pb["cy"])
                        if dxy > max_dxy:
                            continue
                        dz = abs(p["cz"] - pb["cz"])
                        if dz > max_dz:
                            continue
                        same_vf = (p["nv"] == pb["nv"]) and (pb.get("nf", p["nf"]) == p["nf"])
                        sc = dxy + dz + (0.0 if same_vf else 2.0)
                        if sc < best_sc:
                            best_sc = sc
                            best = (idx7, ob, pb, dxy, dz)
            if best is None:
                continue
            idx7, ob, pb, dxy, dz = best
            used.add(idx7)
            matched += 1
            dsx = (p["sx"] - pb["sx"]) / max(1e-4, pb["sx"]) * 100.0
            dsy = (p["sy"] - pb["sy"]) / max(1e-4, pb["sy"]) * 100.0
            dsz = (p["sz"] - pb["sz"]) / max(1e-4, pb["sz"]) * 100.0
            if dsx < -1.0 or dsy < -1.0 or dsz < -1.0:
                shrunk += 1
            if dsx > 1.0 or dsy > 1.0 or dsz > 1.0:
                grown += 1
            if any(abs(v) > 1.0 for v in (dsx, dsy, dsz)):
                by_obj[oname].append({
                    "part_idx": idx,
                    "base_obj": ob, "nv": p["nv"], "base_nv": pb["nv"],
                    "dsx": round(dsx, 1), "dsy": round(dsy, 1), "dsz": round(dsz, 1),
                })
    return by_obj, {"matched": matched, "shrunk": shrunk, "grown": grown}


def rep_stats(d, prefixes=None, include_faces=True):
    sigs = []
    for oname, pl in d.items():
        if prefixes and not any(oname.startswith(p) for p in prefixes):
            continue
        for p in pl:
            dims = tuple(sorted((round(p["sx"], 1), round(p["sy"], 1), round(p["sz"], 1))))
            if include_faces:
                sigs.append((p["nv"], p.get("nf", 0), dims))
            else:
                sigs.append((p["nv"], round(p["sx"], 1), round(p["sy"], 1), round(p["sz"], 1)))
    c = Counter(sigs)
    tot = len(sigs)
    uniq = len(c)
    rep = sum(v for v in c.values() if v > 1)
    exc = tot - uniq
    return {
        "total": tot, "unique": uniq, "repeated": rep,
        "pct": round(rep / max(1, tot) * 100.0, 2),
        "excess_pct": round(exc / max(1, tot) * 100.0, 2),
    }


def normalize_cause_text(text, all_obj_names):
    t = text
    for oname in all_obj_names:
        t = t.replace(oname, "")
    t = re.sub(r"YMY_[\u4e00-\u9fffA-Za-z0-9_]+", "", t)
    t = re.sub(r"[0-9]+(?:\.[0-9]+)?(?:%|mm|cm|m|ha|个|件|处|栋|座|景|条)?", "", t)
    t = re.sub(r"[\s，。、；：（）()\[\]【】/\-+_=~<>·,.;:!?]+", "", t)
    return t.lower()


def main():
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry))

    y7 = json.loads((ROOT / "references" / "ymy_y7_baseline_parts.json").read_text(encoding="utf-8"))
    cfg = json.loads((ROOT / "references" / "ymy_diff_reasons.json").read_text(encoding="utf-8"))
    live = extract_live_parts()

    d7_name, s7_name = match_diff(y7, live)
    d7_pos, s7_pos = match_diff_spatial_1to1(y7, live)
    union_changed = sorted(set(d7_name.keys()) | set(d7_pos.keys()))
    all_live_names = sorted(live.keys())

    causes = cfg.get("causes", [])
    if cfg.get("schema_version") not in ("Y11-cause-grouped", "Y12-cause-grouped") or not causes:
        print("FAIL: ymy_diff_reasons.json must use schema_version=Y11/Y12-cause-grouped with non-empty causes")
        sys.exit(1)

    bad_evidence = []
    cause_by_id = {}
    obj_to_cause = {}
    dup_obj_assign = []

    for c in causes:
        cid = c["id"]
        cause_by_id[cid] = c
        ev = c.get("code_evidence", {})
        fpath = ROOT / ev.get("file", "")
        sym = ev.get("symbol", "")
        pat = ev.get("pattern", "")
        if not fpath.is_file():
            bad_evidence.append(f"{cid}: missing file {ev.get('file')}")
        else:
            src = fpath.read_text(encoding="utf-8")
            if not sym or sym not in src:
                bad_evidence.append(f"{cid}: symbol {sym} not found in {ev.get('file')}")
            if not pat or pat not in src:
                bad_evidence.append(f"{cid}: pattern {pat} not found in {ev.get('file')}")
        for o in c.get("objects", []):
            if o in obj_to_cause:
                dup_obj_assign.append(f"{o} ({obj_to_cause[o]} & {cid})")
            obj_to_cause[o] = cid

    norm_texts = {c["id"]: normalize_cause_text(c["description"], all_live_names) for c in causes}
    near_dups = []
    max_sim = 0.0
    cids = [c["id"] for c in causes]
    for i in range(len(cids)):
        for j in range(i + 1, len(cids)):
            a, b = cids[i], cids[j]
            sim = difflib.SequenceMatcher(None, norm_texts[a], norm_texts[b]).ratio()
            if sim > max_sim:
                max_sim = sim
            if sim >= 0.80:
                near_dups.append((a, b, round(sim, 3)))

    missing_objs = []
    missing_parts = 0
    for oname in union_changed:
        if oname not in obj_to_cause:
            missing_objs.append(oname)
            missing_parts += max(len(d7_name.get(oname, [])), len(d7_pos.get(oname, [])))
    for m_obj in MUST_REGISTER:
        if m_obj not in obj_to_cause:
            missing_objs.append(f"{m_obj}(MUST_REGISTER)")

    cat_errors = []
    for oname, cid in sorted(obj_to_cause.items()):
        c = cause_by_id[cid]
        allowed = c.get("category_keywords", ["*"])
        if "*" not in allowed:
            if not any(kw in oname for kw in allowed):
                cat_errors.append(f"{oname} -> {cid} (allowed={allowed})")

    rep_all_std = rep_stats(live, include_faces=True)
    rep_nw10 = rep_stats(live, prefixes=NW10_PREFIX, include_faces=True)
    rep_qc4 = rep_stats(live, prefixes=QC4_PREFIX, include_faces=True)
    rep_zjs = rep_stats(live, prefixes=ZJS_PREFIX, include_faces=True)
    rep_cc7 = rep_stats(live, prefixes=CC7_PREFIX, include_faces=True)
    rep_fh = rep_stats(live, prefixes=FH_PREFIX, include_faces=True)
    rep_jz = rep_stats(live, prefixes=JZ_PREFIX, include_faces=True)
    total_changed_parts_name = sum(len(v) for v in d7_name.values())
    total_changed_parts_pos = sum(len(v) for v in d7_pos.values())

    lines = [
        "# 圆明三园 Y12 双口径零件尺度差异审计（基线 Y7 540a100）",
        "",
        "## 1. 总览与门禁结果",
        f"- **基线**：Y7 (540a100) -> 当前 Y12（共 {len(live)} 个建筑/桥梁对象，{rep_all_std['total']} 个独立部件）",
        f"- **口径 A（2.5 m 邻域匹配）**：匹配 {s7_name['matched']} 件，缩小 >1% 共 **{s7_name['shrunk']}** 件，增大 >1% 共 **{s7_name['grown']}** 件（合计变动 {total_changed_parts_name} 件 / {len(d7_name)} 对象）",
        f"- **口径 B（3.0 m 一对一空间位置匹配，对齐大黄独立脚本）**：匹配 {s7_pos['matched']} 件，缩小 >1% 共 **{s7_pos['shrunk']}** 件，增大 >1% 共 **{s7_pos['grown']}** 件（合计变动 {total_changed_parts_pos} 件 / {len(d7_pos)} 对象）",
        f"- **双口径并集覆盖**：共 **{len(union_changed)}** 个变动对象，漏登 **{len(missing_objs)}** 个（含回归必检：廓然大公_双鹤斋、澹怀堂_正殿）",
        f"- **原因分组与反套话**：{len(causes)} 条独立原因；归一化两两最大相似度 = **{max_sim:.3f}**（门禁 < 0.80，超标 {len(near_dups)} 对）",
        f"- **代码参数实证核验**：缺失/失配 {len(bad_evidence)} 项；跨类错配 {len(cat_errors)} 项；重复归属 {len(dup_obj_assign)} 项",
        "",
        "## 2. 分区零件级重复率（大黄标准 (v, f, sorted_dims@0.1m) 口径）",
        "| 分区 | 零件数 N | 唯一签名 U | 非唯一重复率 | 超额重复率 (N-U)/N |",
        "|---|---:|---:|---:|---:|",
        f"| **全园（292 对象）** | {rep_all_std['total']} | {rep_all_std['unique']} | **{rep_all_std['pct']}%** | {rep_all_std['excess_pct']}% |",
        f"| 西北 10 景 | {rep_nw10['total']} | {rep_nw10['unique']} | **{rep_nw10['pct']}%** | {rep_nw10['excess_pct']}% |",
        f"| 绮春园 4 景 | {rep_qc4['total']} | {rep_qc4['unique']} | **{rep_qc4['pct']}%** | {rep_qc4['excess_pct']}% |",
        f"| 正觉寺 | {rep_zjs['total']} | {rep_zjs['unique']} | **{rep_zjs['pct']}%** | {rep_zjs['excess_pct']}% |",
        f"| 长春园 7 景 | {rep_cc7['total']} | {rep_cc7['unique']} | **{rep_cc7['pct']}%** | {rep_cc7['excess_pct']}% |",
        f"| 福海环湖诸景 | {rep_fh['total']} | {rep_fh['unique']} | **{rep_fh['pct']}%** | {rep_fh['excess_pct']}% |",
        f"| 后湖九洲诸景 | {rep_jz['total']} | {rep_jz['unique']} | **{rep_jz['pct']}%** | {rep_jz['excess_pct']}% |",
        "",
        "## 3. 按真实原因分组登记表",
        "| 原因 ID | 标题 | 覆盖对象数 | 口径A变动件 | 口径B变动件 | 代码实证 | 依据来源 |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for c in causes:
        cid = c["id"]
        objs = c.get("objects", [])
        na = sum(len(d7_name.get(o, [])) for o in objs)
        nb = sum(len(d7_pos.get(o, [])) for o in objs)
        ev = c["code_evidence"]
        lines.append(f"| {cid} | {c['title']} | {len(objs)} | {na} | {nb} | {ev['file']}::{ev['symbol']} | {c['source']} |")

    lines.extend([
        "",
        "## 4. Y7 -> Y12 双口径变动对象逐项明细",
        "| 对象名 | 归属原因 ID | 口径A变动件 | 口径B变动件 | 最大缩小(dsx/dsy/dsz%) | 最大增大(dsx/dsy/dsz%) |",
        "|---|---|---:|---:|---|---|",
    ])
    for oname in union_changed:
        la = d7_name.get(oname, [])
        lb = d7_pos.get(oname, [])
        lst = lb if lb else la
        wmin = min(lst, key=lambda x: min(x["dsx"], x["dsy"], x["dsz"]))
        wmax = max(lst, key=lambda x: max(x["dsx"], x["dsy"], x["dsz"]))
        lines.append(f"| {oname} | {obj_to_cause.get(oname, 'MISSING')} | {len(la)} | {len(lb)} | {wmin['dsx']}/{wmin['dsy']}/{wmin['dsz']}% | {wmax['dsx']}/{wmax['dsy']}/{wmax['dsz']}% |")

    out_md = LOG_DIR / "ymy_y12_diff_audit.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok = (
        len(bad_evidence) == 0
        and len(near_dups) == 0
        and len(missing_objs) == 0
        and len(cat_errors) == 0
        and len(dup_obj_assign) == 0
    )
    print(
        f"Y12 DUAL-MATCHER DIFF AUDIT GATE: {'PASS' if ok else 'FAIL'} | "
        f"causes={len(causes)}, max_sim={max_sim:.3f}(<0.80) | "
        f"name2.5m(objs={len(d7_name)}, shrunk={s7_name['shrunk']}, grown={s7_name['grown']}) | "
        f"pos3.0m(objs={len(d7_pos)}, shrunk={s7_pos['shrunk']}, grown={s7_pos['grown']}) | "
        f"union={len(union_changed)} | rep_std={rep_all_std['pct']}% | "
        f"bad_ev={len(bad_evidence)}, near_dup={len(near_dups)}, missing={len(missing_objs)}, cat_err={len(cat_errors)}"
    )
    if not ok:
        if bad_evidence: print("  BAD_EVIDENCE:", bad_evidence)
        if near_dups: print("  NEAR_DUPS:", near_dups)
        if missing_objs: print("  MISSING:", missing_objs[:30])
        if cat_errors: print("  CAT_ERRORS:", cat_errors[:15])
        if dup_obj_assign: print("  DUP_ASSIGN:", dup_obj_assign[:10])
        sys.exit(1)


if __name__ == "__main__":
    main()

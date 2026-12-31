"""Batch Y11 Permanent Cause-Grouped Diff Audit & Anti-Template Gate (vs Y7 540a100).
Replaces Y10 bypassable per-object string check with:
  1. Cause-grouped honest registration in references/ymy_diff_reasons.json
  2. Normalization (strip object names, counts, numbers, punctuation) + pairwise similarity gate (< 0.80)
  3. Real code-evidence verification (file + symbol + literal parameter pattern must exist in repo code)
  4. 100% part-level & object-level coverage vs Y7 (540a100), including explicit check of previously missed objects
  5. Category consistency across causes
Generates logs/ymy_y11_diff_audit.md.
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
MUST_REGISTER = (
    "YMY_桥_碧桐书院桥",
    "YMY_桥_镂月开云桥",
    "YMY_玉玲珑馆_映翠楼南厅",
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
    return {"total": tot, "unique": uniq, "repeated": rep, "pct": round(rep / max(1, tot) * 100.0, 2)}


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

    d7, s7 = match_diff(y7, live)
    all_live_names = sorted(live.keys())

    causes = cfg.get("causes", [])
    if cfg.get("schema_version") != "Y11-cause-grouped" or not causes:
        print("FAIL: ymy_diff_reasons.json must use schema_version=Y11-cause-grouped with non-empty causes")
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
    for oname, plist in sorted(d7.items()):
        if oname not in obj_to_cause:
            missing_objs.append(oname)
            missing_parts += len(plist)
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
    rep_all_strict = rep_stats(live, include_faces=False)
    rep_cc7_std = rep_stats(live, prefixes=CC7_PREFIX, include_faces=True)
    total_changed_parts = sum(len(v) for v in d7.values())

    lines = [
        "# 圆明三园 Y11 按真实原因分组的尺度差异审计（基线 Y7 540a100）",
        "",
        "## 1. 总览与门禁结果",
        f"- **基线**：Y7 (540a100) -> 当前 Y11（共 {len(live)} 个建筑/桥梁对象，{rep_all_std['total']} 个独立部件）",
        f"- **Y7 -> Y11 部件级匹配**：匹配 {s7['matched']} 部件，缩小 >1% 共 **{s7['shrunk']}** 部件，增大 >1% 共 **{s7['grown']}** 部件，合计变动 **{total_changed_parts}** 部件（涉及 **{len(d7)}** 个对象）",
        f"- **原因分组数**：{len(causes)} 条独立原因；归一化两两最大相似度 = **{max_sim:.3f}**（门禁 < 0.80，超标 {len(near_dups)} 对）",
        f"- **代码参数实证核验**：缺失/失配 {len(bad_evidence)} 项；漏登对象 {len(missing_objs)} 个（漏登部件 {missing_parts} 个）；跨类错配 {len(cat_errors)} 项",
        f"- **部件级重复率（标准 (v, f, sorted_dims@0.1m) 口径）**：全园 **{rep_all_std['pct']}%**（{rep_all_std['repeated']}/{rep_all_std['total']}，独立图元 {rep_all_std['unique']}）；长春园 7 景 **{rep_cc7_std['pct']}%**",
        f"- **部件级重复率（旧严格 (v, sx, sy, sz@0.1m) 口径）**：全园 **{rep_all_strict['pct']}%**",
        "",
        "## 2. 按真实原因分组登记表（含代码实证与史料/工程依据）",
        "| 原因 ID | 标题 | 覆盖对象数 | 命中 Y7 变动部件数 | 代码实证 | 依据来源 |",
        "|---|---|---:|---:|---|---|",
    ]
    for c in causes:
        cid = c["id"]
        objs = c.get("objects", [])
        n_parts = sum(len(d7.get(o, [])) for o in objs)
        ev = c["code_evidence"]
        lines.append(f"| {cid} | {c['title']} | {len(objs)} | {n_parts} | {ev['file']}::{ev['symbol']} | {c['source']} |")

    lines.extend(["", "## 3. 各原因详细说明与受影响对象清单"])
    for c in causes:
        cid = c["id"]
        objs = sorted(c.get("objects", []))
        changed_in_c = [o for o in objs if o in d7]
        lines.append(f"### {cid} — {c['title']}")
        lines.append(f"- **说明**：{c['description']}")
        lines.append(f"- **依据**：{c['source']}")
        lines.append(f"- **代码实证**：{c['code_evidence']['file']} -> {c['code_evidence']['symbol']} ({c['code_evidence']['pattern']})")
        lines.append(f"- **登记对象（{len(objs)} 个，Y7 2.5m 匹配变动 {len(changed_in_c)} 个）**：" + "、".join(objs))
        lines.append("")

    lines.extend([
        "## 4. Y7 -> Y11 变动对象逐项明细",
        "| 对象名 | 归属原因 ID | 变动部件数 | 最大缩小(dsx/dsy/dsz%) | 最大增大(dsx/dsy/dsz%) |",
        "|---|---|---:|---|---|",
    ])
    for oname in sorted(d7.keys()):
        lst = d7[oname]
        wmin = min(lst, key=lambda x: min(x["dsx"], x["dsy"], x["dsz"]))
        wmax = max(lst, key=lambda x: max(x["dsx"], x["dsy"], x["dsz"]))
        lines.append(f"| {oname} | {obj_to_cause.get(oname, 'MISSING')} | {len(lst)} | {wmin['dsx']}/{wmin['dsy']}/{wmin['dsz']}% | {wmax['dsx']}/{wmax['dsy']}/{wmax['dsz']}% |")

    out_md = LOG_DIR / "ymy_y11_diff_audit.md"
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
        f"Y11 CAUSE-GROUPED DIFF AUDIT GATE: {'PASS' if ok else 'FAIL'} | "
        f"causes={len(causes)}, max_sim={max_sim:.3f}(<0.80) | "
        f"Y7->Y11(objs={len(d7)}, parts={total_changed_parts}, shrunk={s7['shrunk']}, grown={s7['grown']}) | "
        f"rep_std={rep_all_std['pct']}% (cc7={rep_cc7_std['pct']}%) | "
        f"bad_ev={len(bad_evidence)}, near_dup={len(near_dups)}, missing={len(missing_objs)}, cat_err={len(cat_errors)}"
    )
    if not ok:
        if bad_evidence: print("  BAD_EVIDENCE:", bad_evidence)
        if near_dups: print("  NEAR_DUPS:", near_dups)
        if missing_objs: print("  MISSING:", missing_objs[:15])
        if cat_errors: print("  CAT_ERRORS:", cat_errors[:15])
        if dup_obj_assign: print("  DUP_ASSIGN:", dup_obj_assign[:10])
        sys.exit(1)


if __name__ == "__main__":
    main()

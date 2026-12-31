"""Batch Y10 Permanent Diff Audit & Anti-Copy-Paste Gate (vs Y7 540a100 and vs Y9 1a30051).
Fails (exit code 1) if any object with >1% part size change vs Y7 or Y9 lacks a specific,
non-copy-pasted, category-consistent reason in references/ymy_diff_reasons.json.
Also generates logs/ymy_y10_diff_audit.md with full per-object/per-part tables.
"""

import json
import math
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
            parts.append({
                "nv": len(comp),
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


def match_diff(base_dict, cur_dict):
    base_all = [(o, p) for o, pl in base_dict.items() for p in pl]
    by_obj = defaultdict(list)
    matched = 0
    shrunk = 0
    grown = 0
    for oname, pl in cur_dict.items():
        for p in pl:
            best = None
            bd = 999.0
            for ob, pb in base_all:
                dxy = math.hypot(p["cx"] - pb["cx"], p["cy"] - pb["cy"])
                if dxy > 2.5:
                    continue
                dz = abs(p["cz"] - pb["cz"])
                if dz > 2.5:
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
                    "base_obj": ob, "nv": p["nv"], "base_nv": pb["nv"],
                    "dsx": round(dsx, 1), "dsy": round(dsy, 1), "dsz": round(dsz, 1),
                })
    return by_obj, {"matched": matched, "shrunk": shrunk, "grown": grown}


def rep_stats(d, prefixes=None):
    sigs = []
    for oname, pl in d.items():
        if prefixes and not any(oname.startswith(p) for p in prefixes):
            continue
        for p in pl:
            sigs.append((p["nv"], round(p["sx"], 1), round(p["sy"], 1), round(p["sz"], 1)))
    c = Counter(sigs)
    tot = len(sigs)
    uniq = len(c)
    rep = sum(v for v in c.values() if v > 1)
    return {"total": tot, "unique": uniq, "repeated": rep, "pct": round(rep / max(1, tot) * 100.0, 2)}


def main():
    entry = ROOT / "blender" / "圆明三园_结构校核.blend"
    bpy.ops.wm.open_mainfile(filepath=str(entry))

    y7 = json.loads((ROOT / "references" / "ymy_y7_baseline_parts.json").read_text(encoding="utf-8"))
    y9 = json.loads((ROOT / "references" / "ymy_y9_baseline_parts.json").read_text(encoding="utf-8"))
    reasons = json.loads((ROOT / "references" / "ymy_diff_reasons.json").read_text(encoding="utf-8"))
    live = extract_live_parts()

    d7, s7 = match_diff(y7, live)
    d9, s9 = match_diff(y9, live)

    all_changed = sorted(set(d7.keys()) | set(d9.keys()))
    missing = []
    mismatch = []
    reason_counts = Counter()

    for oname in all_changed:
        r = reasons.get(oname, "").strip()
        if len(r) < 12:
            missing.append(oname)
            continue
        reason_counts[r] += 1
        # Anti-boilerplate / category consistency checks
        if ("牌坊" in r) and ("牌坊" not in oname):
            mismatch.append(f"{oname}: 非牌坊对象误套牌坊理由")
        if ("石桥" in r or "桥墩" in r) and ("桥" not in oname):
            mismatch.append(f"{oname}: 非石桥对象误套石桥理由")
        if ("含经堂" in r) and ("含经堂" not in oname):
            mismatch.append(f"{oname}: 非含经堂对象误套含经堂理由")

    dup_reasons = [(r, c) for r, c in reason_counts.items() if c > 1]

    r_all_y9 = rep_stats(y9)
    r_all_y10 = rep_stats(live)
    r_cc7_y9 = rep_stats(y9, CC7_PREFIX)
    r_cc7_y10 = rep_stats(live, CC7_PREFIX)

    # Write logs/ymy_y10_diff_audit.md
    lines = [
        "# 圆明三园第 Y10 批合入前全量 Diff 审计报告（对照 Y7 `540a100` 与 Y9 `1a30051`）",
        "",
        "## 1. 总体汇总",
        "| 对比基线 | 当前对象数 | 当前部件数 | 匹配部件数 | 较基线缩小 >1% | 较基线增大 >1% | 变更对象数 | 未登记/套用理由 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        f"| 对照 Y7 (`540a100`) | {len(live)} | {sum(len(v) for v in live.values())} | {s7['matched']} | {s7['shrunk']} | {s7['grown']} | {len(d7)} | {len(missing)+len(mismatch)+len(dup_reasons)} |",
        f"| 对照 Y9 (`1a30051`) | {len(live)} | {sum(len(v) for v in live.values())} | {s9['matched']} | {s9['shrunk']} | {s9['grown']} | {len(d9)} | {len(missing)+len(mismatch)+len(dup_reasons)} |",
        "",
        "## 2. 逐部件尺寸敏感模板重复率（Y9 前 vs Y10 后，签名 `(nv, sx@0.1m, sy@0.1m, sz@0.1m)`）",
        "| 范围 | Y9 部件总数 | Y9 唯一签名 | Y9 重复率 | Y10 部件总数 | Y10 唯一签名 | Y10 重复率 | 变化 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        f"| 全园全部建筑 | {r_all_y9['total']} | {r_all_y9['unique']} | {r_all_y9['pct']:.2f}% | {r_all_y10['total']} | {r_all_y10['unique']} | {r_all_y10['pct']:.2f}% | {r_all_y10['pct']-r_all_y9['pct']:+.2f} pp |",
        f"| 长春园 7 精修景区 | {r_cc7_y9['total']} | {r_cc7_y9['unique']} | {r_cc7_y9['pct']:.2f}% | {r_cc7_y10['total']} | {r_cc7_y10['unique']} | {r_cc7_y10['pct']:.2f}% | {r_cc7_y10['pct']-r_cc7_y9['pct']:+.2f} pp |",
        "",
        "## 3. 对照 Y7（`540a100`）全部 >1% 尺寸变动对象与逐条依据",
        "| 对象名 | 变动部件数 | 最大缩小(dsx/dsy/dsz%) | 最大增大(dsx/dsy/dsz%) | 具体依据（非复制粘贴） |",
        "|---|---:|---|---|---|",
    ]
    for oname in sorted(d7.keys()):
        lst = d7[oname]
        wmin = min(lst, key=lambda x: min(x["dsx"], x["dsy"], x["dsz"]))
        wmax = max(lst, key=lambda x: max(x["dsx"], x["dsy"], x["dsz"]))
        lines.append(f"| `{oname}` | {len(lst)} | {wmin['dsx']}/{wmin['dsy']}/{wmin['dsz']}% | {wmax['dsx']}/{wmax['dsy']}/{wmax['dsz']}% | {reasons.get(oname, 'MISSING')} |")

    lines.extend([
        "",
        "## 4. 对照 Y9（`1a30051`）全部 >1% 尺寸变动对象与逐条依据",
        "| 对象名 | 变动部件数 | 最大缩小(dsx/dsy/dsz%) | 最大增大(dsx/dsy/dsz%) | 具体依据（非复制粘贴） |",
        "|---|---:|---|---|---|",
    ])
    for oname in sorted(d9.keys()):
        lst = d9[oname]
        wmin = min(lst, key=lambda x: min(x["dsx"], x["dsy"], x["dsz"]))
        wmax = max(lst, key=lambda x: max(x["dsx"], x["dsy"], x["dsz"]))
        lines.append(f"| `{oname}` | {len(lst)} | {wmin['dsx']}/{wmin['dsy']}/{wmin['dsz']}% | {wmax['dsx']}/{wmax['dsy']}/{wmax['dsz']}% | {reasons.get(oname, 'MISSING')} |")

    out_md = LOG_DIR / "ymy_y10_diff_audit.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok = (len(missing) == 0) and (len(mismatch) == 0) and (len(dup_reasons) == 0)
    print(f"Y10 DIFF AUDIT GATE: {'PASS' if ok else 'FAIL'} | Y7->Y10(objs={len(d7)}, shrunk={s7['shrunk']}, grown={s7['grown']}) | Y9->Y10(objs={len(d9)}, shrunk={s9['shrunk']}, grown={s9['grown']}) | missing={len(missing)}, mismatch={len(mismatch)}, dup_reasons={len(dup_reasons)}")
    if not ok:
        if missing: print("  MISSING:", missing[:10])
        if mismatch: print("  MISMATCH:", mismatch[:10])
        if dup_reasons: print("  DUP_REASONS:", dup_reasons[:5])
        sys.exit(1)


if __name__ == "__main__":
    main()

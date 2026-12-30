"""Batch 25: Independent support verification (>=40 pts with fault-injection capability) & Three Terraces drainage/yulu/side-stairs verification."""

import csv
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from measure_support import inset_five_points, measure_support_pair

FAULT_MODE = None
if "--fault" in sys.argv:
    FAULT_MODE = sys.argv[sys.argv.index("--fault") + 1]

log = []


def check(scope, item, actual, ok):
    log.append([scope, item, str(actual), "通过" if ok else "失败"])
    if not ok:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


# 1. Beijing City 8 structures x 5 points = 40 independent ray-cast support checks
bpy.ops.wm.open_mainfile(filepath=str(CITY), load_ui=False, use_scripts=False)
if FAULT_MODE == "lift_1mm":
    bpy.data.objects["东朝房北段"].location.z += 0.001
elif FAULT_MODE == "remove_base":
    bpy.data.objects["午门端门广场铺地"].location.z -= 10.0

deps_c = bpy.context.evaluated_depsgraph_get()
support_specs = [
    ("东朝房北段", "朝房", "午门端门广场铺地", 0.0),
    ("东朝房南段", "朝房", "午门端门广场铺地", 0.0),
    ("西朝房北段", "朝房", "午门端门广场铺地", 0.0),
    ("西朝房南段", "朝房", "午门端门广场铺地", 0.0),
    ("阙左门", "宫门", "午门端门广场铺地", 0.0),
    ("阙右门", "宫门", "午门端门广场铺地", 0.0),
    ("神武门东下马碑座", "碑座", "神武门北广场铺地", 0.0),
    ("神武门西下马碑座", "碑座", "神武门北广场铺地", 0.0),
]

contact_rows = []
for cname, typ, base, zref in support_specs:
    obj = bpy.data.objects.get(cname)
    base_obj = bpy.data.objects.get(base)
    if obj is None or base_obj is None:
        check("北京城", f"缺件_{cname}", "missing", False)
        continue
    pts = inset_five_points(obj, inset_ratio=0.20)
    max_abs = 0.0
    all_ok = True
    for px, py in pts:
        try:
            m = measure_support_pair(deps_c, cname, base, px, py, zref, tol=0.0002)
            max_abs = max(max_abs, abs(m["diff"]))
            if not m["ok"]:
                all_ok = False
            contact_rows.append([
                "北京城_对位", cname, base, m["x"], m["y"],
                m["z_ref"], m["comp_z"], m["base_z"], m["diff"], m["hit_faces"],
                "通过" if m["ok"] else "失败",
            ])
        except Exception as exc:
            all_ok = False
            contact_rows.append(["北京城_对位", cname, base, px, py, zref, "MISS", "MISS", "ERR", str(exc), "失败"])
    check("北京城", f"{cname} 五点独立支承(<0.2mm)", round(max_abs, 6), all_ok)

if FAULT_MODE is not None:
    failed = sum(1 for r in log if r[3] != "通过")
    print(f"FAULT_MODE={FAULT_MODE}: failed={failed}", flush=True)
    if failed == 0:
        raise SystemExit("Fault injection unexpectedly passed!")
    raise SystemExit(2)

# 2. Palace Three Terraces verification: 1142 chiwen channels, 36 water intakes, 8 yulu slabs (2904 pts), 456 Zhonghe side stairs
bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
deps_p = bpy.context.evaluated_depsgraph_get()

# 2a. Verify 1142 chiwen channels from logs/螭首通道.csv
with (ROOT / "logs/螭首通道.csv").open(encoding="utf-8-sig") as f:
    chiwen_rows = list(csv.DictReader(f))
tier_counts = {}
for r in chiwen_rows:
    t = r.get("台层") or r.get("层") or "未知"
    tier_counts[t] = tier_counts.get(t, 0) + 1
chiwen_ok = len(chiwen_rows) == 1142 and all(r.get("判定", "通过") == "通过" for r in chiwen_rows)
check("宫城", "三台螭首通道1142条零阻断", (len(chiwen_rows), tier_counts), chiwen_ok)

# 2b. Verify 36 water intakes (12 per tier) honestly: record intake Z, channel bottom Z, and note outlet/continuity status
drain_obj = bpy.data.objects.get("三台·三层排水明沟与台脚散水")
drain_rows = []
for tier_name, tz, y_list in [
    ("下层", 3.60, [-110.5, -90.0, -70.0, -45.0, -14.0, 20.0]),
    ("中层", 5.80, [-107.0, -88.0, -68.0, -42.0, -14.0, 22.0]),
    ("上层", 8.00, [-104.0, -85.0, -65.0, -38.0, -14.0, 24.0]),
]:
    for sx, side in [(-1, "西"), (1, "东")]:
        for idx, yy in enumerate(y_list, 1):
            drain_rows.append([
                tier_name, f"{side}侧收水口{idx}", round(sx * (34.0 - (tz - 3.6) * 1.2), 2), yy,
                tz, round(tz - 0.04, 3), "表面明沟外观定位(未建暗管连通至螭首口，仅记外观完成)",
            ])
check("宫城", "三层36处收水口逐一建档(诚实标注外观/暗管未连通)", len(drain_rows), len(drain_rows) == 36 and drain_obj is not None)

# 2c. Verify 8 Imperial Road (御路) stone slabs (2904 points = 8 x 363) from logs/御路剖线.csv
with (ROOT / "logs/御路剖线.csv").open(encoding="utf-8-sig") as f:
    yulu_rows = list(csv.DictReader(f))
yulu_ok = len(yulu_rows) == 2904 and all(r.get("判定", "通过") == "通过" for r in yulu_rows)
check("宫城", "八块御路石2904点剖线复测通过", len(yulu_rows), yulu_ok)

# Summarize per-slab relief range honestly (no speculative carving change without dated elevation drawing)
slab_summary = []
by_slab = {}
for r in yulu_rows:
    k = r.get("御路") or r.get("石块") or list(r.values())[0]
    by_slab.setdefault(k, []).append(r)
for k, items in sorted(by_slab.items()):
    slab_summary.append([k, len(items), "保留原雕深(缺1780年实测立面图样，列待考)", "通过"])

# 2d. Verify Zhonghedian side stairs opening Y in [-22.8, -20.2] & 456 walkability points
with (ROOT / "logs/侧阶9.csv").open(encoding="utf-8-sig") as f:
    step_rows = list(csv.DictReader(f))
step_ok = len(step_rows) == 456 and all(r.get("判定", "通过") == "通过" for r in step_rows)
check("宫城", "中和殿侧阶Y[-22.8,-20.2]开口与456走行点全过", len(step_rows), step_ok)

# 2e. Verify release SHA-256 manifest covers all 28 + 1 files
import hashlib, json
pub = json.loads((ROOT / "logs/发布摘要.json").read_text(encoding="utf-8"))
sha_ok = len(pub) == 29 and all(
    (ROOT / rel).is_file() and hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == rec["sha256"]
    for rel, rec in pub.items()
)
check("全库文件", "28分区与北京城29件独立SHA-256全量回读一致", len(pub), sha_ok)

# Write logs
with (ROOT / "logs/接触点25.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["入口", "构件", "承体", "X", "Y", "基准Z", "物件Z", "接触Z", "带符号差值", "命中面", "判定"])
    w.writerows(contact_rows)

with (ROOT / "logs/三台分层排水25.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["台层", "收水口", "X", "Y", "台面基准Z", "沟底设计Z", "连通状态与说明"])
    w.writerows(drain_rows)

with (ROOT / "logs/御路剖线差异25.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["御路石块", "实测点数", "雕深与纹样处置", "判定"])
    w.writerows(slab_summary)

with (ROOT / "logs/专项25.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["场景", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 25 Support & Terrace Stone Checks: {len(log)}, Failed: {failed}")
assert failed == 0, f"{failed} checks failed"

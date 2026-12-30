"""Batch 32 stills (415-428): 12-Chapter Static Final Audit full-environment stills (1 per chapter) + 2 paired gray models.
Supports --part 1|2|3 to keep per-process EEVEE memory low, merging logs/机位32.json and logs/亮度32.csv."""

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import CITY, PALACE, ROOT
from render_batch_stills import render_shots

ALL_SHOTS = [
    # Part 1: CITY entry shots (4)
    (415, "第一章_盛世初晓_北京城与紫禁城全环境俯斜视", CITY, (420.0, -760.0, 420.0), (0.0, -40.0, 15.0), 32.0, False, "北京城"),
    (416, "第三章_午门与金水河_午门广场端门朝房全环境", CITY, (150.0, -720.0, 75.0), (0.0, -500.0, 10.0), 35.0, False, "北京城"),
    (417, "第十二章_历史回响_全城中轴至景山全环境", CITY, (-360.0, -680.0, 390.0), (0.0, 60.0, 15.0), 30.0, False, "北京城"),
    (418, "第十二章_历史回响_全城中轴至景山全环境灰模", CITY, (-360.0, -680.0, 390.0), (0.0, 60.0, 15.0), 30.0, True, "北京城"),
    # Part 2: PALACE entry shots (5)
    (419, "第二章_皇城巍峨_城墙西南角楼与筒子河全环境", PALACE, (-490.0, -580.0, 58.0), (-365.0, -465.0, 14.0), 35.0, False, "宫城"),
    (420, "第四章_天下之中_太和殿与三台全环境正面", PALACE, (85.0, -245.0, 52.0), (0.0, -82.0, 16.0), 35.0, False, "宫城"),
    (421, "第五章_太和殿的细节_重檐斗栱正吻与三台石作近景", PALACE, (42.0, -142.0, 26.0), (0.0, -80.0, 20.0), 42.0, False, "宫城"),
    (422, "第五章_太和殿的细节_重檐斗栱正吻与三台石作灰模", PALACE, (42.0, -142.0, 26.0), (0.0, -80.0, 20.0), 42.0, True, "宫城"),
    (423, "第六章_金銮宝殿_太和殿内景宝座与藻井全环境", PALACE, (0.0, -94.0, 13.5), (0.0, -75.0, 14.5), 24.0, False, "宫城"),
    # Part 3: PALACE entry shots (5)
    (424, "第七章_中和殿与保和殿_二殿与后三台全环境", PALACE, (95.0, -35.0, 55.0), (0.0, 15.0, 14.0), 35.0, False, "宫城"),
    (425, "第八章_深宫内廷_后三宫与东西六宫全环境", PALACE, (175.0, 110.0, 125.0), (0.0, 260.0, 10.0), 32.0, False, "宫城"),
    (426, "第九章_养心殿的一天_养心殿院落全环境", PALACE, (-30.0, 140.0, 38.0), (-82.0, 210.0, 7.0), 38.0, False, "宫城"),
    (427, "第十章_皇家园林_御花园全环境俯斜视", PALACE, (65.0, 335.0, 48.0), (0.0, 415.0, 8.0), 35.0, False, "宫城"),
    (428, "第十一章_夕照紫禁城_宁寿宫区与东路全环境", PALACE, (430.0, 80.0, 130.0), (245.0, 240.0, 10.0), 34.0, False, "宫城"),
]

part = None
if "--part" in sys.argv:
    part = int(sys.argv[sys.argv.index("--part") + 1])

if part == 1:
    shots = ALL_SHOTS[0:4]
elif part == 2:
    shots = ALL_SHOTS[4:9]
elif part == 3:
    shots = ALL_SHOTS[9:14]
else:
    shots = ALL_SHOTS

man_path = ROOT / "logs/机位32.json"
bri_path = ROOT / "logs/亮度32.csv"
prev_man = json.loads(man_path.read_text(encoding="utf-8")) if (part and part > 1 and man_path.exists()) else {}
prev_bri = {}
if part and part > 1 and bri_path.exists():
    with bri_path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            prev_bri[r["图号"]] = r

render_shots(32, shots)

# Merge previous manifest & brightness rows when running in parts
if prev_man:
    cur_man = json.loads(man_path.read_text(encoding="utf-8"))
    prev_man.update(cur_man)
    ordered = {k: prev_man[k] for k in sorted(prev_man.keys(), key=int)}
    man_path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if prev_bri:
    cur_rows = []
    fieldnames = None
    with bri_path.open(encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        fieldnames = rd.fieldnames
        for r in rd:
            prev_bri[r["图号"]] = r
    ordered_rows = [prev_bri[k] for k in sorted(prev_bri.keys(), key=int)]
    with bri_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(ordered_rows)

print(f"Batch 32 stills part={part} complete.")

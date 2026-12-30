"""Measure PNG luminance stats for batch N (from logs/机位N.json -> logs/亮度N.csv)."""

import csv
import json
import sys
from pathlib import Path

import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
batch = int(argv[0])
records = json.loads((root / "logs" / f"机位{batch}.json").read_text(encoding="utf-8"))
rows = []
for key in sorted(records, key=int):
    rec = records[key]
    im = bpy.data.images.load(str(root / "preview" / (rec["image"] + ".png")), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    data = np.empty(len(im.pixels), dtype=np.float32)
    im.pixels.foreach_get(data)
    rgb = data.reshape((-1, 4))[:, :3]
    code = 255.0 * (rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
    low, mid, high = np.percentile(code, [1, 50, 99])
    black = float(np.mean(np.max(rgb, axis=1) <= 2 / 255))
    white = float(np.mean(np.min(rgb, axis=1) >= 253 / 255))
    rows.append([
        int(key),
        round(float(low), 2),
        round(float(mid), 2),
        round(float(high), 2),
        round(100.0 * black, 2),
        round(100.0 * white, 2),
    ])

with (root / "logs" / f"亮度{batch}.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["图号", "P1", "P50", "P99", "全黑近似%", "全白近似%"])
    w.writerows(rows)
print(f"Measured {len(rows)} stills -> logs/亮度{batch}.csv")

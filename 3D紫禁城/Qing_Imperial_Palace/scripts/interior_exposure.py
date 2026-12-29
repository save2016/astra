"""Measure saved PNG values, without editing them. Run with Blender for its bundled NumPy."""

import csv
import json
from pathlib import Path

import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
records = json.loads((root / "logs/第五批机位.json").read_text())
rows = []
for n in range(78, 106):
    rec = records[str(n)]
    im = bpy.data.images.load(
        str(root / "preview" / (rec["image"] + ".png")), check_existing=False
    )
    assert tuple(im.size) == (1088, 704)
    # Non-Color reads the encoded values irrespective of the current view transform.
    im.colorspace_settings.name = "Non-Color"
    data = np.empty(len(im.pixels), dtype=np.float32)
    im.pixels.foreach_get(data)
    rgb = data.reshape((-1, 4))[:, :3]
    assert np.isfinite(rgb).all()
    code = 255 * (rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32))
    low, mid, high = np.percentile(code, [1, 50, 99])
    black = np.mean(np.max(rgb, axis=1) <= 2 / 255)
    white = np.mean(np.min(rgb, axis=1) >= 253 / 255)
    rows.append(
        [
            rec["image"],
            round(float(low), 2),
            round(float(mid), 2),
            round(float(high), 2),
            round(100 * black, 4),
            round(100 * white, 4),
        ]
    )
    bpy.data.images.remove(im)
with (root / "logs/第五批亮度.csv").open("w", encoding="utf-8-sig", newline="") as file:
    csv.writer(file, lineterminator="\n").writerows(
        [["图", "编码亮度P1", "P50", "P99", "三通道均不高于2占比%", "三通道均不低于253占比%"]]
        + rows
    )
print(len(rows), "static views measured")

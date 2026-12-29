"""Check the current package and Bot brief. No checkout, commit or edit is performed."""

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(root, staged=False):
    errors = []
    state = json.loads((root / "progress.json").read_text(encoding="utf-8"))
    brief = (root / state["next_prompt"]).resolve()
    task = brief.read_text(encoding="utf-8")
    title = task.splitlines()[0]
    latest = state["completed_batch"]
    next_batch = state["next_batch"]
    first, last = state["preview_range"]
    expected = [
        f"<!-- model-batch={latest} next={next_batch} -->",
        f"{first}–{last}",
        state["input_revision"],
        state["evidence"],
    ]
    if (
        state["next_task"] not in title
        or next_batch != latest + 1
        or any(x not in task for x in expected)
    ):
        errors.append("模型批次、依据、图号或下一步任务与提示词不一致")
    for name in state["assets"]:
        if name not in task or not (root / name).is_file():
            errors.append(f"模型入口缺失 {name}")
    readme = (root / "README.md").read_text(encoding="utf-8")
    for md in [root / "README.md", brief]:
        for path in re.findall(r"\]\(([^)#]+)", md.read_text(encoding="utf-8")):
            if "://" not in path and not (md.parent / path).exists():
                errors.append(f"链接不存在 {md.name} → {path}")
    for index in range(first, last + 1):
        images = list((root / "preview").glob(f"{index:02d}_*.png"))
        if len(images) != 1 or images[0].name not in readme:
            errors.append(f"检查图 {index} 缺失、重复或没有索引")
    if not (root / state["evidence"]).is_file():
        errors.append("缺少本批依据文件")
    if latest >= 4:
        records = json.loads((root / "logs/第四批机位.json").read_text(encoding="utf-8"))
        shots = {int(r["image"].split("_")[0]): r for r in records}
        if len(records) != 39 or set(shots) != set(range(39, 78)):
            errors.append("第四批机位需要逐一对应图 39–77")
        for r in records:
            if not (root / "preview" / (r["image"] + ".png")).is_file():
                errors.append(f"缺少检查图 {r['image']}")
        pairs = [(41, 42), (45, 69), (46, 71), (47, 72), (49, 73)]
        pairs.extend((n, n + 1) for n in range(54, 66, 2))
        for a, b in pairs:
            if a not in shots or b not in shots:
                continue
            real, gray = shots[a], shots[b]
            keys = ("eye", "aim", "mm", "ortho_m", "sun", "scope", "target")
            if real["neutral"] or not gray["neutral"] or any(real[k] != gray[k] for k in keys):
                errors.append(f"图 {a} 和 {b} 的灰模与实材对照不一致")
        for detail, count in [("螭首通道", 1142), ("月台器物清单", 28), ("御路剖线", 2904)]:
            with (root / "logs" / (detail + ".csv")).open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            if len(rows) != count or any(r.get("判定", "通过") != "通过" for r in rows):
                errors.append(f"第四批明细缺行或有失败项 {detail}")
    if latest >= 5:
        views = json.loads((root / "logs/第五批机位.json").read_text(encoding="utf-8"))
        if set(views) != {str(i) for i in range(78, 106)}:
            errors.append("第五批需要图 78–105 的机位")
        for i, r in views.items():
            if (
                not r["image"].startswith(i + "_")
                or not (root / "preview" / (r["image"] + ".png")).is_file()
            ):
                errors.append(f"第五批检查图不对应 {i}")
        for n in (79, 81, *range(88, 102, 2)):
            if str(n) not in views or str(n + 1) not in views:
                continue
            a, b = views[str(n)], views[str(n + 1)]
            keys = ("scope", "cut", "eye", "rotation", "lens_mm", "ortho_m", "sun", "exposure")
            if any(a[k] != b[k] for k in keys):
                errors.append(f"第五批图 {n} 与 {n + 1} 的机位、曝光或光向不同")
            if n >= 88:
                if a["gray"] or not b["gray"] or a["lights"] != b["lights"]:
                    errors.append(f"第五批灰模对照不符 {n}")
            elif set(a["lights"]) != {"MorningSun"} or not {
                "V10_Light_THD_Throne",
                "V10_Light_THD_Caisson",
            } <= set(b["lights"]):
                errors.append(f"第五批辅光对照不符 {n}")
        for detail, count in [("太和殿柱网", 72), ("殿内落座", 50), ("第五批亮度", 28)]:
            with (root / "logs" / (detail + ".csv")).open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            if len(rows) != count or len({tuple(row.values()) for row in rows}) != count:
                errors.append(f"第五批明细缺行或重复 {detail}")
    for n in range(6, latest + 1):
        manifest = root / "logs" / f"机位{n}.json"
        if not manifest.exists():
            errors.append(f"缺少第 {n} 批机位")
            continue
        shots = json.loads(manifest.read_text(encoding="utf-8"))
        if n == latest and set(shots) != set(map(str, range(first, last + 1))):
            errors.append("当批机位与图号不一致")
        for key, r in shots.items():
            if (
                not r["image"].startswith(key + "_")
                or not (root / "preview" / (r["image"] + ".png")).is_file()
            ):
                errors.append("图像与机位不对应 " + key)
            if r["image"].endswith(("灰模", "辅光")):
                a = shots.get(str(int(key) - 1), {})
                if any(
                    r[k] != a.get(k)
                    for k in ("scope", "eye", "angles", "optics", "sun", "exposure", "cut")
                ):
                    errors.append("相机或曝光不匹配 " + key)
                if r["image"].endswith("灰模") != (a.get("lights") == r["lights"]):
                    errors.append("灯光对照不匹配 " + key)
        with (root / "logs" / f"亮度{n}.csv").open(encoding="utf-8-sig") as f:
            if {r["图号"] for r in csv.DictReader(f)} != set(shots):
                errors.append("亮度记录不全")
    total = 0
    for script, log, count in state["checks"]:
        if not (root / script).is_file() or script not in task:
            errors.append(f"缺少可运行的回归检查入口 {script}")
        with (root / log).open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            next(reader)
            rows = list(reader)
        if len(rows) != count or not all(row and row[-1] == "通过" for row in rows):
            errors.append(f"复测结果与交接记录不一致 {log}")
        total += len(rows)
    if staged:
        # Deliberately use the index only. Never query commit history.
        changed = (
            subprocess.check_output(
                ["git", "diff", "--cached", "--name-only", "--relative", "-z", "--", "."],
                cwd=root.parent,
            )
            .decode()
            .split(chr(0))
        )
        paths = {(root.parent / p).resolve() for p in changed if p}
        if any(p.suffix == ".blend" for p in paths):
            for required in [brief, root / "progress.json", root / "README.md"]:
                if required not in paths:
                    errors.append(f"暂存模型时还需同步交接文件 {required.name}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(
        f"模型批次 {latest} → {next_batch}，检查图 {first}–{last}，复测 {total} 项。交接入口一致。"
    )


if __name__ == "__main__":
    verify(ROOT, "--staged" in sys.argv)

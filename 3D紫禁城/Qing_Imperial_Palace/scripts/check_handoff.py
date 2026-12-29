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

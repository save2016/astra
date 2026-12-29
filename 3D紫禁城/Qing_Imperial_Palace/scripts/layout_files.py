"""Project-relative assembly catalog and byte/semantic locks. Uses only stdlib."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 40 * 1024**2
COMMON = "共享材质与构件"
CITY = ROOT / "scenes/北京城_对位.blend"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def layout(key):
    if not key.isidentifier():
        raise ValueError(key)
    config = json.loads((ROOT / "layout" / f"{key}.json").read_text(encoding="utf-8"))
    folder = ROOT / config["directory"]
    dest = ROOT / config["scene"]
    if (
        not folder.resolve().is_relative_to(ROOT / "modules")
        or not dest.resolve().is_relative_to(ROOT)
        or dest.suffix != ".blend"
        or COMMON in config["modules"]
        or any(not m or "/" in m or "\\" in m or m in (".", "..") for m in config["modules"])
    ):
        raise ValueError("无效的工程输出路径")
    return config, folder, dest


def files(key):
    config, folder, dest = layout(key)
    return [dest, *[folder / (name + ".blend") for name in [COMMON, *config["modules"]]]]


def relative(path):
    return path.relative_to(ROOT).as_posix()


def manifest(key):
    return layout(key)[1] / "manifest.json"


def load(key):
    p = manifest(key)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def check_files(key, record_edits=False):
    lock = load(key)
    _, folder, _ = layout(key)
    expected = files(key)
    if lock.get("config") != sha(ROOT / "layout" / f"{key}.json"):
        raise ValueError("分区清单已变更，请先更新总装")
    if set(lock["files"]) != {relative(p) for p in expected} or set(
        folder.glob("*.blend")
    ) != set(expected[1:]):
        raise ValueError("分区文件与清单不符")
    for path in expected:
        rec = lock["files"][relative(path)]
        if not path.is_file() or path.stat().st_size > LIMIT:
            raise ValueError(f"文件缺失或超限 {path}")
        size = path.stat().st_size
        checksum = sha(path)
        if size != rec["bytes"] or checksum != rec["sha256"]:
            if not record_edits:
                raise ValueError(
                    f"校验变化 {path}。确认手工修改后用 check_modules.py -- --record-edits 登记。"
                )
            rec.update(input="manual", bytes=size, sha256=checksum)
    return lock

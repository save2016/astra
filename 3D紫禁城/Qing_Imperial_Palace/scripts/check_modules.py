"""Verify material/collection ownership, geometry and relocation, without saving scenes."""

import argparse
import csv
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fidelity import compare, read, snapshot
from layout_files import CITY, COMMON, ROOT, check_files, files, layout, manifest, sha

from modules import library_file


def verify_paths(expected):
    linked = {}
    for lib in bpy.data.libraries:
        path = library_file(lib)
        if lib.is_missing or not lib.filepath.startswith("//") or not path.is_file():
            raise ValueError(f"链接丢失或非相对路径 {path}")
        linked[path] = lib
    if set(linked) != set(expected) or len(linked) != len(bpy.data.libraries):
        raise ValueError(f"依赖不一致 {set(linked) ^ set(expected)}")
    for seq in (
        bpy.data.meshes,
        bpy.data.collections,
        bpy.data.objects,
        bpy.data.materials,
        bpy.data.fonts,
        bpy.data.lights,
    ):
        for block in seq:
            if block.is_missing:
                raise ValueError(f"缺失数据 {block.name}")
    for font in bpy.data.fonts:
        if font.filepath == "<builtin>":
            continue
        path = Path(bpy.path.abspath(font.filepath, library=font.library)).resolve()
        if (
            not font.filepath.startswith("//")
            or not path.is_file()
            or path.parent != ROOT.parent / "models/v10/fonts"
        ):
            raise ValueError(f"字体未随包迁移 {path}")
    return linked


def verify(key, baseline, standalone, record_edits=False):
    if record_edits and baseline:
        raise ValueError("登记手改与验证拆分前基准分开运行")
    lock = check_files(key, record_edits)
    config, folder, dest = layout(key)
    entries = files(key)
    common = folder / (COMMON + ".blend")
    rows = []

    def record(name, kind, value):
        rows.append((name, kind, str(value), "通过"))

    if standalone:
        for path in entries[1:]:
            s = read(path)
            if path == common:
                verify_paths([])
                assert len(bpy.data.materials) > 0 and all(
                    m.asset_data for m in bpy.data.materials
                )
                assert all(o.asset_data and o.is_editable for o in s.objects)
                record(
                    path.name,
                    "共享材质、跨区网格",
                    (len(bpy.data.materials), len(bpy.data.meshes)),
                )
                continue
            verify_paths([common])
            assert set(s.collection.children.keys()) == set(config["modules"][path.stem])
            assert len(s.objects) and all(o.library is None and o.is_editable for o in s.objects)
            record(path.name, "独立重开，本地可编辑对象", len(s.objects))
    old = {}
    if baseline:
        old = json.loads((ROOT / "references/拆分前指纹.json").read_text(encoding="utf-8"))
        ttf = ROOT.parent / "models/v10/fonts/NotoSerifCJK-Bold.ttc"
        assert sha(ttf) == old["font"]
    for path, tag in [(dest, key)] + ([(CITY, "city")] if key == "palace" else []):
        s = read(path)
        libs = verify_paths(entries if tag == "city" else entries[1:])
        if tag == "city":
            assert [lib for lib in bpy.data.libraries if not lib.parent] == [libs[dest]]
        master = s.collection.children[config["parent"]] if config["parent"] else s.collection
        assert master.library == libs.get(dest)
        for k, names in config["modules"].items():
            lib = libs[folder / (k + ".blend")]
            for name in names:
                c = master.children[name]
                assert c.library == lib and all(o.library == lib for o in c.objects), name
                for o in c.objects:
                    if o.type == "MESH":
                        assert o.data.library in (lib, libs[common])
                    assert all(
                        not a.material or a.material.library == libs[common]
                        for a in o.material_slots
                    ), o.name
        record(path.name, "模块归属、相对链接、字体", len(libs))
        current = snapshot(s)
        if tag == key:
            if record_edits:
                lock["snapshot"] = current
            else:
                assert lock["snapshot"] == current, "模块内容与工程清单不一致"
        if baseline:
            compare(old[tag], current)
            record(path.name, "拆分前后逐集合内容及材质比对", len(current["collections"]))
        for k, v in current["counts"].items():
            record(path.name, k, v)
        for k, v in current["instances"].items():
            record(path.name, k, v)
        record(path.name, "独立网格及面数", (current["unique_meshes"], current["unique_faces"]))
        if tag == key:
            assert current["unique_meshes"] == current["distinct_meshes"]
    if record_edits:
        manifest(key).write_text(
            json.dumps(lock, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default="palace")
    parser.add_argument("--baseline", action="store_true", help="仅用于第8.5批精度等价测试")
    parser.add_argument("--standalone", action="store_true", help="逐个单独打开组件")
    parser.add_argument(
        "--record-edits", action="store_true", help="校验并明确登记已保存的手改，不改模型"
    )
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    rows = verify(
        args.site, args.baseline, args.standalone or args.record_edits, args.record_edits
    )
    if args.csv:
        with args.csv.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream, lineterminator="\n").writerows(
                [["文件", "校核", "读数", "结果"]] + rows
            )
    print("VERIFIED", args.site, len(rows), flush=True)

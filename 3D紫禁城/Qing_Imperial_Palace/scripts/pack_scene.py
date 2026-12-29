"""Export just the full-precision editable assembly, its libraries and font assets."""

import argparse
import zipfile
from pathlib import Path

from layout_files import CITY, ROOT, check_files, files, layout, manifest


def export(key, output):
    output = output.resolve()
    project = ROOT.parent
    if output.is_relative_to(project.parent) or output.suffix.lower() != ".zip":
        raise ValueError("请指定仓库外的 .zip 交付路径")
    check_files(key)
    config, folder, scene = layout(key)
    paths = files(key) + [
        manifest(key),
        ROOT / "layout" / f"{key}.json",
        project.parent / "LICENSE",
    ]
    if key == "palace":
        paths.append(CITY)
    paths.extend(f for f in (project / "models/v10/fonts").iterdir() if f.is_file())
    for script in ("modules", "fidelity", "check_modules", "layout_files", "compact_blend"):
        paths.append(ROOT / "scripts" / (script + ".py"))
    paths.append(ROOT / "references/拆分前指纹.json")
    notes = f"""请完整解压，以 Blender 4.3.2 打开 {scene.relative_to(project.parent)}。
组件位于 {folder.relative_to(project.parent)}，保留字体相对路径。
请回源模块编辑，勿直接覆盖共享网格。总装与模块均保留全精度。
本包用于浏览与分区编辑。完整复建、历史依据及所有检查脚本请使用完整项目。
在 {ROOT.relative_to(project.parent)} 运行以下命令可验证模块。
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/check_modules.py -- --site {key} --standalone
"""
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    with zipfile.ZipFile(
        output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1
    ) as archive:
        for path in paths:
            archive.write(
                path,
                path.relative_to(project.parent),
                compress_type=zipfile.ZIP_STORED
                if path.suffix == ".blend"
                else zipfile.ZIP_DEFLATED,
            )
        archive.writestr("打开说明.txt", notes)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError("交付包校验失败")
    print(config["name"], output, output.stat().st_size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default="palace")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export(args.site, args.output)

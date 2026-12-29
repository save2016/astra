"""Blender background check. Pass an optional v10 directory after --."""

from pathlib import Path
import sys

import bpy


def check_scene(path, font_path):
    status = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    if "FINISHED" not in status:
        raise RuntimeError(f"Could not load {path}")

    fonts = [font for font in bpy.data.fonts if font.filepath != "<builtin>"]
    if not fonts:
        raise ValueError(f"{path.name}: no external font found")
    for font in fonts:
        target = Path(bpy.path.abspath(font.filepath)).resolve()
        if not font.filepath.startswith("//") or target != font_path:
            raise ValueError(f"{path.name}: unexpected font path {font.filepath}")

    labels = 0
    for obj in bpy.context.scene.objects:
        if obj.type != "FONT" or not any("\u3400" <= c <= "\u9fff" for c in obj.data.body):
            continue
        if obj.data.font not in fonts:
            raise ValueError(f"{path.name}: unexpected font on {obj.name}")
        try:
            mesh = obj.to_mesh()
            if mesh is None or not len(mesh.vertices):
                raise ValueError(f"{path.name}: empty text geometry on {obj.name}")
        finally:
            obj.to_mesh_clear()
        labels += 1
    if not labels:
        raise ValueError(f"{path.name}: no Chinese labels found")
    print(f"{path.name}: {len(fonts)} font references, {labels} Chinese labels")
    return labels


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parents[1] / "models/v10"
    font_path = (root / "fonts/NotoSerifCJK-Bold.ttc").resolve(strict=True)
    scenes = sorted(root.rglob("*_refined.blend"))
    if len(scenes) != 10:
        raise ValueError(f"Expected 10 v10 scenes in {root}, found {len(scenes)}")
    total = sum(check_scene(path, font_path) for path in scenes)
    print(f"Verified {len(scenes)} scenes and {total} Chinese labels")

"""Assemble 圆明三园_结构校核.blend linking all 5 modules in modules/yuanmingyuan/ and write manifest.json."""

import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ymy_common import MOD_DIR, ROOT, clear_scene

MODULES = [
    ("地形与水系.blend",     "YMY_01_Terrain_Water"),
    ("九州与正大光明.blend", "YMY_02_Jiuzhou_Zhengda"),
    ("福海与四十景.blend",   "YMY_03_Fuhai_FortyViews"),
    ("长春园与西洋楼.blend", "YMY_04_Changchun_Xiyanglou"),
    ("绮春园与正觉寺.blend", "YMY_05_Qichun_Zhengjuesi"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def assemble():
    scene = clear_scene()
    # Set world sky & morning sun matching Forbidden City render_batch_stills.py
    world = bpy.data.worlds.new("YMY_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.604, 0.725, 0.874, 1.0)
        bg.inputs[1].default_value = 0.55
    scene.world = world

    sun_data = bpy.data.lights.new(name="MorningSun", type="SUN")
    sun_data.energy = 6.0
    sun_data.angle = 0.021
    sun_data.color = (1.0, 0.875, 0.698)
    sun_obj = bpy.data.objects.new(name="MorningSun", object_data=sun_data)
    sun_obj.rotation_euler = Vector((-0.41, 1.0, -0.59)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun_obj)

    entry_path = ROOT / "blender" / "圆明三园_结构校核.blend"
    entry_path.parent.mkdir(parents=True, exist_ok=True)

    for fname, col_name in MODULES:
        mod_path = MOD_DIR / fname
        if not mod_path.exists():
            raise FileNotFoundError(f"Missing module: {mod_path}")
        with bpy.data.libraries.load(str(mod_path), link=True, relative=True) as (data_from, data_to):
            if col_name in data_from.collections:
                data_to.collections = [col_name]
            else:
                data_to.collections = list(data_from.collections)
        for col in data_to.collections:
            if col is not None:
                scene.collection.children.link(col)

    # Ensure post-1780 additions (e.g. 远瀛观 1783) are hidden in the 1780 baseline view
    def hide_post1780(layer_col):
        if layer_col.collection.name == "1780后添建":
            layer_col.exclude = True
            layer_col.hide_viewport = True
            layer_col.collection.hide_viewport = True
            layer_col.collection.hide_render = True
        for ch in layer_col.children:
            hide_post1780(ch)
    hide_post1780(bpy.context.view_layer.layer_collection)

    bpy.ops.wm.save_as_mainfile(filepath=str(entry_path), compress=True)

    # Write manifest.json following modules/palace/manifest.json format
    files_meta = {}
    for p in [entry_path] + [MOD_DIR / m[0] for m in MODULES]:
        rel = str(p.relative_to(ROOT))
        files_meta[rel] = {
            "bytes": p.stat().st_size,
            "sha256": sha256_file(p),
        }
    manifest = {
        "name": "圆明三园",
        "baseline_year": 1780,
        "entry": "blender/圆明三园_结构校核.blend",
        "files": files_meta,
    }
    manifest_path = MOD_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ASSEMBLED {entry_path.name} ({entry_path.stat().st_size/1024:.1f} KiB) linking {len(MODULES)} modules")


if __name__ == "__main__":
    assemble()

"""Build from the two unmodified v10 inputs. Run with Blender --background."""

import argparse
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import alignment
import baohe
import courts
import garden
import defenses
import gardens
import gates
import halls
import imperial_axis
import imperial_hall
import inner_garden_details
import six_baohe_zhonghe_details
import qianqing_yangxin_garden_details
import outer_wenhua_changyin_details
import western_precincts
import ningshou
import outer_halls
import qianqing
import rear_halls
import ritual
import river
import six_courts
import taihe_terrace_details
import terrace
import yangxin
import zhonghe
from fidelity import compare, read, snapshot
from geometry import material
from layout_files import files, layout, load, manifest, relative, sha

from modules import save_as, split

SOURCE = ROOT.parent / "models/v10"
PALACE = ROOT / "blender/宫城_结构校核.blend"
CITY = ROOT / "scenes/北京城_对位.blend"
MASTER = "宫城母版"


def open_scene(folder):
    (path,) = (SOURCE / folder).glob("*_refined.blend")
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    for o in bpy.context.scene.objects:
        if o.name.startswith("Label_"):
            o.hide_render = True
    for font in bpy.data.fonts:
        if font.filepath != "<builtin>":
            font.filepath = str((SOURCE / "fonts/NotoSerifCJK-Bold.ttc").resolve())
    return bpy.context.scene


def group(parent, name):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def palace(output):
    scene = open_scene("scene")
    master = group(scene.collection, MASTER)
    for c in list(scene.collection.children):
        if c.name not in (MASTER, "Lighting", "Cameras"):
            master.children.link(c)
            scene.collection.children.unlink(c)
    material("Gate_Ashlar", (0.53, 0.49, 0.41), 0.63)
    material("Gate_Lacquer", (0.30, 0.028, 0.018), 0.43)
    material("Gate_Bronze", (0.72, 0.425, 0.116), 0.31, 0.79)
    material("River_Water", (0.026, 0.114, 0.126), 0.22)
    gates.outer(group(master, "10_城门与接墙"))
    river.waterworks(group(master, "11_金水河与石桥"))
    courts.terraces(group(master, "12_三台"))
    courts.inner(group(master, "13_内廷与门厅"))
    outer_halls.glaze()
    halls.apply(master, group)
    outer_halls.apply(master, group)
    terrace.apply(master, group)
    ritual.apply(group(master, "42_月台礼器"))
    imperial_hall.apply(master, group)
    qianqing.apply(master, group)
    yangxin.apply(master, group)
    garden.apply(master, group)
    zhonghe.apply(master, group)
    baohe.apply(master, group)
    rear_halls.apply(master, group)
    six_courts.apply(master, group)
    ningshou.apply(master, group)
    gardens.apply(master, group)
    defenses.apply(master, group)
    alignment.apply(master, group)
    taihe_terrace_details.apply(master, group)
    inner_garden_details.apply(master, group)
    six_baohe_zhonghe_details.apply(master, group)
    qianqing_yangxin_garden_details.apply(master, group)
    outer_wenhua_changyin_details.apply(master, group)
    western_precincts.apply(master, group)
    scene.render.filepath = "//../preview/" + PALACE.stem + "/"
    split(scene, "palace", output)


def city(output):
    dest = output / relative(CITY)
    palace_file = output / relative(PALACE)
    saved = None
    if dest.is_file():
        saved = snapshot(read(dest))
        if len([l for l in bpy.data.libraries if not l.parent]) != 1 or not any(
            not lib.parent and lib.filepath == "//../blender/" + PALACE.name
            for lib in bpy.data.libraries
        ):
            saved = None
    scene = city_base(palace_file)
    current = snapshot(scene)
    if saved == current:
        print("REUSE city", flush=True)
        return

    # Linking the fully populated assembly into a new file can make its nested
    # collections direct libraries. Serialize just the single parent ID first,
    # then resolve it to the actual assembly. Never replace the real palace.
    with TemporaryDirectory(dir=output) as temp:
        stub = Path(temp) / PALACE.name
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ref = bpy.data.collections.new(MASTER)
        bpy.data.libraries.write(str(stub), {ref}, fake_user=True)
        minimal = city_base(stub)
        minimal.collection.children[MASTER].library.filepath = str(palace_file)
        save_as(dest)
    check = read(dest)
    assert len([l for l in bpy.data.libraries if not l.parent]) == 1
    assert check.collection.children[MASTER].library.filepath == "//../blender/" + PALACE.name
    compare(current, snapshot(check))


def city_base(palace_file):
    scene = open_scene("surroundings/jingshan_huangcheng_beijing")
    # Retain the Beijing-only vegetation even where the source collection is shared.
    for c in list(scene.collection.children):
        if c.name.startswith(("01_", "02_", "03_", "04_", "05_", "09_", "V4_Arch", "V6_Veg")):
            scene.collection.children.unlink(c)
        if c.name.startswith(("V4_Veg", "V5_Veg")):
            for obj in list(c.objects):
                centre = obj.matrix_world @ (
                    sum((Vector(v) for v in obj.bound_box), Vector()) / 8
                )
                if abs(centre.x) < 398 and abs(centre.y) < 502:
                    c.objects.unlink(obj)
    with bpy.data.libraries.load(str(palace_file), link=True) as (src, dst):
        assert MASTER in src.collections
        dst.collections = [MASTER]
    scene.collection.children.link(dst.collections[0])
    alignment.fix_city_seams(scene)
    imperial_axis.apply_city(scene)
    bpy.context.view_layer.update()
    scene.render.filepath = "//../preview/" + CITY.stem + "/"
    return scene


def publish(key, replace, replace_manual=False):
    """Generate into a sibling folder. Only publish changed files after re-open."""
    outputs = files(key)
    if key == "palace":
        outputs.append(CITY)
    outputs.append(manifest(key))
    if not replace and any(p.exists() for p in outputs):
        raise FileExistsError("已有工程。请在工作副本内重建并显式追加 --replace-generated。")
    prior = load(key).get("files", {})
    for name, rec in prior.items():
        path = ROOT / name
        if (
            path.is_file()
            and (rec["input"] == "manual" or sha(path) != rec["sha256"])
            and not replace_manual
        ):
            raise FileExistsError(
                f"检测到手动保存 {name}，请先保护手改。如需在副本中丢弃手改从源生成，加 --replace-manual。"
            )
    config = layout(key)[0]
    if key != "palace" and "source" not in config:
        raise ValueError("独立园林清单必须指定 source")
    # Source fonts are relative to ROOT.parent; mirror exactly that depth.
    with TemporaryDirectory(prefix=".stage-", dir=ROOT.parent) as td:
        stage = Path(td)
        for original in outputs:
            target = stage / relative(original)
            target.parent.mkdir(parents=True, exist_ok=True)
            if original.is_file():
                shutil.copy2(original, target)
        if key == "palace":
            palace(stage)
            city(stage)
        else:
            source = (ROOT / config["source"]).resolve(strict=True)
            if not source.is_relative_to(SOURCE):
                raise ValueError("园林输入必须在 models/v10")
            split(read(source), key, stage)
        # Every library and assembly is fully checked before touching the target.
        changed = []
        for dest in outputs:
            generated = stage / relative(dest)
            if not dest.exists() or sha(dest) != sha(generated):
                changed.append(dest)
        for dest in changed:
            dest.parent.mkdir(parents=True, exist_ok=True)
            (stage / relative(dest)).replace(dest)
        print("PUBLISHED", key, [relative(p) for p in changed], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", default="palace")
    parser.add_argument("--replace-generated", action="store_true")
    parser.add_argument("--replace-manual", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    publish(args.site, args.replace_generated, args.replace_manual)

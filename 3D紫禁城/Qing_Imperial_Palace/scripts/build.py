"""Build from the two unmodified v10 inputs. Run with Blender --background."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import courts
import garden
import gates
import halls
import imperial_hall
import outer_halls
import qianqing
import ritual
import river
import terrace
import yangxin
from geometry import material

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


def save(scene, dest):
    dest.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.data.use_autopack = False
    # Change Blender's base file before converting font and library paths.
    # Otherwise Blender may resolve them against v10 while evaluating the save.
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
    for f in bpy.data.fonts:
        if f.filepath != "<builtin>" and not f.library:
            f.filepath = bpy.path.relpath(f.filepath, start=str(dest.parent))
    scene.render.filepath = "//../preview/" + dest.stem + "/"
    for lib in bpy.data.libraries:
        lib.filepath = bpy.path.relpath(bpy.path.abspath(lib.filepath), start=str(dest.parent))
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)


def group(parent, name):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def palace():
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
    save(scene, PALACE)


def city():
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
    with bpy.data.libraries.load(str(PALACE), link=True) as (src, dst):
        assert MASTER in src.collections
        dst.collections = [MASTER]
    scene.collection.children.link(dst.collections[0])
    save(scene, CITY)


if __name__ == "__main__":
    if (PALACE.exists() or CITY.exists()) and "--replace-generated" not in sys.argv:
        raise FileExistsError("保留已生成工程。另建工作目录或显式指定 --replace-generated。")
    palace()
    city()

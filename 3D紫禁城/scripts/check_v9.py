"""Read-only audit. Run from 3D紫禁城 with Blender 4.3 in background mode."""

from array import array
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryFile
from zipfile import ZipFile

import bpy


PROJECT = Path(__file__).resolve().parents[1]
MODELS = PROJECT / "models" / "v9"
ARCHIVES = PROJECT / "archives" / "v9"
ZIP_SHA256 = "9189cd1ab75bdc887d6b002d64008757c3edef9c3730322c12f222e953790c17"


def verify_delivery():
    """Rejoin parts in a temporary file and compare every ZIP entry with disk."""
    with TemporaryFile() as joined:
        digest = sha256()
        for number in range(4):
            part = ARCHIVES / f"qing_refined_delivery_v9.zip.part{number:02d}"
            with part.open("rb") as source:
                while chunk := source.read(1024 * 1024):
                    joined.write(chunk)
                    digest.update(chunk)
        if digest.hexdigest() != ZIP_SHA256:
            raise ValueError("v9 archive hash mismatch")
        with ZipFile(joined) as archive:
            for name in archive.namelist():
                if archive.read(name) != (MODELS / name).read_bytes():
                    raise ValueError(f"File differs from v9 archive: {name}")
            return sorted(MODELS / n for n in archive.namelist() if n.endswith(".blend"))


def values(collection, prop, width=1, kind="i"):
    data = array(kind, [0]) * (len(collection) * width)
    collection.foreach_get(prop, data)
    return data


def same_geometry(a, b):
    """Screen for overlap, without assuming either object can safely be deleted."""
    x, y = a.data, b.data
    return (
        [tuple(row) for row in a.matrix_world] == [tuple(row) for row in b.matrix_world]
        and [slot.material for slot in a.material_slots] == [slot.material for slot in b.material_slots]
        and values(x.vertices, "co", 3, "f") == values(y.vertices, "co", 3, "f")
        and values(x.loops, "vertex_index") == values(y.loops, "vertex_index")
        and values(x.polygons, "loop_start") == values(y.polygons, "loop_start")
        and values(x.polygons, "material_index") == values(y.polygons, "material_index")
    )


def inspect_scene(path):
    result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    if "FINISHED" not in result:
        raise RuntimeError(f"Cannot open {path}")
    scene = bpy.context.scene
    objects = scene.objects
    cameras = {obj.name for obj in objects if obj.type == "CAMERA"}
    stills = {p.stem for p in (path.parent / "stills_refined").glob("*.png")}
    if cameras != stills:
        raise ValueError(f"{path.name}: unmatched cameras or PNGs: {cameras ^ stills}")
    missing = [p for p in bpy.utils.blend_paths(absolute=True, packed=False)
               if p and not Path(p).exists()]
    copies = [obj for obj in objects if obj.type == "MESH"
              and obj.name.startswith("V4_Arch_") and obj.name.endswith(".001")
              and obj.name[:-4] in objects]
    different = [obj.name for obj in copies if not same_geometry(obj, objects[obj.name[:-4]])]
    faces = sum(len(obj.data.polygons) for obj in objects if obj.type == "MESH")
    print(f"{path.stem}: objects={len(objects)}, faces={faces}, cameras={len(cameras)}, "
          f"matching_pairs={len(copies)-len(different)}/{len(copies)}, "
          f"different={different}, missing={missing}", flush=True)
    return missing


if __name__ == "__main__":
    scenes = verify_delivery()
    print(f"v9 delivery verified: {len(scenes)} scenes")
    missing_paths = set()
    for scene_path in scenes:
        missing_paths.update(inspect_scene(scene_path))
    if missing_paths:
        raise FileNotFoundError(f"External resources not found: {sorted(missing_paths)}")

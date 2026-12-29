"""Split static Blender assemblies by top-level collections, with lossless mesh reuse.

Input is an unsplit local scene. Assets stay editable in their source modules.
"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from compact_blend import compact
from fidelity import compare, digest, mesh_key, read, shader, snapshot
from layout_files import COMMON, LIMIT, ROOT, layout, load, relative, sha


def groups(scene, config):
    root = (
        scene.collection if not config["parent"] else scene.collection.children[config["parent"]]
    )
    table = {k: c for k, c in root.children.items()}
    names = config["local"] + [name for group in config["modules"].values() for name in group]
    if len(names) != len(set(names)) or set(names) != set(table):
        raise ValueError(f"集合重复或未归类 {set(names) ^ set(table)}")
    if root.objects or any(c.children for c in table.values()):
        raise ValueError("只允许无嵌套的分区集合")
    return root, table


def packed(path):
    compact(path)
    if path.stat().st_size > LIMIT:
        raise ValueError(f"单个模块超过 40 MiB，请继续细分 {path}")


def common_library(path, raw, mat_names, shared_names):
    """Editable library: linkable original materials and separate sample objects."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = path.stem
    scene.unit_settings.system = "METRIC"
    with bpy.data.libraries.load(str(raw), link=False) as (_src, dst):
        dst.materials = sorted(mat_names)
        dst.meshes = sorted(shared_names)
    for mat in dst.materials:
        mat.use_fake_user = True
        mat.asset_mark()
    for i, mesh in enumerate(dst.meshes):
        obj = bpy.data.objects.new("构件·" + mesh.name, mesh)
        scene.collection.objects.link(obj)
        obj.location = (i * 7, 0, 0)
        obj.asset_mark()
    save_as(path)


def link(path, attr, names, external=True):
    if not names:
        return []
    with bpy.data.libraries.load(str(path), link=external, relative=False) as (src, dst):
        if not set(names) <= set(getattr(src, attr)):
            raise ValueError(f"库缺少 {attr}: {path}")
        setattr(dst, attr, list(names))
    items = getattr(dst, attr)
    if any(not x or x.is_missing for x in items):
        raise ValueError(f"链接失败 {path}")
    return items


def split(scene, key, output=ROOT):
    config, folder, dest = layout(key)
    folder = output / relative(folder)
    dest = output / relative(dest)
    folder.mkdir(parents=True, exist_ok=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if bpy.data.libraries:
        raise ValueError("请从未拆分的源场景生成，不能递归拆分链接库")
    root, table = groups(scene, config)
    owner = {name: k for k, names in config["modules"].items() for name in names}
    source = {o: owner.get(name) for name, c in table.items() for o in c.objects}
    if len(source) != sum(len(c.objects) for c in table.values()):
        raise ValueError("跨区重复对象需要先归属到唯一集合")
    for o, module in source.items():
        if o.parent and source.get(o.parent) != module:
            raise ValueError(f"父子跨区 {o.name}")
        if o.modifiers or o.constraints or o.animation_data or o.instance_collection:
            raise ValueError(f"需要独立处理动态或跨对象引用 {o.name}")
    bpy.context.view_layer.update()
    before = snapshot(scene)
    meshes = {}
    ownership = {}
    mats = set()
    for o, module in source.items():
        for slot in o.material_slots:
            if slot.material:
                mats.add(slot.material)
        if o.type != "MESH":
            continue
        m = o.data
        if m.shape_keys or m.has_custom_normals or m.animation_data or o.vertex_groups:
            raise ValueError(f"不合并包含形变、特殊法线或顶点组的网格 {m.name}")
        if m not in meshes:
            meshes[m] = mesh_key(m)
        token = meshes[m]
        ownership.setdefault(token, set()).add(module)
    canonical = {}
    for m in sorted(meshes, key=lambda m: m.name):
        canonical.setdefault(meshes[m], m)
    for o in source:
        if o.type == "MESH":
            rep = canonical[meshes[o.data]]
            if o.data != rep:
                o.data = rep
    shared = [v for k, v in canonical.items() if len(ownership[k]) > 1]
    print(
        "MESH",
        key,
        len(meshes),
        len(canonical),
        "SHARED",
        len(shared),
        "MATS",
        len(mats),
        flush=True,
    )
    common = folder / (COMMON + ".blend")
    # Connect every occurrence of a shared shader to a single library ID.
    mats = sorted(mats, key=lambda m: m.name)
    shared_names = {m.name for m in shared}
    mat_names = {m.name for m in mats}

    # A .blend includes process-local addresses. Compare scene content rather
    # than rewriting every binary on every invocation of the generator.
    def rel(p):
        return p.relative_to(output).as_posix()

    old = load(key).get("files", {})
    inputs = {
        common: digest(
            [
                "asset-library-v1",
                [(m.name, shader(m)) for m in mats],
                sorted((m.name, meshes[m]) for m in shared),
            ]
        )
    }
    prefix = "/" + config["parent"] + "/" if config["parent"] else "/"
    local = dict(before)
    local["collections"] = dict(before["collections"])
    for item in (
        "unique_meshes",
        "unique_faces",
        "distinct_meshes",
        "counts",
        "instances",
        "material_count",
        "materials",
    ):
        local.pop(item)
    links = {}
    for o, module in source.items():
        if o.type == "MESH" and o.data.name in shared_names:
            links.setdefault(module, []).append((o.name, o.data.name))
    for module, names in config["modules"].items():
        inputs[folder / (module + ".blend")] = digest(
            [
                [(n, local["collections"].pop(prefix + n)) for n in names],
                sorted(links.get(module, [])),
            ]
        )
    inputs[dest] = digest(
        ["relative-v2", config, local, list(table), sorted(links.get(None, []))]
    )

    def unchanged(path):
        record = old.get(rel(path), {})
        return (
            record.get("input") == inputs[path]
            and path.is_file()
            and record.get("sha256") == sha(path)
        )

    rebuild = {f for f in inputs if not unchanged(f)}
    if not rebuild:
        compare(before, snapshot(read(dest)))
        print("REUSE", key, len(inputs), flush=True)
        return
    # Assign an absolute source before changing directories, including v10 fonts.
    for f in bpy.data.fonts:
        if f.filepath != "<builtin>":
            f.filepath = str(
                (ROOT.parent / "models/v10/fonts" / Path(f.filepath).name).resolve(strict=True)
            )
    bpy.data.use_autopack = False
    with TemporaryDirectory(dir=folder) as work:
        raw = Path(work) / "local.blend"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(raw), compress=False, relative_remap=True)
        if common in rebuild:
            common_library(common, raw, mat_names, shared_names)
        for module, names in config["modules"].items():
            path = folder / (module + ".blend")
            if path not in rebuild:
                continue
            bpy.ops.wm.read_factory_settings(use_empty=True)
            unit = bpy.context.scene
            unit.name = module
            unit.unit_settings.system = "METRIC"
            for c in link(raw, "collections", names, False):
                unit.collection.children.link(c)
            bind(common, mat_names, shared_names)
            save_as(path)
            print("MODULE", module, path.stat().st_size, flush=True)
        scene = read(raw)
        root, table = groups(scene, config)
        remove = [table[k] for k in owner]
        bpy.data.batch_remove(ids=[o for c in remove for o in c.objects] + remove)
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        bind(common, mat_names, shared_names)
        for module, names in config["modules"].items():
            linked = link(folder / (module + ".blend"), "collections", names)
            table.update(zip(names, linked, strict=True))
        for c in list(root.children):
            root.children.unlink(c)
        for c in table.values():
            root.children.link(c)
        bpy.context.view_layer.update()
        if dest in rebuild:
            save_as(dest)
    after = snapshot(read(dest))
    compare(before, after)
    records = {
        rel(f): {"input": token, "bytes": f.stat().st_size, "sha256": sha(f)}
        for f, token in inputs.items()
    }
    lock = {"config": sha(ROOT / "layout" / f"{key}.json"), "files": records, "snapshot": after}
    (folder / "manifest.json").write_text(
        json.dumps(lock, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    print("LOSSLESS", key, before["unique_meshes"], after["unique_meshes"], flush=True)
    return after


def bind(common, materials, meshes):
    for names, kind in [(materials, "materials"), (meshes, "meshes")]:
        local = [
            o for o in getattr(bpy.data, kind) if not o.library and o.name in names and o.users
        ]
        linked = link(common, kind, [m.name for m in local])
        for m, new in zip(local, linked, strict=True):
            m.user_remap(new)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def save_as(dest):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.data.use_autopack = False
    fonts = [f for f in bpy.data.fonts if not f.library and f.filepath != "<builtin>"]
    for f in fonts:
        f.filepath = str(
            (ROOT.parent / "models/v10/fonts" / Path(f.filepath).name).resolve(strict=True)
        )
    if fonts:
        # Establish the actual base path before converting paths used by the text engine.
        bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=False, relative_remap=True)
        for f in fonts:
            f.filepath = bpy.path.relpath(bpy.path.abspath(f.filepath), start=str(dest.parent))
    for lib in bpy.data.libraries:
        if lib.parent is None or not lib.filepath.startswith("//"):
            lib.filepath = bpy.path.relpath(
                bpy.path.abspath(lib.filepath), start=str(dest.parent)
            )
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)
    packed(dest)


def library_file(lib):
    """Resolve a linked ID against its owning .blend, including shared grandchildren.

    In Blender 4.3 an indirectly linked library can be reached both through the
    assembly and through a module. Its path can come from the former even when
    Blender retains the latter as parent. Verify the on-disk owner chain; never
    search arbitrary directories by basename.
    """
    if lib.is_missing or not lib.filepath.startswith("//"):
        raise ValueError(f"无效或绝对路径 {lib.filepath}")
    if lib.parent is None:
        return Path(bpy.path.abspath(lib.filepath)).resolve()
    owner = lib.parent
    path = (library_file(owner).parent / lib.filepath[2:]).resolve()
    if path.is_file() or owner.parent is None or path.name != COMMON + ".blend":
        return path
    return (library_file(owner.parent).parent / lib.filepath[2:]).resolve()

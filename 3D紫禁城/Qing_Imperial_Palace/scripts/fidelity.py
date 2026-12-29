"""Lossless inventory of Blender 4.3 static meshes, transforms, optics and surface graphs."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import bpy
import numpy as np


def plain(v):
    if isinstance(v, (str, int, float, bool, type(None))):
        return v
    if isinstance(v, bpy.types.ID):
        return v.name
    if hasattr(v, "to_dict"):
        return plain(v.to_dict())
    if isinstance(v, dict):
        return {k: plain(v[k]) for k in sorted(v)}
    if isinstance(v, set):
        return sorted(v)
    return [plain(i) for i in v]


def digest(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def props(obj, keys):
    return {k: plain(getattr(obj, k)) for k in keys.split() if hasattr(obj, k)}


def public_values(obj):
    # Numeric and enum RNA settings including mapping/noise modes.
    return {
        p.identifier: plain(getattr(obj, p.identifier))
        for p in obj.bl_rna.properties
        if p.type in ("INT", "BOOLEAN", "ENUM", "STRING", "FLOAT")
        and not p.is_readonly
        and p.identifier
        not in {"select", "show_options", "show_preview", "show_texture", "show_expanded"}
    }


def shader(mat):
    if mat is None:
        return None
    info = props(
        mat,
        "name diffuse_color roughness metallic use_nodes use_backface_culling surface_render_method",
    )
    tree = mat.node_tree
    if tree:

        def node(n):
            values = public_values(n)
            values["type"] = n.bl_idname
            for k in ("inputs", "outputs"):
                values[k] = [
                    (a.identifier, plain(getattr(a, "default_value", None)))
                    for a in getattr(n, k)
                ]
            if hasattr(n, "color_ramp"):
                values["ramp"] = [
                    public_values(n.color_ramp),
                    [public_values(e) for e in n.color_ramp.elements],
                ]
            if hasattr(n, "image"):
                values["image"] = plain(n.image)
            if hasattr(n, "node_tree"):
                values["group"] = plain(n.node_tree)
            return values

        info["nodes"] = {n.name: node(n) for n in tree.nodes}
        info["links"] = sorted(
            (l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier)
            for l in tree.links
        )
    return digest(info)


def mesh_key(m):
    # No coordinate quantisation. Blender stores floats as binary32.
    h = hashlib.sha256()
    for a in sorted(m.attributes, key=lambda a: a.name):
        fmt = {
            "FLOAT_VECTOR": ("vector", "f4", 3),
            "FLOAT2": ("vector", "f4", 2),
            "FLOAT": ("value", "f4", 1),
            "INT": ("value", "i4", 1),
            "BOOLEAN": ("value", "?", 1),
            "INT32_2D": ("value", "i4", 2),
            "FLOAT_COLOR": ("color", "f4", 4),
            "BYTE_COLOR": ("color_srgb", "f4", 4),
        }
        key, dtype, width = fmt[a.data_type]
        h.update(repr((a.name, a.domain, a.data_type, len(a.data))).encode())
        data = np.empty(len(a.data) * width, dtype=dtype)
        a.data.foreach_get(key, data)
        h.update(data)
    indices = np.empty(len(m.polygons), dtype="i4")
    m.polygons.foreach_get("loop_start", indices)
    h.update(indices)
    h.update(
        digest(
            [
                plain(m.materials),
                plain(dict(m.items())),
                props(m, "use_auto_texspace texspace_location texspace_size has_custom_normals"),
            ]
        ).encode()
    )
    return h.hexdigest()


def content(obj, meshes, materials):
    d = props(
        obj,
        "name type parent parent_type matrix_world matrix_parent_inverse rotation_mode hide_render hide_viewport hide_select visible_camera visible_diffuse visible_glossy visible_transmission visible_volume_scatter visible_shadow color pass_index display_type",
    )
    d["custom"] = plain(dict(obj.items()))
    data = obj.data
    d["slots"] = [(m.link, plain(m.material)) for m in obj.material_slots]
    for m in obj.material_slots:
        if m.material and m.material not in materials:
            materials[m.material] = shader(m.material)
    if obj.type == "MESH":
        if data not in meshes:
            meshes[data] = mesh_key(data)
        d["geometry"] = meshes[data]
    elif obj.type == "FONT":
        d["text"] = props(
            data,
            "body size align_x align_y extrude bevel_depth bevel_resolution resolution_u space_character space_word space_line shear offset_x offset_y fill_mode font font_bold font_italic font_bold_italic",
        )
    elif obj.type == "CAMERA":
        d["optics"] = props(
            data,
            "type lens ortho_scale sensor_fit sensor_width sensor_height shift_x shift_y clip_start clip_end",
        )
        d["dof"] = public_values(data.dof)
    elif obj.type == "LIGHT":
        d["light"] = public_values(data)
    elif obj.type != "EMPTY":
        raise ValueError(f"请先为 {obj.name} 的类型 {obj.type} 补充完整性检查")
    return digest(d)


def snapshot(scene):
    meshes = {}
    materials = {}
    by_name = {}
    counts = Counter()
    fingerprints = {}

    def visit(c, path):
        children = []
        for o in c.objects:
            if o not in by_name:
                by_name[o] = content(o, meshes, materials)
                counts[o.type] += 1
            children.append((o.name, by_name[o]))
        fingerprints[path] = digest(
            [sorted(children), props(c, "hide_render hide_viewport hide_select instance_offset")]
        )
        for group in c.children:
            visit(group, path + "/" + group.name)

    visit(scene.collection, "")
    assert len(by_name) == len(scene.objects)
    totals = {
        kind: sum(len(getattr(o.data, kind)) for o in by_name if o.type == "MESH")
        for kind in ("vertices", "edges", "polygons", "loops")
    }
    return {
        "collections": fingerprints,
        "counts": dict(counts),
        "instances": totals,
        "materials": digest(sorted(materials.values())),
        "material_count": len(materials),
        "active_camera": plain(scene.camera),
        "world": shader(scene.world),
        "render": props(
            scene.render, "engine resolution_percentage resolution_x resolution_y fps fps_base"
        ),
        "color": props(scene.view_settings, "view_transform look exposure gamma"),
        "unique_meshes": len(meshes),
        "unique_faces": sum(len(m.polygons) for m in meshes),
        "distinct_meshes": len(set(meshes.values())),
    }


def compare(old, new):
    keys = set(old) | set(new)
    differences = [
        k for k in sorted(keys - {"unique_meshes", "unique_faces"}) if old.get(k) != new.get(k)
    ]
    if differences:
        changed = [
            k
            for k in set(old["collections"]) | set(new["collections"])
            if old["collections"].get(k) != new["collections"].get(k)
        ]
        raise ValueError(f"场景不一致 {differences}，变化集合 {changed}")
    if new["unique_meshes"] > old["unique_meshes"] or new["unique_faces"] > old["unique_faces"]:
        raise ValueError("重复网格数量增加")


def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()), load_ui=False, use_scripts=False)
    return bpy.context.scene

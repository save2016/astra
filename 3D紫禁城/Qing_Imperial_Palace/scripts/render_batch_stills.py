"""Reusable EEVEE Next 960x612 still renderer for Batches 25-32 with check_handoff.py-compliant manifests."""

import csv
import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "preview"


def render_shots(batch_num, shots_spec, *, exposure=-0.35, samples=3):
    """shots_spec: list of (idx, title, blend_path, eye, aim, lens_mm, is_gray, scope_label)"""
    current_blend = None
    manifest = {}
    bright_rows = []
    gray_mat = None
    cam_obj = None
    cam_data = None
    sun_dir = (-0.41, 1.0, -0.59)

    for idx, title, blend_path, eye, aim, lens, is_gray, scope_label in shots_spec:
        if current_blend != str(blend_path):
            bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)
            current_blend = str(blend_path)
            s = bpy.context.scene
            s.render.engine = "BLENDER_EEVEE_NEXT"
            s.eevee.taa_render_samples = samples
            s.eevee.shadow_resolution_scale = 0.23
            s.render.resolution_x = 960
            s.render.resolution_y = 612
            s.render.resolution_percentage = 100
            s.render.image_settings.file_format = "PNG"
            s.view_settings.exposure = exposure
            if s.world and s.world.use_nodes and "Background" in s.world.node_tree.nodes:
                bg = s.world.node_tree.nodes["Background"]
                for link in list(bg.inputs[0].links):
                    s.world.node_tree.links.remove(link)
                bg.inputs[0].default_value = (0.604, 0.725, 0.874, 1.0)
                bg.inputs[1].default_value = 0.48
            sun = s.objects.get("MorningSun")
            if sun:
                sun.data.energy = 6.0
                sun.data.angle = 0.021
                sun.data.color = (1.0, 0.875, 0.698)
                sun.rotation_euler = Vector(sun_dir).to_track_quat("-Z", "Y").to_euler()
            gray_mat = bpy.data.materials.new(f"Batch{batch_num}_Gray")
            gray_mat.use_nodes = True
            bsdf = gray_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.58, 0.58, 0.58, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.75
            cam_data = bpy.data.cameras.new(f"Batch{batch_num}_Cam")
            cam_obj = bpy.data.objects.new(f"Batch{batch_num}_Cam", cam_data)
            s.collection.objects.link(cam_obj)
            s.camera = cam_obj
            cam_data.clip_start = 2.0 if (Vector(eye) - Vector(aim)).length > 300.0 else 0.1
            cam_data.clip_end = 5000.0

        s = bpy.context.scene
        cam_obj.location = Vector(eye)
        rot = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        cam_obj.rotation_euler = rot
        cam_data.lens = lens
        s.view_layers[0].material_override = gray_mat if is_gray else None

        fname = f"{idx}_{title}"
        out_path = PREVIEW / f"{fname}.png"
        s.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)

        img = bpy.data.images.load(str(out_path), check_existing=False)
        px = list(img.pixels)
        n = len(px) // 4
        luma = sum(0.2126 * px[i*4] + 0.7152 * px[i*4+1] + 0.0722 * px[i*4+2] for i in range(0, n, 16)) / max(1, (n + 15) // 16)
        bpy.data.images.remove(img)
        bright_rows.append([str(idx), fname, round(luma, 4)])
        manifest[str(idx)] = {
            "image": fname,
            "scope": scope_label,
            "eye": list(eye),
            "angles": [round(rot.x, 4), round(rot.y, 4), round(rot.z, 4)],
            "optics": f"{lens}mm",
            "sun": list(sun_dir),
            "exposure": exposure,
            "cut": None,
            "lights": ["MorningSun"],
        }
        print(f"Rendered {fname}.png (luma={luma:.4f})", flush=True)

    (ROOT / f"logs/机位{batch_num}.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (ROOT / f"logs/亮度{batch_num}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["图号", "文件名", "平均亮度"])
        w.writerows(bright_rows)
    return manifest

"""Batch 18: Final assembly & full-repository delivery verification."""

import csv
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PALACE = ROOT / "blender/宫城_结构校核.blend"
CITY = ROOT / "scenes/北京城_对位.blend"
MANIFEST = json.loads((ROOT / "modules/palace/manifest.json").read_text(encoding="utf-8"))
MAX_BYTES = 40 * 1024 * 1024

log = []
asset_rows = []


def check(scope, item, actual, passed):
    log.append([scope, item, str(actual), "通过" if passed else "失败"])
    if not passed:
        print(f"FAIL [{scope}] {item}: {actual}", flush=True)


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts), max(p.x for p in pts),
        min(p.y for p in pts), max(p.y for p in pts),
        min(p.z for p in pts), max(p.z for p in pts),
    )


# 1. Verify all 28 manifest files + Beijing city file: existence, <=40 MiB, SHA-256 integrity
total_bytes = 0
for rel_path, rec in sorted(MANIFEST["files"].items()):
    p = ROOT / rel_path
    exists = p.is_file()
    size = p.stat().st_size if exists else 0
    total_bytes += size
    mib = round(size / (1024 * 1024), 2)
    digest_ok = exists and (sha256_file(p) == rec["sha256"])
    size_ok = exists and (size <= MAX_BYTES)
    check("全库文件", f"清单校验_{p.name}", f"{mib}MiB", digest_ok and size_ok)
    asset_rows.append([rel_path, mib, "通过" if digest_ok else "失败", "通过" if size_ok else "失败"])

city_size = CITY.stat().st_size
city_mib = round(city_size / (1024 * 1024), 2)
city_sha = sha256_file(CITY) if CITY.is_file() else ""
pub_path = ROOT / "logs/发布摘要.json"
pub_sha = json.loads(pub_path.read_text(encoding="utf-8")).get("scenes/北京城_对位.blend", {}).get("sha256", "") if pub_path.is_file() else ""
city_digest_ok = bool(city_sha and pub_sha and city_sha == pub_sha)
check("全库文件", "北京城_对位.blend存在且<=40MiB与SHA-256一致", f"{city_mib}MiB/{city_sha[:12]}", CITY.is_file() and city_size <= MAX_BYTES and city_digest_ok)
asset_rows.append(["scenes/北京城_对位.blend", city_mib, "通过" if city_digest_ok else "失败", "通过" if city_size <= MAX_BYTES else "失败"])

# 2. Verify font & license files
font_file = ROOT.parent / "models/v10/fonts/NotoSerifCJK-Bold.ttc"
check("依赖资产", "思源宋体字体文件存在", font_file.name, font_file.is_file() and font_file.stat().st_size > 1_000_000)
ofl_files = list((ROOT.parent / "models/v10/fonts").glob("*OFL*")) + list((ROOT.parent / "models/v10/fonts").glob("*LICENSE*"))
check("依赖资产", "字体许可文件存在", len(ofl_files), len(ofl_files) >= 1)

# 3. Verify both master scenes: relative library links, fonts, cameras, material slots, zero broken refs
for tag, blend_path in [("宫城", PALACE), ("北京城", CITY)]:
    bpy.ops.wm.open_mainfile(filepath=str(blend_path), load_ui=False, use_scripts=False)
    libs = list(bpy.data.libraries)
    rel_ok = all(l.filepath.startswith("//") for l in libs)
    check(tag, "全部外部库为相对路径", len(libs), len(libs) >= 1 and rel_ok)

    # Check fonts resolve
    bad_fonts = []
    for fnt in bpy.data.fonts:
        if fnt.filepath != "<builtin>":
            resolved = Path(bpy.path.abspath(fnt.filepath))
            if not resolved.is_file():
                bad_fonts.append(fnt.filepath)
    check(tag, "中文字体引用全部有效", len(bad_fonts), len(bad_fonts) == 0)

    # Check visible meshes have valid data and no empty material slots (None)
    vis_meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_viewport and not o.hide_render]
    none_slots = sum(1 for o in vis_meshes for s in o.material_slots if s.material is None)
    check(tag, "可见网格数量与材质槽完整", (len(vis_meshes), none_slots), len(vis_meshes) > 5000 and none_slots == 0)

    # Check cameras have sane clipping planes
    cams = [o for o in bpy.context.scene.objects if o.type == "CAMERA"]
    bad_cams = [c.name for c in cams if c.data.clip_start <= 0.0 or c.data.clip_start > 10.0 or c.data.clip_end < 500.0 or c.data.clip_end <= c.data.clip_start * 100]
    check(tag, "既有相机裁切面合规", (len(cams), len(bad_cams)), len(cams) >= 4 and len(bad_cams) == 0)

    # Check no stray backup files in blend folder
    backups = list(blend_path.parent.glob("*.blend[0-9]*"))
    check(tag, "目录无自动备份残留", len(backups), len(backups) == 0)

# 4. Write logs/全库资产终验台账18.csv, logs/接触点18.csv, logs/专项18.csv
with (ROOT / "logs/全库资产终验台账18.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["相对路径", "体积MiB", "哈希校核", "40MiB上限"])
    w.writerows(asset_rows)

bpy.ops.wm.open_mainfile(filepath=str(PALACE), load_ui=False, use_scripts=False)
contact_rows = []
for obj_name, typ, base_name, z_ref in [
    ("午门城台与券洞", "城门", "宫城地坪与金水河岸", 0.0),
    ("神武门城台与券洞", "城门", "宫城地坪与金水河岸", 0.0),
    ("角楼_NW", "角楼", "角楼墩台_NW", 11.0),
    ("角楼_NE", "角楼", "角楼墩台_NE", 11.0),
    ("角楼_SW", "角楼", "角楼墩台_SW", 11.0),
    ("角楼_SE", "角楼", "角楼墩台_SE", 11.0),
]:
    b = bbox_world(bpy.data.objects[obj_name])
    contact_rows.append([obj_name, typ, base_name, round((b[0]+b[1])/2, 3), round((b[2]+b[3])/2, 3), z_ref, round(b[4], 5), z_ref])

with (ROOT / "logs/接触点18.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["构件", "类型", "承体", "X", "Y", "基准Z", "物件Z", "接触Z"])
    w.writerows(contact_rows)

with (ROOT / "logs/专项18.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["范围", "检查项", "实测值", "结果"])
    w.writerows(log)

failed = sum(1 for r in log if r[3] != "通过")
print(f"Batch 18 Final Delivery Checks: {len(log)}, Failed: {failed}, Total Managed Size: {round((total_bytes+city_size)/(1024*1024), 2)} MiB")
assert failed == 0, f"{failed} checks failed"

import os, zipfile, hashlib

ROOT = "/workspace/Qing_Imperial_Palace"
ZIP_PATH = os.path.join(ROOT, "delivery_refined/qing_refined_delivery_v5.zip")
PARTS_DIR = os.path.join(ROOT, "delivery_refined/parts_v5")
os.makedirs(PARTS_DIR, exist_ok=True)
for f in os.listdir(PARTS_DIR):
    os.remove(os.path.join(PARTS_DIR, f))

targets = [
    "gardens/beihai_xiyuan/beihai_xiyuan_refined.blend",
    "gardens/beihai_xiyuan/stills_refined",
    "gardens/changchunyuan/changchunyuan_refined.blend",
    "gardens/changchunyuan/stills_refined",
    "gardens/jingmingyuan_yuquanshan/jingmingyuan_yuquanshan_refined.blend",
    "gardens/jingmingyuan_yuquanshan/stills_refined",
    "gardens/jingyiyuan_xiangshan/jingyiyuan_xiangshan_refined.blend",
    "gardens/jingyiyuan_xiangshan/stills_refined",
    "gardens/qingyiyuan/qingyiyuan_refined.blend",
    "gardens/qingyiyuan/stills_refined",
    "gardens/yuanmingyuan/yuanmingyuan_refined.blend",
    "gardens/yuanmingyuan/stills_refined",
    "scene/forbidden_city_with_gardens_refined.blend",
    "scene/stills_refined",
    "surroundings/chengde_bishushanzhuang/chengde_bishushanzhuang_refined.blend",
    "surroundings/chengde_bishushanzhuang/stills_refined",
    "surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend",
    "surroundings/jingshan_huangcheng_beijing/stills_refined",
    "surroundings/nanyuan/nanyuan_refined.blend",
    "surroundings/nanyuan/stills_refined",
    "refine/v5/comparisons",
]

count = 0
with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for rel in targets:
        full = os.path.join(ROOT, rel)
        if os.path.isfile(full):
            zf.write(full, rel)
            count += 1
        elif os.path.isdir(full):
            for dp, _, fns in os.walk(full):
                for fn in sorted(fns):
                    fp = os.path.join(dp, fn)
                    arc = os.path.relpath(fp, ROOT)
                    zf.write(fp, arc)
                    count += 1

# Verify zip integrity
with zipfile.ZipFile(ZIP_PATH, "r") as zf:
    bad = zf.testzip()
    if bad is not None:
        raise RuntimeError(f"Corrupt entry in zip: {bad}")
print(f"ZIP_OK: {ZIP_PATH} ({count} files, {os.path.getsize(ZIP_PATH)} bytes)")

# Split into < 25 MB parts (24 * 1024 * 1024 bytes)
CHUNK = 24 * 1024 * 1024
part_paths = []
h_zip = hashlib.md5()
with open(ZIP_PATH, "rb") as f:
    idx = 1
    while True:
        buf = f.read(CHUNK)
        if not buf:
            break
        h_zip.update(buf)
        pp = os.path.join(PARTS_DIR, f"qing_refined_delivery_v5.zip.part{idx:02d}")
        with open(pp, "wb") as pf:
            pf.write(buf)
        part_paths.append(pp)
        idx += 1

# Verify concatenated parts MD5 == zip MD5
h_cat = hashlib.md5()
for pp in part_paths:
    with open(pp, "rb") as pf:
        h_cat.update(pf.read())

zip_md5 = h_zip.hexdigest()
cat_md5 = h_cat.hexdigest()
assert zip_md5 == cat_md5, f"MD5 mismatch: {zip_md5} != {cat_md5}"
print(f"ZIP_MD5={zip_md5}")
print(f"CAT_MD5={cat_md5}")
print("PARTS_MATCH: OK")
for pp in part_paths:
    sz = os.path.getsize(pp)
    print(f"PART: {pp} | {sz} bytes ({sz / (1024*1024):.2f} MB)")

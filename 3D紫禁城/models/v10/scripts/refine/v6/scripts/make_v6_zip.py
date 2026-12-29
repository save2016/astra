
import os, sys, zipfile
pkg_dir, out_zip = sys.argv[1], sys.argv[2]
count = 0
with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root, dirs, files in os.walk(pkg_dir):
        dirs.sort()
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, pkg_dir)
            zf.write(full, rel)
            count += 1
print(f"Zipped {count} files -> {out_zip}")

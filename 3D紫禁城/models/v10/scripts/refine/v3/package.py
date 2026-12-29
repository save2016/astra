from pathlib import Path
import zipfile,shutil,hashlib,json

root=Path('/workspace/Qing_Imperial_Palace')
delivery=root/'delivery_refined'
pkg=delivery/'pkg_v3'
archive=delivery/'qing_refined_delivery_v3.zip'
parts=delivery/'parts_v3'
assert not pkg.exists() and not archive.exists() and not parts.exists(), 'v3 already exists'

files=set()
with zipfile.ZipFile(delivery/'qing_refined_delivery_v2.zip') as z:
 for n in z.namelist():
  if n.endswith('/'):continue
  rel=Path(n).relative_to('pkg_v2')
  files.add(rel)

for base in ['gardens','surroundings','scene']:
 for p in (root/base).rglob('*_refined.blend'):
  files.add(p.relative_to(root))
 for folder in (root/base).rglob('*stills_refined'):
  if folder.is_dir():
   for p in folder.iterdir():
    if p.is_file() and p.suffix.lower() in ['.png','.jpg','.jpeg']:
     files.add(p.relative_to(root))

pkg.mkdir()
for rel in sorted(files):
 src=root/rel
 assert src.is_file(),src
 if src.suffix=='.blend':assert src.name.endswith('_refined.blend')
 dst=pkg/rel
 dst.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(src,dst)

comp=pkg/'comparisons_v3'
comp.mkdir()
for p in sorted((root/'refine/v3/comparisons').glob('*.png')):
 shutil.copy2(p,comp/p.name)

with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(pkg.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(delivery))

parts.mkdir()
limit=23*1024*1024
with archive.open('rb') as f:
 i=1
 while True:
  data=f.read(limit)
  if not data:break
  (parts/f'qing_refined_v3_part{i}.zip').write_bytes(data)
  i+=1

h=hashlib.md5()
with archive.open('rb') as f:
 for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
h2=hashlib.md5()
for p in sorted(parts.iterdir()):
 assert p.stat().st_size<24*1024*1024
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h2.update(chunk)
assert h.hexdigest()==h2.hexdigest()

with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 names=z.namelist()
 for rel in files:
  assert z.read(str(Path('pkg_v3')/rel))==(root/rel).read_bytes(),rel
 print('entries',len(names),'blends',sum(n.endswith('.blend') for n in names),'images',sum(n.endswith('.png') for n in names))
for p in [archive]+sorted(parts.iterdir()):
 print(p.relative_to(root),p.stat().st_size,round(p.stat().st_size/1024/1024,2),'MiB')
print('zip md5',h.hexdigest())

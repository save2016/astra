from pathlib import Path
root=Path('/workspace/Qing_Imperial_Palace/refine/v3')
p=root/'hutongs.py'
s=p.read_text()
s=s.replace('lane=rng.uniform(12,24)','lane=rng.uniform(6,14)')
s=s.replace("d['lane']+18","d['lane']+15")
p.write_text(s)
for fn in ['bridges.py','hutongs.py']:
 p=root/fn
 s=p.read_text()
 s += """
if 'apply' in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []):
 target=bpy.data.filepath
 assert target.endswith('_refined.blend'),target
 assert target in (QY,BH,BJ),target
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_mainfile(filepath=target)
 print('APPLIED',target)
"""
 p.write_text(s)

from pathlib import Path
p=Path('/workspace/Qing_Imperial_Palace/refine/v3/bridges.py')
s=p.read_text()
old="bmesh.ops.recalc_face_normals(bm,faces=bm.faces)\nbm.to_mesh(lawn.data);bm.free();lawn.data.update()\nprint('LAWN'"
new=" bmesh.ops.recalc_face_normals(bm,faces=bm.faces)\n bm.to_mesh(lawn.data);bm.free();lawn.data.update()\n print('LAWN'"
assert old in s
p.write_text(s.replace(old,new))

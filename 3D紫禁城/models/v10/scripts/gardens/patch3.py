
p='garden_kit.py'
s=open(p).read()
old_start = s.index("        # gable roof: two slabs")
old_end = s.index("        add_box(bm_roof, cx, cy, z0 + 4.75")
new = '''        # gable roof: two slabs sloping down to each side of the walkway
        for s in (-1, 1):
            ox = -math.sin(ang) * s * (w * 0.36); oy = math.cos(ang) * s * (w * 0.36)
            res = bmesh.ops.create_cube(bm_roof, size=1.0)
            m = (Matrix.Translation((cx + ox, cy + oy, z0 + 4.2)) @ Matrix.Rotation(ang, 4, 'Z')
                 @ Matrix.Rotation(s * math.radians(22.0), 4, 'X') @ Matrix.Diagonal((L + 0.6, w * 0.82, 0.22, 1.0)))
            fc._xform(bm_roof, res["verts"], m)
'''
s = s[:old_start] + new + s[old_end:]
open(p,'w').write(s)
p='build_qingyiyuan.py'
s=open(p).read()
s=s.replace('bridge(bag, 105, -520, 470, -560, w=9, arch=5.0)', 'bridge(bag, 105, -520, 470, -560, w=9, arch=9.0)')
s=s.replace('add_camera("Cam_QY_02_FrontHill", (-120, -520, 120), (-40, 260, 30), 30.0)', 'add_camera("Cam_QY_02_FrontHill", (-260, -330, 95), (-40, 250, 28), 32.0)')
open(p,'w').write(s)
print('ok')


p='garden_kit.py'
s=open(p).read()
old = 'return add_plaque_text("Label_" + text, text, (x, y, z), (0.0, 0.0, 0.0), size, col, mats["gold"])'
new = 'o = add_plaque_text("Label_" + text, text, (x, y, z), (0.0, 0.0, 0.0), size * 1.6, col, mats["dark_wood"])\n    o.data.extrude = 0.12\n    return o'
assert old in s
s=s.replace(old,new)
open(p,'w').write(s)
p='build_yuanmingyuan.py'
s=open(p).read()
a = s.index("    for k in range(7):")
b = s.index("    pavilion(bag, mx, my")
s = s[:a] + '''    for k in range(5):
        sx = 84 - k * 15; sy = 56 - k * 10
        for syy in (-1, 1):
            add_box(bag.get("grey_stone"), mx, my + syy * sy * 0.5, 0.7, sx, 1.0, 1.4)
        for sxx in (-1, 1):
            add_box(bag.get("grey_stone"), mx + sxx * sx * 0.5, my, 0.7, 1.0, sy, 1.4)
''' + s[b:]
s=s.replace('add_camera("Cam_YM_04_Xiyanglou", (800, 380, 190), (810, 780, 6), 28.0)','add_camera("Cam_YM_04_Xiyanglou", (790, 470, 150), (800, 780, 4), 26.0)')
s=s.replace('add_camera("Cam_YM_01_Aerial", (-1500, -1900, 1250), (20, 0, 0), 30.0)','add_camera("Cam_YM_01_Aerial", (-1250, -1750, 1150), (20, -20, 0), 30.0)')
open(p,'w').write(s)
print("patched")

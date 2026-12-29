
p='build_yuanmingyuan.py'
s=open(p).read()
s=s.replace("    for k in range(5):\n        sx = 84", "    mx, my = 640, 830\n    for k in range(5):\n        sx = 84", 1)
open(p,'w').write(s)
print("mx, my" in s)

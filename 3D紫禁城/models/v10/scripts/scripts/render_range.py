import bpy
import os
import sys
import time

argv = sys.argv
if "--" in argv:
    args = argv[argv.index("--") + 1:]
else:
    args = []

start_f = int(args[0])
end_f = int(args[1])
out_dir = args[2]
os.makedirs(out_dir, exist_ok=True)

scene = bpy.context.scene
t_start = time.time()
rendered = 0
skipped = 0

for f in range(start_f, end_f + 1):
    out_path = os.path.join(out_dir, f"frame_{f:04d}.png")
    if os.path.exists(out_path) and os.path.getsize(out_path) > 10000:
        skipped += 1
        continue
    scene.frame_set(f)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    rendered += 1

elapsed = time.time() - t_start
print(f"WORKER [{start_f}..{end_f}] DONE: rendered={rendered} skipped={skipped} elapsed={elapsed:.1f}s")

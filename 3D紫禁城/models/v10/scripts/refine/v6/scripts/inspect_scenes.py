
import bpy, bmesh, math, sys
sys.path.insert(0, "/workspace/Qing_Imperial_Palace/refine/v5/scripts")
import v5_lakes

scene_key = sys.argv[sys.argv.index("--") + 1]
print(f"=== INSPECT {scene_key} ===")

# 1. Inspect water islands
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.lower().endswith("_water"):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        islands = v5_lakes._extract_islands(bm)
        print(f"Water obj {o.name}: {len(islands)} islands")
        for idx, iv in enumerate(islands):
            cx, cy, rx, ry, z0, z1 = v5_lakes._island_stats(iv)
            if len(iv) >= 30:
                rot, a, b = v5_lakes._fit_ellipse_params(iv, cx, cy, z1)
                print(f"  isl[{idx}]: n={len(iv)} c=({cx:.1f},{cy:.1f}) r=({rx:.1f},{ry:.1f}) a={a:.1f} b={b:.1f} rot={math.degrees(rot):.1f}deg z=[{z0:.2f},{z1:.2f}]")
        bm.free()

# 2. Inspect cameras
for o in bpy.data.objects:
    if o.type == "CAMERA":
        loc = o.matrix_world.translation
        fwd = o.matrix_world.to_quaternion() @ bpy.mathutils.Vector((0,0,-1)) if hasattr(bpy, "mathutils") else (o.matrix_world.to_3x3() @ __import__("mathutils").Vector((0,0,-1)))
        print(f"Cam {o.name}: loc=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) fwd=({fwd.x:.2f},{fwd.y:.2f},{fwd.z:.2f}) lens={o.data.lens:.1f}")

# 3. For qingyiyuan, inspect hill & lawn & obstacles around Kunming Lake
if scene_key == "qingyiyuan":
    for o in bpy.data.objects:
        if o.type == "MESH" and any(k in o.name.lower() for k in ("hill", "lawn", "bridge", "dyke", "island", "marble", "corridor")):
            xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]
            ys = [(o.matrix_world @ v.co).y for v in o.data.vertices]
            zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
            if xs:
                print(f"  Mesh {o.name}: x=[{min(xs):.1f},{max(xs):.1f}] y=[{min(ys):.1f},{max(ys):.1f}] z=[{min(zs):.1f},{max(zs):.1f}] verts={len(xs)}")

# 4. For forbidden_city_with_gardens, inspect Imperial Garden objects around Cam_06_Imperial_Garden
if scene_key == "forbidden_city_with_gardens":
    cam = bpy.data.objects.get("Cam_06_Imperial_Garden")
    if cam:
        cloc = cam.matrix_world.translation
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
                xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]
                ys = [(o.matrix_world @ v.co).y for v in o.data.vertices]
                zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
                cx, cy = 0.5*(min(xs)+max(xs)), 0.5*(min(ys)+max(ys))
                if math.hypot(cx - cloc.x, cy - cloc.y) < 160 or (min(xs) < 80 and max(xs) > -80 and min(ys) < 480 and max(ys) > 300):
                    if len(xs) < 20000:
                        print(f"  FC Mesh {o.name}: x=[{min(xs):.1f},{max(xs):.1f}] y=[{min(ys):.1f},{max(ys):.1f}] z=[{min(zs):.1f},{max(zs):.1f}]")

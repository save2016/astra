import bpy, os, json
from mathutils import Vector

SCENES = [
    ("beihai_xiyuan", "refine/v10/before/beihai_xiyuan_refined.blend"),
    ("changchunyuan", "refine/v10/before/changchunyuan_refined.blend"),
    ("chengde_bishushanzhuang", "refine/v10/before/chengde_bishushanzhuang_refined.blend"),
    ("jingmingyuan_yuquanshan", "refine/v10/before/jingmingyuan_yuquanshan_refined.blend"),
    ("jingshan_huangcheng_beijing", "refine/v10/before/jingshan_huangcheng_beijing_refined.blend"),
    ("jingyiyuan_xiangshan", "refine/v10/before/jingyiyuan_xiangshan_refined.blend"),
    ("nanyuan", "refine/v10/before/nanyuan_refined.blend"),
    ("qingyiyuan", "refine/v10/before/qingyiyuan_refined.blend"),
    ("yuanmingyuan", "refine/v10/before/yuanmingyuan_refined.blend"),
]

for name, path in SCENES:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    print(f"=== {name} ===")
    for col in bpy.data.collections:
        if any(k in col.name for k in ["Vegetation", "Cameras", "Lighting", "08_Beijing"]):
            continue
        objs = [o for o in col.objects if o.type == 'MESH']
        if objs:
            summary = []
            for o in sorted(objs, key=lambda x: x.name):
                mats = [m.name for m in o.data.materials if m]
                summary.append(f"{o.name}({len(o.data.polygons)}p,{mats[:2]})")
            print(f"  [{col.name}] ({len(objs)}): " + ", ".join(summary[:35]))
            if len(summary) > 35:
                print(f"    ... +{len(summary)-35} more")

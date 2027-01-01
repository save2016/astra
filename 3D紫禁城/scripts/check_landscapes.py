"""Read-only geometry audit of the landscape assemblies. Optional IDs follow --."""
import json
import sys
from collections import Counter
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_landscapes import SITES, OUT, survey, elevation


def overlap(obj, obstacle):
    mesh = obj.data
    world = obj.matrix_world
    tree = BVHTree.FromPolygons([world @ v.co for v in mesh.vertices],
                                [tuple(f.vertices) for f in mesh.polygons])
    return bool(tree.overlap(obstacle))


def check(title):
    idx = int(title[:2])
    path = OUT/(title+".blend")
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    assert not any(x.is_missing for x in bpy.data.libraries), title
    assert all(not o.is_missing and (o.data is None or not o.data.is_missing) for o in scene.objects)
    root = bpy.data.collections["整体建模·"+title]
    if idx==2:
        assert "整体建模·01_宫城" in bpy.data.collections
    expected = dict(scene["整体建模增量"])
    assert all(len(o.data.polygons)>0 for o in root.all_objects)
    added = set(root.all_objects)
    original = [o for o in scene.objects if o not in added]
    ground,lake,block,_,_,_ = survey(original,idx)
    stats = Counter()
    issues = []
    for group in root.children:
        for o in group.objects:
            if "铺地段" in o:
                stats["铺地区"] += 1
                for v in o.data.vertices:
                    x,y,z = o.matrix_world @ v.co
                    if abs(elevation(ground,x,y)-.4)>.002 or elevation(lake,x,y)>-.5:
                        issues.append((o.name,"铺地越界"))
                continue
            if "开间" in o:
                stats["立面对象"] += 1
                stats["立面开间"] += o["开间"]
                if o["依据对象"] not in scene.objects:
                    issues.append((o.name,"缺少对应建筑"))
                continue
            kind = group.name.split("·")[-1]
            stats[kind] += 1
            x,y,z = o.location
            if abs(elevation(ground,x,y)-z)>.002:
                issues.append((o.name,"离地"))
            if elevation(lake,x,y)>=z-.005:
                issues.append((o.name,"入水"))
            if elevation(block,x,y)>z+.02:
                issues.append((o.name,"根部占用"))
            if kind in ("乔木","松柏","垂柳"):
                h = o.scale.z
                if block.find_nearest((x,y,z+.5*h),.8*h)[0] is not None and overlap(o,block):
                    issues.append((o.name,"树冠与构筑物相交"))
    assert dict(stats)==expected,(stats,expected)
    print("RESULT", json.dumps([title,dict(stats),dict(Counter(k for _,k in issues)),issues[:5]],
                               ensure_ascii=False),flush=True)
    return len(issues)


if __name__=="__main__":
    selected = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    errors = sum(check(site[0]) for site in SITES if not selected or site[0][:2] in selected)
    assert not errors,errors

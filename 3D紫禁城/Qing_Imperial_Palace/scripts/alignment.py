"""Batch 16: Full-palace alignment and cross-partition collision cleanup."""

import bpy
from mathutils import Vector

TARGET_COLS = ("80_天一门", "81_堆秀山", "82_御景亭", "83_御园花木")


def _world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(p.x for p in pts),
        min(p.y for p in pts),
        min(p.z for p in pts),
        max(p.x for p in pts),
        max(p.y for p in pts),
        max(p.z for p in pts),
    )


def _overlaps(a, b, eps=0.02):
    return (
        min(a[3], b[3]) - max(a[0], b[0]) > eps
        and min(a[4], b[4]) - max(a[1], b[1]) > eps
        and min(a[5], b[5]) - max(a[2], b[2]) > eps
    )


def apply(master, group):
    """Remove legacy V4/V6 vegetation objects colliding with rebuilt Imperial Garden modules."""
    target_boxes = []
    for cname in TARGET_COLS:
        col = bpy.data.collections.get(cname)
        if not col:
            continue
        for obj in col.all_objects:
            if obj.type == "MESH" and not obj.hide_viewport:
                target_boxes.append(_world_bbox(obj))
    if not target_boxes:
        return
    removed = []
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            continue
        if not obj.name.startswith(("V4_T_", "V4_SH_", "V6_FL_")):
            continue
        ob = _world_bbox(obj)
        if any(_overlaps(ob, tb) for tb in target_boxes):
            removed.append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)
    if removed:
        print(f"ALIGNMENT removed {len(removed)} colliding legacy veg: {sorted(removed)}", flush=True)


def fix_city_seams(scene):
    """Fix Beijing city assembly ground coplanar Z-fighting and Wumen-Duanmen walkway gap."""
    # 1. Eliminate coplanar Z=-0.050 Z-fighting between SurroundGround_outer_ground
    #    and linked OuterDefenses_outer_ground (top at Z=-0.050).
    sg = bpy.data.objects.get("SurroundGround_outer_ground")
    if sg and sg.library is None:
        sg.location.z -= 0.020

    # 2. Close the 4.0 m gap (Y=-560.0 to -556.0) between Huangcheng_royal_walkway
    #    and 午门南护城河桥 / 筒子河石砌驳岸 (outer edge Y=-555.5).
    rw = bpy.data.objects.get("Huangcheng_royal_walkway")
    if rw and rw.library is None and rw.type == "MESH":
        mesh = rw.data
        inv = rw.matrix_world.inverted()
        for v in mesh.vertices:
            wp = rw.matrix_world @ v.co
            if abs(wp.y - (-560.0)) < 0.05:
                wp.y = -555.5
                v.co = inv @ wp
        mesh.update()

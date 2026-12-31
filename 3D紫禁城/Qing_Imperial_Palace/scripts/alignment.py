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

# 3. Item 3 (Batch 15-32 fix): Eliminate Western Three Seas (西苑三海) water vs lakebed
    #    intersection & depth-buffer Z-fighting:
    #    (a) Lower Huangcheng_dark_stone lakebed vertices under the lakes by 1.20 m.
    #    (b) Remove redundant bottom/side faces of Huangcheng_water and set clean upward surface at Z=0.65 m
    #        (clear of OuterDefenses_outer_ground Z=-0.05 by 0.70 m, eliminating aerial Z-fighting even at z=1580 m).
    ds = bpy.data.objects.get("Huangcheng_dark_stone")
    if ds and ds.library is None and ds.type == "MESH":
        mesh = ds.data
        inv = ds.matrix_world.inverted()
        moved = 0
        for v in mesh.vertices:
            wp = ds.matrix_world @ v.co
            if -1450.0 <= wp.x <= -510.0 and -830.0 <= wp.y <= 1510.0 and -0.05 <= wp.z <= 0.23:
                wp.z -= 1.20
                v.co = inv @ wp
                moved += 1
        if moved:
            mesh.update()
            print(f"ALIGNMENT lowered {moved} Western Three Seas lakebed vertices by 1.20 m", flush=True)

    hw = bpy.data.objects.get("Huangcheng_water")
    if hw and hw.library is None and hw.type == "MESH":
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(hw.data)
        bm.faces.ensure_lookup_table()
        # Keep only upward-facing top surface faces; remove bottom/side fan faces that Z-fight
        del_faces = [f for f in bm.faces if f.normal.z < 0.5]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
        inv = hw.matrix_world.inverted()
        for v in bm.verts:
            wp = hw.matrix_world @ v.co
            wp.z = 0.65
            v.co = inv @ wp
        bm.to_mesh(hw.data)
        bm.free()
        hw.data.update()
        print("ALIGNMENT cleaned Huangcheng_water to single upward surface at Z=0.65 m", flush=True)

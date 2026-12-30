"""Independent ray-cast support & roof measurement helpers (no constant substitution)."""

import math
import bpy
from mathutils import Vector


def surface_z(obj, deps, x, y, *, bottom=False, z_start=None):
    """Independently ray-cast a single evaluated mesh along world Z at (x, y).
    bottom=True casts upward from z_start (default -50); bottom=False casts downward from z_start (default +50).
    Raises ValueError if the ray misses or returns a non-finite coordinate.
    """
    if obj is None or obj.type != "MESH":
        raise ValueError(f"Invalid mesh object: {obj}")
    ev = obj.evaluated_get(deps)
    inv = ev.matrix_world.inverted()
    sign = 1 if bottom else -1
    zs = (-50.0 * sign) if z_start is None else z_start
    origin = inv @ Vector((x, y, zs))
    direction = inv.to_3x3() @ Vector((0.0, 0.0, sign))
    hit, pt, _, face_idx = ev.ray_cast(origin, direction)
    if not hit:
        raise ValueError(f"Ray miss on {obj.name} at ({x}, {y}) bottom={bottom}")
    wz = (ev.matrix_world @ pt).z
    if not math.isfinite(wz):
        raise ValueError(f"Non-finite Z on {obj.name} at ({x}, {y})")
    return wz, face_idx


def assembly_first_hit(deps, x, y, z_start=50.0):
    """Cast downward in the full evaluated scene from (x, y, z_start)."""
    hit, pt, _, face_idx, obj, _ = bpy.context.scene.ray_cast(deps, (x, y, z_start), (0.0, 0.0, -1.0))
    if not hit or obj is None or not math.isfinite(pt.z):
        raise ValueError(f"Assembly ray miss at ({x}, {y})")
    return obj.name, pt.z, face_idx


def inset_five_points(obj, inset_ratio=0.15):
    """Return center + 4 inset corner (x, y) points within the object's world XY bounding box."""
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    dx = (x1 - x0) * (0.5 - inset_ratio)
    dy = (y1 - y0) * (0.5 - inset_ratio)
    return [
        (round(cx, 4), round(cy, 4)),
        (round(cx - dx, 4), round(cy - dy, 4)),
        (round(cx + dx, 4), round(cy - dy, 4)),
        (round(cx + dx, 4), round(cy + dy, 4)),
        (round(cx - dx, 4), round(cy + dy, 4)),
    ]


def measure_support_pair(deps, comp_name, base_name, x, y, z_ref, tol=0.0002):
    """Measure component bottom Z and bearing surface top Z independently at (x, y)."""
    comp = bpy.data.objects.get(comp_name)
    base = bpy.data.objects.get(base_name)
    if comp is None:
        raise ValueError(f"Missing component: {comp_name}")
    if base is None:
        raise ValueError(f"Missing base: {base_name}")
    comp_z, c_face = surface_z(comp, deps, x, y, bottom=True)
    base_z, b_face = surface_z(base, deps, x, y, bottom=False, z_start=comp_z + 0.05)
    diff = comp_z - base_z
    ok = abs(diff) < tol
    return {
        "comp": comp_name,
        "base": base_name,
        "x": round(x, 4),
        "y": round(y, 4),
        "z_ref": round(z_ref, 5),
        "comp_z": round(comp_z, 5),
        "base_z": round(base_z, 5),
        "diff": round(diff, 6),
        "hit_faces": f"{c_face}/{b_face}",
        "ok": ok,
    }

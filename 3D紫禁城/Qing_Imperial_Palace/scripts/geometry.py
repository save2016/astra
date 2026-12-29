"""Helpers for the Blender 4.3 structural pass. All measurements are world metres."""

from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Vector


@dataclass
class Part:
    verts: list
    x: float
    y: float
    z: float
    w: float
    d: float
    h: float


def edit(name, transform):
    """Operate on a whole connected component in a material-batched mesh."""
    obj = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    remove = []
    for root in bm.verts:
        if root.tag:
            continue
        root.tag = True
        verts = [root]
        for v in verts:
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if not other.tag:
                    other.tag = True
                    verts.append(other)
        axes = list(zip(*(obj.matrix_world @ v.co for v in verts)))
        low = Vector(tuple(map(min, axes)))
        high = Vector(tuple(map(max, axes)))
        if transform(Part(verts, *((low + high) / 2), *(high - low))):
            remove.extend(verts)
    if remove:
        bmesh.ops.delete(bm, geom=remove, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    return len(remove)


class Mesh:
    """Batch closed solids by structure, with a shared material table."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.slots = []
        self.indices = []

    def loft(self, material, rings, loop=False):
        rings = list(rings)
        n = len(rings[0])
        start = len(self.points)
        if material not in self.slots:
            self.slots.append(material)
        count = len(self.faces)
        for row in rings:
            assert len(row) == n
            self.points.extend(row)
        for j in range(len(rings) if loop else len(rings) - 1):
            a = start + j * n
            b = start + (j + 1) % len(rings) * n
            for i in range(n):
                k = (i + 1) % n
                self.faces.append((a + i, a + k, b + k, b + i))
        if not loop:
            self.faces.append(tuple(reversed(range(start, start + n))))
            self.faces.append(tuple(range(len(self.points) - n, len(self.points))))
        self.indices.extend([self.slots.index(material)] * (len(self.faces) - count))

    def box(self, material, x, y, z, w, d, h):
        assert min(w, d, h) > 0
        self.loft(
            material,
            [
                [
                    (x + i * w / 2, y + j * d / 2, level)
                    for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ]
                for level in (z, z + h)
            ],
        )

    def finish(self, name, group, matrix=None):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.points, [], self.faces)
        assert not data.validate(), name
        for mat in self.slots:
            data.materials.append(bpy.data.materials[mat])
        data.polygons.foreach_set("material_index", self.indices)
        bm = bmesh.new()
        bm.from_mesh(data)
        assert all(e.is_manifold for e in bm.edges), name
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        obj = bpy.data.objects.new(name, data)
        group.objects.link(obj)
        if matrix is not None:
            obj.matrix_world = matrix
        return obj


def material(name, color, roughness, metal=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = mat.diffuse_color
    inputs["Roughness"].default_value = roughness
    inputs["Metallic"].default_value = metal
    return mat

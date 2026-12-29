"""Continuous carved stone height fields. No raster textures or displaced flat cards."""

import itertools
from math import atan2, ceil, cos, hypot, pi, sin, tan

import bpy
import numpy as np
from mathutils import Matrix

MARBLE = "汉白玉·石作"
PATINA = "汉白玉·阴刻"


class Carving:
    """Stamp rounded strokes on a metric grid, then close the sides and underside."""

    def __init__(self, w, length, spacing):
        self.w = w
        self.length = length
        self.nx = ceil(w / spacing) + 1
        self.ny = ceil(length / spacing) + 1
        self.dx = w / (self.nx - 1)
        self.dy = length / (self.ny - 1)
        self.x = np.linspace(-w / 2, w / 2, self.nx)[None, :]
        self.y = np.linspace(0, length, self.ny)[:, None]
        self.field = np.zeros((self.ny, self.nx))

    def stamp(self, x, y, rx, ry, h, angle=0, base=0):
        r = max(rx, ry)
        a = max(0, int((x - r + self.w / 2) / self.dx))
        b = min(self.nx, int((x + r + self.w / 2) / self.dx) + 2)
        c = max(0, int((y - r) / self.dy))
        d = min(self.ny, int((y + r) / self.dy) + 2)
        if a >= b or c >= d:
            return
        u, v = self.x[:, a:b] - x, self.y[c:d] - y
        co, si = cos(angle), sin(angle)
        val = 1 - ((co * u + si * v) / rx) ** 2 - ((co * v - si * u) / ry) ** 2
        sub = self.field[c:d, a:b]
        np.maximum(sub, np.where(val > 0, base + h * np.sqrt(val.clip(min=0)), 0), out=sub)

    def line(self, pts, r, h, base=0):
        for (x, y), (u, v) in itertools.pairwise(pts):
            n = max(1, ceil(hypot(u - x, v - y) / max(0.009, 0.55 * r)))
            for j in range(n + 1):
                self.stamp(x + (u - x) * j / n, y + (v - y) * j / n, r, r, h, base=base)

    def cloud(self, x, y, s, dir=1):
        pts = []
        for i in range(42):
            a = i * 0.218
            r = (1 - 0.021 * i) * s
            pts.append((x + dir * r * cos(a), y + 0.61 * r * sin(a)))
        self.line(pts, 0.088 * s, 0.088 * s)
        self.line(
            [
                (x + dir * s, y),
                (x + dir * s * 0.79, y - 0.51 * s),
                (x + dir * s * 0.30, y - 0.86 * s),
                (x - dir * 0.72 * s, y - 0.95 * s),
            ],
            0.073 * s,
            0.076 * s,
        )

    def dragon(self, cx, cy, scale, side):
        """Frontal horned head, whiskers, five-clawed feet and scaled curling body."""

        def p(x, y):
            return cx + x * scale * side, cy + y * scale

        def dot(x, y, a, b, h, angle=0, base=0):
            self.stamp(*p(x, y), a * scale, b * scale, h * scale, angle * side, base * scale)

        def path(pts, r, h, base=0):
            self.line([p(x, y) for x, y in pts], r * scale, h * scale, base * scale)

        # Lower tail turns beneath the body and tapers.
        for j in range(100):
            t = j / 99
            x = 0.32 * sin(8.6 * t + 0.54)
            y = 0.37 - 1.07 * t
            width = 0.129 - 0.094 * t * t
            dot(x, y, width, width, 0.118 - 0.062 * t)
            if j % 3 == 0:
                angle = atan2(-1.07, 2.752 * cos(8.6 * t + 0.54))
                dot(x, y, 0.028, width * 0.68, 0.031, angle, 0.097 - 0.054 * t)
        for k in (-1, 1):
            # Hind and fore limbs.
            for y, b in [(0.17, 0.23), (-0.31, -0.21)]:
                xx = 0.32 * sin(8.6 * ((0.37 - y) / 1.07) + 0.54)
                path(
                    [
                        (xx, y),
                        (0.306 * k, y + 0.05),
                        (0.43 * k, y - 0.044),
                        (0.52 * k, y + b * 0.39),
                    ],
                    0.052,
                    0.077,
                )
                for j in range(5):
                    a = -1.25 + 0.57 * j
                    path(
                        [
                            (0.52 * k, y + b * 0.39),
                            ((0.52 + 0.115 * cos(a)) * k, y + b * 0.39 + 0.119 * sin(a)),
                            ((0.536 + 0.135 * cos(a)) * k, y + b * 0.39 + 0.126 * sin(a) - 0.032),
                        ],
                        0.018,
                        0.055,
                    )
            # Antlers and mane.
            path(
                [(0.15 * k, 0.548), (0.27 * k, 0.693), (0.376 * k, 0.688), (0.49 * k, 0.785)],
                0.035,
                0.089,
            )
            path([(0.30 * k, 0.68), (0.331 * k, 0.809)], 0.023, 0.076)
            for j in range(4):
                path(
                    [
                        (0.106 * k, 0.53 - j * 0.049),
                        (0.245 * k, 0.59 - j * 0.059),
                        (0.395 * k, 0.54 - j * 0.074),
                    ],
                    0.031,
                    0.079,
                )
        dot(0, 0.46, 0.213, 0.201, 0.148)
        for k in (-1, 1):
            dot(0.107 * k, 0.494, 0.078, 0.060, 0.056, 0, 0.114)
            dot(0.106 * k, 0.50, 0.03, 0.032, 0.041, 0, 0.154)
            path([(0.045 * k, 0.54), (0.117 * k, 0.587), (0.197 * k, 0.558)], 0.029, 0.052, 0.095)
            path(
                [(0.101 * k, 0.378), (0.207 * k, 0.34), (0.336 * k, 0.385), (0.425 * k, 0.465)],
                0.017,
                0.087,
            )
            dot(0.069 * k, 0.376, 0.047, 0.038, 0.041, 0, 0.14)
        dot(0, 0.365, 0.158, 0.081, 0.062, 0, 0.11)
        dot(0, 0.257, 0.126, 0.042, 0.052, 0, 0.084)
        for j in range(3):
            path(
                [(0.16, 0.00), (0.1 + 0.095 * j, -0.17), (0.14 + 0.08 * j, -0.235)], 0.017, 0.048
            )
        dot(-0.57, 0.58, 0.076, 0.076, 0.09)

    def draw(self, style, rows):
        x, y = self.x, self.y
        inset = np.minimum(self.w * 0.5 - abs(x), np.minimum(y, self.length - y))
        band = self.w * 0.089
        unit = min(self.w / 1.62, self.length / (rows * 1.83 + 0.61))
        # Independent layouts, not scaled copies of the north slab.
        for i in range(rows):
            s = 1 if (i + (style == "太和")) % 2 == 0 else -1
            v = 0.5 + (i + 0.5) * 1.83
            cx = 0.28 * s if style == "保和" and rows > 1 else 0.16 * sin(i * 2.5)
            self.dragon(cx * unit, v * unit, unit, s)
            for k in (-1, 1):
                for j in range(3):
                    self.cloud(
                        k * (0.47 + 0.066 * cos(i + j)) * unit,
                        (v - 0.62 + j * 0.59) * unit,
                        0.179 * unit,
                        k,
                    )
        if style != "中和":
            for s in (-1, 1):
                for j in range(max(2, round(self.length / 0.56))):
                    a = (j + 0.48) * 0.56
                    self.cloud(
                        s * (self.w * 0.32 + 0.092 * cos(4 * a)),
                        a,
                        0.18 + 0.04 * sin(j * 0.8),
                        -s,
                    )
            for j in range(-4, 5):
                self.stamp(
                    j * unit * 0.15,
                    0.244 * unit,
                    0.117 * unit,
                    (0.23 - 0.017 * abs(j)) * unit,
                    0.07 * unit,
                    0.23 * j,
                )
            for j in range(3):
                self.line(
                    [
                        (i * unit / 60, (0.16 + j * 0.063 + 0.035 * sin(i * 0.51)) * unit)
                        for i in range(-42, 43)
                    ],
                    0.017 * unit,
                    0.041 * unit,
                )
        # Scroll borders, double raised fillets, recessed field and feathered ends.
        u = np.where(self.w * 0.5 - abs(x) < np.minimum(y, self.length - y), y, x)
        vine = 0.026 * np.exp(
            -(((inset / band - 0.47 - 0.21 * np.sin(u * 7 / band)) / 0.105) ** 2)
        )
        border = vine + 0.015 * (1 + np.cos(u * 14 / band)) * 0.5
        parts = np.where(inset < band, border, self.field)
        for f in (0.12, 0.89):
            parts = np.maximum(parts, 0.043 * np.exp(-(((inset / band - f) / 0.061) ** 2)))
        self.field = parts * np.minimum(inset / (0.10 * band), 1) * min(1, self.w / 2.4)
        # Round the chisel transitions without smoothing the perimeter landing.
        for _ in range(2):
            f = self.field
            f[1:-1, 1:-1] = (
                f[1:-1, 1:-1] * 4 + f[1:-1, :-2] + f[1:-1, 2:] + f[:-2, 1:-1] + f[2:, 1:-1]
            ) / 8
        return self

    def install(self, name, group, origin, angle, north, depth):
        # The back of the stone seats into the stepped substructure.
        w, n = self.nx, self.ny
        data = bpy.data.meshes.new(name)
        coords = np.empty((n, w, 3), dtype=np.float32)
        coords[:, :, 0] = self.x
        coords[:, :, 1] = self.y
        coords[:, :, 2] = self.field
        indices = np.arange(w * n, dtype=np.int32).reshape(n, w)
        a = indices[:-1, :-1].ravel()
        faces = np.column_stack((a, a + 1, a + 1 + w, a + w))
        edge = np.concatenate(
            [indices[0, :-1], indices[:-1, -1], indices[-1, :0:-1], indices[:0:-1, 0]]
        )
        # Fan around the outside of the underside. Reverse the bottom winding.
        pts = coords.reshape(-1, 3)
        bottom = pts[edge].copy()
        bottom[:, 2] = -depth
        bottom[:, 1] -= depth * tan(angle)
        b = np.arange(len(pts), len(pts) + len(edge))
        sides = np.column_stack((edge, b, np.roll(b, -1), np.roll(edge, -1)))
        data.from_pydata(
            np.vstack((pts, bottom)).tolist(),
            [],
            faces.tolist() + sides.tolist() + [b[::-1].tolist()],
        )
        assert not data.validate(), name
        data.materials.append(bpy.data.materials[MARBLE])
        data.polygons.foreach_set("use_smooth", np.arange(len(data.polygons)) < len(faces))
        data.update()
        obj = bpy.data.objects.new(name, data)
        group.objects.link(obj)
        obj.matrix_world = (
            Matrix.Translation(origin)
            @ Matrix.Rotation(pi if north else 0, 4, "Z")
            @ Matrix.Rotation(angle, 4, "X")
        )
        obj["length"] = float(self.length)
        obj["width"] = float(self.w)
        obj["depth"] = depth
        return obj

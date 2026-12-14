import { T, Batch, vec, PI, tau, sin, cos, sqrt, abs, rand, pick, archway, arch } from './model.js'
const ivory = 0xffe3ae,
  plaster = 0xffe4bc,
  stone = 0xd8b88f,
  base = 0xb49278,
  rim = 0xffefce,
  blue = 0x285286,
  cap = 0x183565,
  tile = 0x36709d
const gold = 0xf8b343,
  red = 0xc12b3b,
  wine = 0x802039,
  metal = 0x283040,
  oak = 0x744332
export const floorY = 4.5
export const flags = []
const windowGlow = 0xffda86
function blocks(b, x, y, z, w, h, n) {
  for (let i = 0; i < n; i++) {
    b.box(
      x + rand(-0.46, 0.46) * w,
      y + Math.floor(rand(0, h / 0.3)) * 0.3,
      z,
      rand(0.27, 0.66),
      0.235,
      0.04,
      pick([0xd1ac87, 0xf9dfb5, 0xc7a88f, 0xeac59d]),
    )
  }
}
function battlements(b, x, y, z, w, c = plaster) {
  const count = Math.round(w / 1.38)
  for (let i = 0; i < count; i++) {
    const px = x - w / 2 + ((i + 0.5) * w) / count
    b.box(px, y + 0.4, z, 0.78, 0.8, 0.67, c)
    b.box(px, y + 0.84, z, 0.9, 0.13, 0.77, rim)
    b.box(px, y + 0.07, z, 0.96, 0.19, 0.7, c)
  }
}
function sash(b, x, y, z, w, h, lit = false) {
  b.at(x, y, z, 0, () => {
    arch(b, 0, -0.09, 0, w + 0.25, h + 0.26, 0.13, stone)
    arch(b, 0, 0, 0.1, w, h, 0.07, 0x313342)
    if (lit) b.unlit(() => arch(b, 0, 0.06, 0.16, w * 0.8, h - 0.14, 0.025, windowGlow))
    else arch(b, 0, 0.06, 0.16, w * 0.8, h - 0.14, 0.025, 0x35526a)
    b.box(0, h * 0.47, 0.2, 0.055, h * 0.94, 0.05, ivory)
    b.box(0, h * 0.58, 0.205, w, 0.055, 0.065, ivory)
    b.box(0, -0.07, 0.14, w + 0.45, 0.13, 0.4, rim)
  })
}
function crest(b, x, y, z, w, c = gold) {
  b.at(x, y, z, 0, () => {
    const p = (u, v) => [u * w, v * w, 0]
    for (const s of [-1, 1]) {
      b.tri(p(0, 0.04), p(0.4 * s, 0.24), p(0.16 * s, -0.1), c)
      b.tri(p(0.05 * s, 0), p(0.32 * s, 0.05), p(0.11 * s, -0.24), c)
    }
    b.quad(p(0, 0.32), p(0.083, 0.05), p(0, -0.33), p(-0.083, 0.05), c)
    b.box(0, 0.44 * w, 0, 0.09 * w, 0.09 * w, 0.018, c, 0, 0, PI / 4)
  })
}
function banner(b, x, y, z, w, h) {
  b.box(x, y, z, w + 0.42, 0.095, 0.12, gold)
  b.box(x, y - h * 0.5, z, w, h, 0.05, red)
  for (const s of [-1, 1]) {
    b.box(x + s * w * 0.43, y - h * 0.5, z + 0.03, 0.038, h, 0.025, gold)
    b.tri([x, y - h, z], [x + s * w * 0.5, y - h - 0.38 * w, z], [x + s * w * 0.5, y - h, z], red)
  }
  crest(b, x, y - h * 0.42, z + 0.054, w)
}
function flag(b, x, y, z, len) {
  b.cyl(x, y + len * 0.55, z, 0.035, 0.056, len * 1.12, gold, 8)
  b.rock(x, y + len * 1.14, z, 0.105, 0.13, 0.105, gold, 1)
  const g = new T.PlaneGeometry(1, 1, 12, 4)
  const mesh = new T.Mesh(g, new T.MeshLambertMaterial({ side: T.DoubleSide, color: red }))
  const origin = vec(x, y + len * 0.86, z).applyMatrix4(b.root)
  mesh.position.copy(origin)
  mesh.rotation.y = -0.27
  b.container.add(mesh)
  flags.push({ mesh, len, phase: rand(0, 6) })
}
export function fly(t) {
  for (const { mesh, len, phase } of flags) {
    const pos = mesh.geometry.attributes.position
    for (let i = 0; i < pos.count; i++) {
      const u = (i % 13) / 12,
        v = 0.5 - Math.floor(i / 13) / 4
      const a = 7 * u - t * 3.3 + phase
      pos.setXYZ(
        i,
        len * u * (1.06 + 0.2 * abs(v)),
        len * (v * (0.47 - 0.26 * u) + 0.047 * u * sin(a + 0.4) - 0.04 * u),
        u * len * (0.083 * sin(a) + 0.036 * sin(a * 2 + v)),
      )
    }
    pos.needsUpdate = true
    mesh.geometry.computeVertexNormals()
  }
}
function spire(b, y, r, h, f = false) {
  const sides = 16
  b.cyl(0, y + 0.08, 0, r * 1.14, r * 0.99, 0.42, cap, sides)
  b.cyl(0, y + 0.27, 0, r * 1.14, r * 1.14, 0.095, gold, sides)
  const steps = [
    [0, 1.16],
    [0.095, 0.97],
    [0.32, 0.66],
    [0.59, 0.38],
    [0.82, 0.16],
    [1, 0.025],
  ]
  for (let i = 1; i < steps.length; i++) {
    const [y0, r0] = steps[i - 1],
      [y1, r1] = steps[i]
    b.cyl(0, y + 0.32 + (y0 + y1) * h * 0.5, 0, r * r1, r * r0, (y1 - y0) * h, i === 1 ? tile : blue, sides)
    if (i < 5) b.cyl(0, y + 0.32 + y1 * h, 0, r * r1, r * (r1 + 0.046), 0.12, cap, sides)
  }
  if (r > 1.7) {
    for (let i = 0; i < 8; i++)
      b.at(0, y + 0.3, 0, (tau * i) / 8, () => {
        b.beam([0, 0, r * 1.144], [0, 0.32 * h, r * 0.665], 0.048, 0x5686a4)
        b.beam([0, 0.32 * h, r * 0.665], [0, 0.82 * h, r * 0.16], 0.044, 0x5686a4)
        if (i % 2 === 0 && r > 2) {
          const z = r * 0.9
          b.box(0, 0.16 * h, z, 0.71, 0.12 * h, 0.36, ivory)
          b.box(0, 0.155 * h, z + 0.2, 0.36, 0.09 * h, 0.05, cap)
          b.cyl(0, 0.22 * h + 0.28, z, 0, 0.77, 0.7, cap, 4, PI / 4)
        }
      })
  }
  b.cyl(0, y + h + 0.32, 0, 0.045, 0.17, 0.75, gold, 8)
  b.rock(0, y + h + 0.61, 0, 0.19, 0.2, 0.19, gold, 1)
  if (f) flag(b, 0, y + h + 0.6, 0, r > 2.2 ? 2.65 : 1.75)
}
function tower(b, x, z, r, y, h, roof = 0, f = false) {
  b.at(x, y, z, 0, () => {
    b.cyl(0, h / 2, 0, r, r, h, plaster, 16, PI / 16)
    b.cyl(0, 0.75, 0, r + 0.02, r * 1.18, 1.6, base)
    for (const [level, ratio, t, c] of [
      [1.54, 1.065, 0.21, stone],
      [h * 0.43, 1.028, 0.17, ivory],
      [h - 1, 1.055, 0.14, base],
      [h - 0.76, 1.08, 0.31, stone],
      [h - 0.49, 1.12, 0.18, ivory],
      [h - 0.24, 1.085, 0.4, plaster],
      [h - 0.025, 1.13, 0.16, rim],
    ])
      b.cyl(0, level, 0, r * ratio, r * ratio, t, c, 16, PI / 16)
    for (let i = 0; i < 16; i++)
      b.at(0, 0, 0, (i * tau) / 16, () => {
        b.box(0, h - 1.035, r, 0.23, 0.63, 0.34, stone)
        if (i % 2 === 0 && r > 1.25) {
          sash(b, 0, h - 3.85, r * 0.975, 0.6, 1.78, rand() > 0.64)
          if (h >= 10 && i % 4 === 0) banner(b, 0, h - 4.46, r + 0.03, 1.17, 2.6)
          else if (h >= 11) b.box(0, h * 0.335, r * 0.983, 0.19, 1.13, 0.085, metal)
        } else if (r > 1.25) blocks(b, 0, 1.7, r * 0.982, r * 0.22, h - 3.2, 4)
        if (!roof && (i % 2 === 0 || r > 3)) {
          b.box(0, h + 0.37, r, 0.64, 0.8, 0.56, plaster)
          b.box(0, h + 0.81, r, 0.76, 0.15, 0.7, rim)
        }
      })
    if (roof) spire(b, h, r, roof, f)
  })
}
function hip(b, x, y, z, w, d, topW, topD, h, c = blue) {
  function pt(s, t, l) {
    return [x + s * ((l ? topW : w) / 2), y + l * h, z + t * ((l ? topD : d) / 2)]
  }
  for (const s of [-1, 1]) {
    b.quad(pt(-s, s, 0), pt(s, s, 0), pt(s, s, 1), pt(-s, s, 1), c)
    b.quad(pt(s, s, 0), pt(s, -s, 0), pt(s, -s, 1), pt(s, s, 1), c)
    for (const t of [-1, 1]) b.beam(pt(s, t, 0), pt(s, t, 1), 0.13, tile)
  }
  b.box(x, y, z, w + 0.14, 0.3, d + 0.14, cap)
  b.box(x, y + h, z, topW + 0.26, 0.27, topD + 0.26, cap)
}
function house(b, x, z, y, w, d, h, rh) {
  b.at(x, y, z, 0, () => {
    b.box(0, h * 0.5, 0, w, h, d, plaster)
    for (const [dy, a, c] of [
      [0.34, 0.57, base],
      [0.73, 0.21, ivory],
      [h * 0.48, 0.27, stone],
      [h - 0.6, 0.17, stone],
      [h - 0.2, 0.3, rim],
    ])
      b.box(0, dy, 0, w + 0.28, a, d + 0.28, c)
    for (let n = 0; n < 4; n++) {
      const width = n % 2 ? d : w,
        dist = (n % 2 ? w : d) * 0.5,
        count = Math.floor(width / 2.38)
      b.at(0, 0, 0, (n * PI) / 2, () => {
        for (let j = 0; j < count; j++) {
          const u = ((j - (count - 1) * 0.5) * width) / count
          sash(b, u, h - 3.85, dist, 1, 2.48, rand() > 0.6)
          if (h > 8.1 && !(x === 0 && n === 0 && abs(u) < 2.1)) sash(b, u, 1.45, dist, 0.91, 2.14)
        }
        for (const side of [-1, 1]) {
          b.box(side * (width * 0.5 - 0.31), h / 2, dist, 0.59, h, 0.39, stone)
          for (let j = 1; j < h; j += 1.05)
            b.box(side * (width * 0.5 - 0.31), j, dist, 0.69, 0.27, 0.45, ivory)
        }
        for (let j = 0; j < width - 0.5; j += 0.85)
          b.box(j - (width - 0.5) * 0.5, h - 0.53, dist, 0.24, 0.62, 0.62, ivory)
      })
    }
    hip(b, 0, h, 0, w + 1.15, d + 1.15, w * 0.66, d * 0.47, rh)
    for (let i = 1; i < 4; i++) {
      const t = i * 0.25
      b.box(
        0,
        h + t * rh,
        0,
        (w + 1.15) * (1 - t) + t * w * 0.66 + 0.1,
        0.085,
        (d + 1.15) * (1 - t) + t * d * 0.47 + 0.1,
        0x244471,
      )
    }
    for (const s of [-1, 1])
      for (let v = -1; v <= 1; v++) {
        const dx = v * w * 0.3,
          dz = s * d * 0.47
        b.box(dx, h + 0.84, dz, 1.06, 1.39, 1, ivory)
        b.box(dx, h + 0.87, dz + s * 0.51, 0.61, 0.88, 0.05, metal)
        b.box(dx, h + 0.87, dz + s * 0.55, 0.07, 0.88, 0.05, gold)
        b.cyl(dx, h + 1.84, dz, 0.03, 1.02, 0.88, cap, 4, PI / 4)
      }
  })
}
function curtain(b, x1, z1, x2, z2, h) {
  const w = Math.hypot(x2 - x1, z2 - z1)
  const facing = Math.atan2(z1 - z2, x2 - x1)
  const flip = (x1 + x2) * sin(facing) + (z1 + z2) * cos(facing) < 0
  b.at((x1 + x2) / 2, 2.36, (z1 + z2) / 2, facing + (flip ? PI : 0), () => {
    b.box(0, h / 2, 0, w, h, 1.37, stone)
    b.box(0, 0.76, 0, w, 1.6, 2, base)
    b.box(0, 1.61, 0, w, 0.19, 2.12, ivory)
    b.box(0, h - 0.66, 0, w, 0.27, 1.5, base)
    b.box(0, h - 0.36, 0, w, 0.34, 1.7, plaster)
    b.box(0, h - 0.1, 0, w, 0.21, 1.92, rim)
    blocks(b, 0, 1.75, 0.682, w, h - 2.35, Math.floor(w * 3))
    for (let i = -w / 2 + 0.44; i < w / 2; i += 2.8) {
      b.box(i, h - 2.13, 0.688, 0.21, 0.93, 0.08, metal)
      b.box(i, h - 1, 0.75, 0.29, 0.76, 0.25, ivory)
    }
    battlements(b, 0, h, 0.52, w)
  })
}
function portal(b) {
  arch(b, 0, 5.03, 1.03, 5.35, 6.55, 0.29, stone)
  arch(b, 0, 5.03, 1.34, 4.83, 6.22, 0.18, rim)
  arch(b, 0, 5.03, 1.53, 4.37, 5.97, 0.17, cap)
  arch(b, 0, 5.03, 1.72, 4.02, 5.75, 0.08, oak)
  for (let i = -6; i <= 6; i++) {
    const v = i * 0.3,
      h = 3.72 + sqrt(4 - v * v)
    b.box(v, 5.03 + h / 2, 1.804, 0.029, h, 0.03, 0x371e27)
  }
  for (const s of [-1, 1]) {
    b.box(s * 1, 7.15, 1.85, 0.86, 0.12, 0.13, gold, 0, 0, PI / 4)
    for (const dy of [5.42, 6.48, 8.42, 9.36]) b.box(s * 1.04, dy, 1.84, 1.85, 0.11, 0.11, metal)
    b.ring(s * 0.32, 7.32, 1.91, 0.145, 0.04, gold)
    banner(b, s * 3.46, 11.56, 1.56, 1.22, 4.38)
  }
  for (let i = 0; i < 4; i++)
    b.box(0, 4.55 + i * 0.15, 2.85 - i * 0.22, 6.5 - i * 0.36, 0.19, 3 - i * 0.42, ivory)
}
function bridge(b) {
  b.at(0, 0, 0, -PI / 2, () => {
    // Local x runs along +z, with the largest arch over the navigation channel.
    for (const [x0, x1, y0, y1, spring, rise] of [
      [18, 31, 4.55, 6.36, 1.15, 2.55],
      [32, 54, 6.36, 6.36, 0.66, 4.56],
      [55, 65, 6.36, 6.36, 1.36, 3.85],
    ]) {
      const w = x1 - x0,
        angle = Math.atan2(y1 - y0, w)
      b.at((x0 + x1) * 0.5, 0, 0, 0, () =>
        archway(b, w, Math.min(y0, y1) - 0.22, 4.8, rise, spring, stone, ivory),
      )
      if (y0 !== y1) {
        for (const side of [-2.4, 2.4])
          b.tri([x0, y0 - 0.22, side], [x1, y0 - 0.22, side], [x1, y1 - 0.22, side], stone)
      }
      b.at(
        (x0 + x1) * 0.5,
        (y0 + y1) * 0.5,
        0,
        0,
        () => {
          const len = Math.hypot(w, y0 - y1)
          b.box(0, -0.16, 0, len + 1, 0.38, 5.24, ivory)
          for (const side of [-1, 1]) {
            b.box(0, 0.19, side * 2.28, len + 0.5, 0.51, 0.37, stone)
            b.box(0, 0.52, side * 2.28, len + 0.5, 0.16, 0.5, rim)
            for (let i = -len / 2 + 0.6; i < len / 2; i += 2.45)
              b.box(i, 0.46, side * 2.28, 0.42, 0.93, 0.56, plaster)
          }
        },
        0,
        angle,
      )
    }
    b.box(70.75, 3.06, 0, 10.84, 6.46, 4.89, stone)
    b.box(71, 6.28, 0, 11.32, 0.22, 5.28, ivory)
    for (const s of [-1, 1]) {
      b.box(70.8, 6.51, s * 2.28, 11.29, 0.48, 0.39, stone)
      b.box(70.8, 6.84, s * 2.28, 11.29, 0.19, 0.46, rim)
    }
    for (const x of [17.6, 31.5, 54.5, 65.4]) {
      const h = x < 19 ? 4.55 : 6.36
      b.box(x, h * 0.5 - 0.35, 0, 1.1, h + 0.7, 4.86, stone)
      for (const s of [-1, 1]) {
        b.cyl(x, 0.5, s * 2, 1, 1.25, 2, base, 8)
        b.box(x, h * 0.5 + 0.55, s * 2.3, 0.99, h + 1.21, 1.05, stone)
        b.box(x, h + 1.13, s * 2.3, 1.09, 0.17, 1.13, rim)
        b.cyl(x, h + 1.51, s * 2.3, 0.14, 0.64, 0.66, blue, 4, PI / 4)
        b.rock(x, h + 1.93, s * 2.3, 0.17, 0.2, 0.17, gold)
      }
    }
  })
}
export function buildCastle(parent) {
  const b = new Batch()
  for (const s of [-1, 1]) {
    curtain(b, 4.5 * s, 16, 12.85 * s, 11, 5.94)
    curtain(b, s * 12.85, 11, s * 16, 0, 6.89)
    curtain(b, 16 * s, 0, 12.85 * s, -11.3, 6.98)
    curtain(b, 12.85 * s, -11.3, s * 5.8, -15.1, 7.1)
    tower(b, s * 12.85, 11, 2.54, 2.68, s === 1 ? 11.8 : 9.08, s === 1 ? 6.74 : 0, true)
    tower(b, s * 16, 0, 2.53, 2.3, s === 1 ? 10.2 : 13.7, s === 1 ? 0 : 7.88, true)
    tower(b, s * 12.85, -11.3, 2.64, 2.76, s === 1 ? 11 : 16.9, 7.7, true)
    tower(b, s * 5.8, -15.1, 1.97, 2.72, 9.47, 0)
    tower(b, s * 4.55, 16, 2.26, 2.45, 10.77, 5.42, true)
    house(b, s * 9, -3.43, 4.48, 5.6, 11, 7.36, 2.7)
  }
  curtain(b, 5.8, -15.1, -5.8, -15.1, 7.3)
  b.at(0, 4.48, 16, 0, () => {
    archway(b, 5.48, 5.55, 3, 2.28, 2.34, stone, ivory)
    b.box(0, 5.63, 0, 6.4, 0.32, 3.49, ivory)
    battlements(b, 0, 5.79, 1.22, 6.11)
    for (const s of [-1, 1]) {
      b.box(s * 2.99, 1.12, 0, 0.53, 2.44, 3, stone)
      banner(b, s * 2.31, 5.43, 1.72, 0.76, 1.72)
    }
    b.box(0, 5.1, 1.65, 0.98, 0.98, 0.19, red, 0, 0, PI / 4)
    crest(b, 0, 5.04, 1.79, 1)
  })
  house(b, 0, -5, 4.5, 12, 12, 11.7, 3.72)
  house(b, 0, -6.2, 17.45, 8.48, 7.21, 6.5, 3.16)
  for (const s of [-1, 1]) {
    tower(b, s * 5.41, -0.01, 1.33, 4.8, 12.52, 5.32)
    tower(b, s * 3.92, -3.28, 1.24, 16.17, 8.49, 4.35, true)
    tower(b, s * 4.37, -10.35, 2, 10.5, s > 0 ? 13 : 10.6, 6.28, true)
    banner(b, s * 2.16, 23.06, -2.35, 1.19, 3.55)
  }
  tower(b, -0.62, -7.52, 2.41, 22.54, 5.68, 6.5, true)
  tower(b, 10, -6, 2.92, 10.25, 12.54, 0)
  for (let i = 0; i < 8; i++)
    b.at(10, 22.94, -6, (i * PI) / 4, () => {
      b.cyl(0, 0.55, 2.73, 0.09, 0.13, 1.27, gold, 8)
      b.rock(0, 1.23, 2.73, 0.137, 0.16, 0.137, gold, 1)
    })
  b.ring(10, 23.92, -6, 2.725, 0.058, gold, 0, PI / 2)
  portal(b)
  bridge(b)
  b.finish(parent)
}

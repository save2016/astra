import { T, Batch, PI, tau, sin, cos, abs, rand, pick, tint } from './model.js'
const green = [0x5c9643, 0x8fb435, 0xa7bc43, 0x438942, 0x568d2c, 0x388459]
const rocks = [0x928678, 0xa2a094, 0x756f68, 0xd4c1a4, 0x748285]
const bark = 0x67432f,
  peach = [0xf09636, 0xdb5823, 0xefbd48],
  rose = [0xf78079, 0xf486a2, 0xffbea3]
function tree(b, x, y, z, h, form = 0, color) {
  b.cyl(x, y + h * 0.21, z, h * 0.027, h * 0.049, h * 0.47, bark, 6)
  if (form === 0) {
    const c = color || pick([0x205f4c, 0x155844, 0x337349, 0x33864f])
    for (let j = 0; j < 3; j++)
      b.cyl(
        x,
        y + h * (0.395 + j * 0.18),
        z,
        0,
        h * (0.215 - 0.042 * j),
        h * 0.476,
        tint(c, 0.76 + j * 0.18),
        7,
        j,
      )
  } else if (form === 1) {
    b.rock(x, y + h * 0.56, z, h * 0.133, h * 0.51, h * 0.133, color || 0x226442, 1, rand(0, 6))
  } else {
    const c = color || pick(green)
    for (let i = 0; i < 6; i++) {
      const a = i * 2.4,
        r = i ? rand(0.145, 0.24) * h : 0,
        d = rand(0.18, 0.26) * h,
        u = x + r * cos(a),
        v = z + r * sin(a),
        cy = y + h * (i ? 0.48 + 0.054 * i : 0.79)
      if (i > 0 && i < 4) b.beam([x, y + h * 0.275, z], [u, cy, v], h * 0.035, bark)
      b.rock(u, cy, v, d, d * 1.05, d, tint(c, i ? 0.66 + 0.078 * i : 1.1), i ? 0 : 1, a)
    }
  }
}
function strip(b, inner, outer, colors) {
  for (let j = 0; j < inner.length; j++) {
    const i = (j + 1) % inner.length,
      c = pick(colors)
    b.tri(inner[j], outer[j], inner[i], c)
    b.tri(inner[i], outer[j], outer[i], tint(c, rand(0.9, 1.06)))
  }
}
function ring(n, fn) {
  return Array.from({ length: n }, (_, i) => {
    const a = (tau * i) / n,
      [r, h] = fn(a)
    return [r * sin(a), h, r * cos(a)]
  })
}
function cottage(b, x, y, z, yaw, s) {
  b.at(x, y, z, yaw, () => {
    b.box(0, s, 0, 2.5 * s, s * 2, 2 * s, 0xffdcaa)
    b.box(0.67 * s, 2.58 * s, 0, 0.34 * s, 1.8 * s, 0.35 * s, 0xfdf3d2)
    const c = pick([0xa53725, 0xbe5132, 0xe4833d, 0x376183])
    for (const m of [-1, 1]) {
      b.tri([-1.25 * s, 2 * s, m * s], [1.25 * s, 2 * s, m * s], [0, 3.17 * s, m * s], 0xffe0a5)
      b.box(0.73 * s * m, 2.52 * s, 0, 2 * s, 0.18 * s, 2.59 * s, c, 0, 0, -m * 0.72)
      b.box(0.75 * s * m, 1.3 * s, 1.05 * s, 0.43 * s, 0.56 * s, 0.11 * s, 0x284254)
      b.box(1.24 * s * m, 1.21 * s, 0, 0.12 * s, 0.65 * s, 0.52 * s, 0x51352e)
    }
    b.box(0, 0.64 * s, 1.05 * s, 0.62 * s, 1.26 * s, 0.12 * s, 0x834c37)
  })
}
export function landscape(parent) {
  const far = new Batch()
  const n = 200
  let prev = ring(n, () => [123, -6])
  const peak = (a) => 32 + sin(a * 7) * 7 + cos(a * 17 + 0.61) * 8 + sin(a * 31) * 4 + 5 * sin(a * 46)
  for (let i = 0; i < 5; i++) {
    const next = ring(n, (a) => [
      132 + i * 10 + rand(-5, 5),
      i === 4 ? -5 : peak(a) * (0.22 + i * 0.265) + rand(-4, 4),
    ])
    for (let j = 0; j < n; j++) {
      const k = (j + 1) % n,
        p = prev[j],
        q = next[j],
        r = prev[k],
        s = next[k]
      const color = (y) =>
        y > 29 + rand(-4, 4)
          ? pick([0xe1eff5, 0xfef9ef, 0xfff1d4])
          : pick([0x66809b, 0x526d8e, 0x8794a4, 0x516783])
      far.tri(p, q, r, color((p[1] + q[1] + r[1]) / 3))
      far.tri(q, s, r, color((q[1] + s[1] + r[1]) / 3))
    }
    prev = next
  }
  prev = ring(n, () => [75, -2])
  for (let i = 0; i < 4; i++) {
    const next = ring(n, (a) => [
      86 + 11 * i + rand(-5, 5),
      i === 3 ? -0.4 : (i + 1) * (5.6 + 2 * sin(a * 9) + 1.6 * cos(17 * a)) + rand(-1, 2),
    ])
    strip(far, prev, next, [0x2c6860, 0x357257, 0x49795e, 0x638652])
    for (const [x, y, z] of next) {
      const h = rand(2, 6.5)
      far.cyl(x, y + h * 0.33, z, 0, h * 0.43, h, pick([0x1d5957, 0x246058, 0x266850]), 5)
    }
    prev = next
  }
  far.finish(parent, false, false)
  const out = new Batch(),
    m = 180
  const hills = (a) => 5 + 3.3 * cos(7 * a) + sin(a * 14)
  const edge = (a) => 64 + 2.2 * sin(8 * a) + cos(19 * a)
  prev = ring(m, (a) => [edge(a) - 2, -2])
  for (let i = 0; i < 5; i++) {
    const next = ring(m, (a) => [
      edge(a) + [0, 2, 8, 16, 28][i],
      i === 0 ? 0.34 : i === 1 ? 1.32 : i === 2 ? hills(a) + 1.5 : i === 3 ? hills(a + 0.21) + 2 : 1,
    ])
    strip(out, prev, next, i === 0 ? rocks : i === 1 ? [0xacc761, 0xacc860] : [0x83a844, 0x92b548, 0x9ebf4a])
    if (i === 2 || i === 3)
      for (let j = 0; j < m; j++) {
        const [x, y, z] = next[j]
        if (abs(x) < 5 && z > 0) continue
        if (i === 2 && j % 4 === 1 && rand() > 0.23)
          cottage(out, x, y - 0.85, z, PI + (j * tau) / m, rand(1.05, 1.92))
        else tree(out, x, y - 1.27, z, rand(4, 10), rand() > 0.86 ? 2 : 0, rand() > 0.88 ? pick(peach) : null)
      }
    if (i === 0)
      for (const [x, y, z] of next)
        out.rock(x, y - 0.5, z, rand(1, 3.1), rand(0.5, 1.6), rand(1, 3), pick(rocks), 0, rand(0, tau))
    prev = next
  }
  out.finish(parent, false)
  const b = new Batch()
  // Shore, terraces and a level courtyard.
  const r = (a) => 24.8 + 1.18 * cos(9 * a) + sin(5 * a + 0.7)
  prev = ring(112, (a) => [r(a) + 0.81, -1])
  for (let i = 0; i < 6; i++) {
    const next = ring(112, (a) => [
      [r(a), r(a) - 1.7, 20.5, 18, 16.5, 13.1][i],
      [0.23, 0.83, 1.86, 2.74, 3.66, 4.44][i],
    ])
    strip(
      b,
      next,
      prev,
      i === 0 ? rocks : i === 1 ? [0x97b838, 0xbbc457, 0x9dab42] : [0x7fa642, 0x86af41, 0x88ad35],
    )
    prev = next
  }
  b.cyl(0, 3.01, 0, 14.06, 16.5, 2.915, 0xa0ac55, 48)
  b.cyl(0, 3.55, 0, 13.85, 14.16, 1.89, 0xe7c999, 64)
  b.box(0, 4.349, 12, 9.25, 0.3, 9.25, 0xdabc92)
  for (let i = 0; i < 218; i++) {
    const a = rand(0, tau),
      rad = r(a) + rand(-1.6, 0.91),
      d = rand(0.35, 1.62),
      x = rad * sin(a),
      z = rad * cos(a)
    b.rock(x, rand(-0.35, 0.27), z, d * 1.33, d * rand(0.52, 1.41), d, pick(rocks), 0, a, rand(-0.3, 0.3))
  }
  for (let i = 0; i < 122; i++) {
    const a = rand(0, tau),
      rad = rand(18.34, 22.76),
      x = rad * sin(a),
      z = rad * cos(a)
    if (abs(x) < 3.4 && z > 0) continue
    const t = rand()
    if (t < 0.49)
      b.rock(x, (23 - rad) * 0.414 + 0.65, z, rand(0.5, 1.52), rand(0.71, 1.41), 1.18, pick(green), 1, a)
    else
      tree(
        b,
        x,
        (23 - rad) * 0.404 + 0.23,
        z,
        rand(2.4, 6.57),
        t < 0.62 ? 0 : t < 0.74 ? 1 : 2,
        t > 0.93 ? pick(peach) : null,
      )
  }
  for (let i = 0; i < 152; i++) {
    const a = rand(0, tau),
      radius = r(a) - rand(0.52, 3.35),
      x = radius * sin(a),
      z = radius * cos(a)
    const y = (r(a) - radius) * 0.288 + 0.14,
      c = pick([0xffda52, 0xffefe2, 0xe7543c])
    for (let j = 0; j < 4; j++)
      b.rock(x + rand(-0.4, 0.4), y + rand(0.07, 0.36), z + rand(-0.5, 0.5), 0.127, 0.14, 0.127, c)
  }
  // Small jetty and lily beds.
  b.at(-8, 0, 23, -0.34, () => {
    for (let j = 0; j < 16; j++)
      b.box(0, 0.61, j * 0.43, 2.41, 0.19, 0.41, pick([0xb4663c, 0xa65a32, 0xbe7941]))
    for (const i of [-1, 1])
      for (const z of [1, 3.6, 6.36]) b.cyl(i * 1.06, 0.37, z, 0.13, 0.16, 1.66, bark, 9)
  })
  for (let i = 0; i < 42; i++) {
    const a = rand(0, tau),
      d = r(a) + rand(1.9, 5.6)
    for (let j = 0; j < 10; j++) {
      const x = d * sin(a) + rand(-1, 1),
        z = d * cos(a) + rand(-1, 1),
        sz = rand(0.15, 0.46)
      b.cyl(x, 0.038, z, sz, sz, 0.04, pick(green), 9, a)
      if (j === 1) b.rock(x, 0.14, z, 0.19, 0.161, 0.18, 0xff9a9c, 1)
    }
  }
  b.finish(parent)
}
export function garden(parent) {
  const b = new Batch(),
    y = 4.5,
    z = 8.28
  for (let j = 0; j < 12; j++) {
    for (let i = -5; i <= 5; i++) {
      if (j > 8 && abs(i) > 3) continue
      b.box(
        i * 1.59,
        y - 0.027,
        2.46 + j * 1.12,
        1.577,
        0.062,
        1.108,
        pick([0xe9cda8, 0xedd1a8, 0xf2d9b7, 0xe6c59e]),
      )
    }
  }
  for (const s of [-1, 1]) {
    b.box(s * 2.4, y + 0.022, 8.61, 0.14, 0.035, 13.65, 0x9e694d)
    for (const dz of [5.23, 11.67]) {
      const x = s * 6.08
      b.box(x, y + 0.21, dz, 5, 0.43, 3.59, 0xcaa67b)
      b.box(x, y + 0.42, dz, 5.14, 0.17, 3.72, 0xffe4b2)
      b.box(x, y + 0.59, dz, 4.8, 0.31, 3.38, 0x67942d)
      tree(b, x + 0.59 * s, y + 0.58, dz, 5.1, 2, dz > 6 ? pick(rose) : 0x84a62d)
      for (const dx of [-1, 1]) tree(b, x + dx * 1.93, y + 0.69, dz, 3.71, 1)
      for (let i = 0; i < 40; i++) {
        const u = x + rand(-2.1, 2.1),
          v = dz + rand(-1.41, 1.41)
        b.rock(u, 5.37, v, 0.29, 0.28, 0.26, pick(green), 1)
        b.rock(u, 5.61, v, 0.131, 0.16, 0.15, pick([0xff3e43, 0xff7fac, 0xffdf3f, 0xfff8c0]))
      }
    }
  }
  b.at(0, y, z, 0, () => {
    for (const [r, h, c] of [
      [3.47, 0.046, 0x9a7049],
      [3.37, 0.062, 0xffe6ba],
      [3.18, 0.081, 0x6baab1],
      [2.93, 0.1, 0xfce2b1],
      [2.5, 0.23, 0xc99c67],
      [2.26, 0.56, 0xe9c38b],
      [2.32, 0.67, 0xffe3b0],
      [2.12, 0.7, 0x4fbfc6],
    ])
      b.cyl(0, h / 2, 0, r, r, h, c, 32)
    for (const [h, bot, top, dh, c] of [
      [1.18, 0.54, 0.24, 1.12, 0xffdc9f],
      [1.73, 0.25, 1.12, 0.5, 0xf2c280],
      [2.02, 1.18, 1.18, 0.15, 0xffe1a1],
      [2.11, 1.04, 1.04, 0.05, 0x50cace],
      [2.39, 0.25, 0.14, 0.6, 0xffdf9b],
      [2.73, 0.11, 0.43, 0.19, 0xffbd46],
    ])
      b.cyl(0, h, 0, top, bot, dh, c, 16)
    for (let i = 0; i < 8; i++)
      b.at(0, 0, 0, (i * PI) / 4, () => {
        let prev
        for (let j = 0; j <= 12; j++) {
          const u = j / 12,
            next = [0, 2.09 + u * 0.59 - u * u * 1.97, 1 + u * 0.81]
          if (j) b.unlit(() => b.beam(prev, next, 0.046, 0xd2faff))
          prev = next
        }
        b.rock(0, 0.71, 1.84, 0.12, 0.067, 0.105, 0xb3f7f4)
      })
  })
  b.finish(parent)
  const g = new T.BufferGeometry(),
    count = 288
  const attr = new T.BufferAttribute(new Float32Array(count * 3), 3)
  g.setAttribute('position', attr)
  const drops = new T.Points(
    g,
    new T.PointsMaterial({ color: 0xdffeff, size: 0.054, transparent: true, opacity: 0.84 }),
  )
  drops.frustumCulled = false
  parent.add(drops)
  return (t) => {
    for (let i = 0; i < count; i++) {
      const a = (i * PI) / 4,
        u = (i * 0.0713 + t * 1.32) % 1,
        top = i < 96
      const rad = top ? 0.9 * u : 1 + u * 0.81 + 0.065 * sin(32 * i + u)
      attr.setXYZ(
        i,
        cos(a) * rad,
        y + (top ? 2.79 + 3.17 * u - 3.83 * u * u : 2.09 + 0.59 * u - 1.97 * u * u) + 0.06 * cos(i),
        z + sin(a) * rad,
      )
    }
    attr.needsUpdate = true
  }
}

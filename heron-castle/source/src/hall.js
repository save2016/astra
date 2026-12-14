import { T, Batch, PI, tau, sin, cos, abs, rand, tint, arch, lightSprite, spriteMap } from './model.js'
const cream = 0xe5bd86,
  bone = 0xffdea7,
  umber = 0x804936,
  stone = 0xad7756,
  bronze = 0xb26722,
  gold = 0xffb547,
  bright = 0xffe597
const night = 0x1a2648,
  blue = 0x184466,
  navy = 0x0d1b33,
  red = 0xa10e2a,
  velvet = 0x650d29,
  ruby = 0xdb2440
const glass = [0x4895d0, 0x294e96, 0x62bfe0, 0xcfeee5, 0xfac268, 0xd7324b, 0xfb7d56]
function rose(b, x, y, z, r) {
  b.at(x, y, z, 0, () => {
    for (const [k, t, c] of [
      [1.11, 0.067, cream],
      [1.042, 0.032, bronze],
      [1, 0.051, night],
      [0.88, 0.024, gold],
      [0.58, 0.028, navy],
      [0.305, 0.021, night],
      [0.22, 0.013, bronze],
    ]) {
      b.ring(0, 0, 0, k * r, t * r, c, 0, 0, 48)
    }
    for (let i = 0; i < 16; i++) {
      const a = (tau * i) / 16,
        d = tau / 16
      const pt = (u, v = 0) => [r * u * cos(a + d * v), r * u * sin(a + d * v), -0.032]
      b.unlit(() => {
        b.tri([0, 0, -0.043], pt(0.22), pt(0.22, 1), i % 2 === 0 ? bright : 0xffab41)
        b.tri(pt(0.22), pt(0.22, 1), pt(0.49, 0.5), 0xffe49c)
        b.tri(pt(0.22), pt(0.49, 0.5), pt(0.58), glass[i % 2 ? 5 : 6])
        b.tri(pt(0.49, 0.5), pt(0.22, 1), pt(0.58, 1), glass[i % 2 ? 6 : 5])
        b.tri(pt(0.58), pt(0.49, 0.5), pt(0.58, 1), glass[1])
        b.tri(pt(0.58), pt(0.58, 1), pt(0.88, 0.5), glass[i % 2 ? 2 : 3])
        b.tri(pt(0.58), pt(0.88, 0.5), pt(0.87), glass[1])
        b.tri(pt(0.58, 1), pt(0.88, 0.5), pt(0.87, 1), glass[0])
        b.quad(pt(0.87), pt(0.87, 1), pt(1, 1), pt(1), glass[i % 2 ? 5 : 4])
      })
      b.beam(pt(0.21), pt(1), r * 0.019, night)
      b.beam(pt(0.565), pt(0.86, 0.5), r * 0.015, night)
      b.beam(pt(0.565, 1), pt(0.86, 0.5), r * 0.015, night)
      b.rock(...pt(0.934, 0.5), r * 0.048, r * 0.048, r * 0.083, gold)
    }
  })
}
function stained(b, x, y, z, w, h) {
  b.at(x, y, z, 0, () => {
    arch(b, 0, -0.09, 0, w + 0.46, h + 0.32, 0.21, cream, w * 0.78)
    arch(b, 0, 0, 0.21, w, h, 0.13, night, w * 0.78)
    b.unlit(() => arch(b, 0, 0.12, 0.36, w - 0.17, h - 0.29, 0.014, 0x2867a5, w * 0.8))
    const high = h - 0.87 * w
    for (let i = 0; i < 3; i++) {
      const px = (i - 1) * w * 0.292
      arch(b, px, 0.1, 0.41, w * 0.306, high, 0.025, night, w * 0.27)
      b.unlit(() => arch(b, px, 0.18, 0.44, w * 0.245, high - 0.18, 0.015, 0x82ccdc, w * 0.245))
      for (let k = 0; k < 6; k++) {
        const u = px,
          v = ((k + 0.59) * (high - 0.18)) / 6,
          r = w * 0.113,
          d = (high - 0.35) / 12
        b.unlit(() =>
          b.quad(
            [u - r, v, 0.47],
            [u, v - d, 0.47],
            [u + r, v, 0.47],
            [u, v + d, 0.47],
            i === 1 ? glass[k % 2 ? 5 : 4] : glass[k % 2 ? 1 : 3],
          ),
        )
        b.box(px, v + d, 0.489, w * 0.277, 0.052, 0.03, night)
      }
    }
    rose(b, 0, high + w * 0.27, 0.56, w * 0.24)
    b.box(0, 0.035, 0.38, w + 0.68, 0.23, 0.72, cream)
  })
}
function tapestry(b, x, y, z, w, h) {
  b.at(x, y, z, 0, () => {
    b.box(0, 0, 0, w + 0.53, 0.096, 0.14, gold)
    for (let i = 0; i < 12; i++) {
      const u = ((i - 5.5) * w) / 12
      b.box(u, -h * 0.5, 0, w / 11.67, h, 0.09, tint(red, 0.82 + 0.16 * cos(i * 2.1)))
    }
    const pt = (x, y, z = 0.102) => [x * w, y * w - h * 0.44, z]
    for (const s of [-1, 1]) {
      b.box(s * w * 0.448, -h * 0.5, 0.07, 0.049, h, 0.039, gold)
      b.tri([0, -h - 0.63, 0], [s * w * 0.5, -h, 0], [0, -h + 0.02, 0], red)
      b.beam([0, -h - 0.55, 0.068], [s * w * 0.45, -h + 0.02, 0.068], 0.045, gold)
      b.rock(s * (w * 0.5 + 0.31), 0, 0, 0.12, 0.12, 0.12, gold, 1)
      b.tri(pt(0.02 * s, 0.02), pt(0.38 * s, 0.23), pt(0.14 * s, -0.15), gold)
      b.tri(pt(0.04 * s, -0.05), pt(0.29 * s, -0.015), pt(0.08 * s, -0.26), bright)
    }
    b.quad(pt(0, -0.4), pt(0.08, 0), pt(0, 0.34), pt(-0.08, 0), gold)
    b.box(0, -h * 0.44 + 0.48 * w, 0.114, w * 0.111, w * 0.111, 0.03, bright, 0, 0, PI / 4)
    b.box(0, -h * 0.44 - 0.51 * w, 0.114, w * 0.061, w * 0.061, 0.03, bright, 0, 0, PI / 4)
  })
}
function candle(b, x, y, z) {
  b.cyl(x, y, z, 0.064, 0.074, 0.39, 0xffdead, 8)
  b.cyl(x, y - 0.19, z, 0.131, 0.107, 0.092, bronze, 8)
  b.unlit(() => {
    b.rock(x, y + 0.28, z, 0.063, 0.16, 0.064, 0xffaf3a, 1)
    b.rock(x, y + 0.25, z, 0.069, 0.088, 0.069, 0xfff6c1, 1)
  })
}
function chandelier(b, x, y, z, r) {
  b.at(x, y, z, 0, () => {
    b.cyl(0, (14.7 - y) * 0.5, 0, 0.031, 0.041, 14.7 - y, bronze, 8)
    b.ring(0, 0, 0, r, 0.087, bronze, 0, PI / 2, 32)
    b.ring(0, 0.106, 0, r, 0.023, gold, 0, PI / 2, 32)
    for (let i = 0; i < 12; i++)
      b.at(0, 0, 0, (i * PI) / 6, () => {
        if (i % 3 === 0) b.beam([0, 2.1, 0], [0, 0, r], 0.041, gold)
        b.rock(0, -0.18, r, 0.067, 0.19, 0.067, gold, 1)
        candle(b, 0, 0.24, r)
      })
    b.cyl(0, 0.29, 0, 0.12, 0.36, 0.89, gold, 8)
    b.rock(0, -0.26, 0, 0.138, 0.32, 0.14, bright, 1)
  })
}
function throne(b) {
  for (let i = 0; i < 4; i++) {
    b.box(0, 0.117 + 0.235 * i, -7.72, 7.72 - i * 0.69, 0.238, 5.66 - i * 0.58, cream)
    b.box(0, 0.213 + 0.235 * i, -7.72, 7.77 - i * 0.69, 0.047, 5.69 - i * 0.58, gold)
    b.box(0, 0.131 + 0.235 * i, -6.274 - i * 0.29, 3.27, 0.24, 2.84, red)
  }
  b.at(0, 0.95, -7.61, 0, () => {
    b.box(0, 0.42, 0, 2.21, 0.87, 1.57, bronze)
    b.box(0, 0.91, 0, 2.33, 0.23, 1.68, gold)
    b.box(0, 1.086, 0.07, 1.87, 0.18, 1.46, red)
    arch(b, 0, 0.97, -0.86, 2.23, 3.31, 0.31, gold, 1.31)
    arch(b, 0, 1.04, -0.52, 1.85, 2.93, 0.11, velvet, 1.15)
    arch(b, 0, 1.14, -0.41, 1.63, 2.62, 0.11, red, 1.06)
    for (let j = 0; j < 6; j++)
      for (let i = 0; i < 3; i++) {
        b.rock((i - 1) * 0.44 + (j % 2 ? -0.12 : 0.12), 1.42 + j * 0.32, -0.273, 0.046, 0.046, 0.046, gold)
      }
    for (const s of [-1, 1]) {
      b.box(s * 1.02, 0.87, 0.72, 0.236, 1.73, 0.3, gold)
      b.box(s * 1.02, 1.62, 0, 0.38, 0.23, 1.87, gold)
      b.rock(s * 1.02, 1.82, 0.76, 0.19, 0.19, 0.19, bright, 1)
      b.cyl(s * 1.04, 1.96, -0.73, 0.128, 0.15, 3.91, bronze, 8)
      b.cyl(s * 1.04, 4.16, -0.73, 0, 0.19, 0.67, gold, 8)
      b.rock(s * 1.04, 3.89, -0.73, 0.19, 0.21, 0.19, bright, 1)
    }
    b.rock(0, 4.27, -0.65, 0.326, 0.49, 0.19, bright, 1)
    b.rock(0, 4.27, -0.49, 0.16, 0.285, 0.09, ruby, 1)
  })
}
function column(b, x, z) {
  for (const [y, t, bot, top, c] of [
    [0.29, 0.58, 0.71, 0.71, stone],
    [0.67, 0.21, 0.67, 0.58, cream],
    [0.93, 0.31, 0.47, 0.47, bronze],
    [4.32, 6.51, 0.45, 0.36, bone],
    [7.65, 0.28, 0.43, 0.55, gold],
    [7.92, 0.33, 0.55, 0.77, cream],
    [8.18, 0.21, 0.81, 0.81, stone],
  ]) {
    b.cyl(x, y, z, top, bot, t, c, 10)
  }
  for (let i = 0; i < 8; i++) {
    const a = (tau * i) / 8
    b.beam(
      [x + 0.449 * cos(a), 1, z + 0.449 * sin(a)],
      [x + 0.36 * cos(a), 7.52, z + 0.36 * sin(a)],
      0.051,
      gold,
    )
  }
}
function ribs(b, z) {
  for (const s of [-1, 1]) {
    let prev = [s * 5.8, 8.1, z]
    for (let j = 1; j <= 16; j++) {
      const a = (j * PI) / 32,
        p = [5.8 * s * cos(a), 8.1 + 5.37 * sin(a), z]
      b.beam(prev, p, 0.34, stone, 0.49)
      b.beam([prev[0], prev[1] - 0.19, z], [p[0], p[1] - 0.19, z], 0.098, gold, 0.55)
      prev = p
    }
  }
}
function shell(b) {
  b.box(0, -0.19, 0, 16, 0.32, 22, night)
  for (let j = -7; j <= 7; j++)
    for (let i = -5; i <= 5; i++)
      b.box(i * 1.46, -0.071, j * 1.46, 1.447, 0.14, 1.447, (i + j) % 2 ? 0xbeb59e : 0xe8d9be)
  b.box(0, 0.03, 2.5, 3.3, 0.066, 15, velvet)
  b.box(0, 0.043, 2.5, 2.88, 0.062, 15, red)
  for (const s of [-1, 1]) {
    for (const x of [1.28, 1.54]) b.box(s * x, 0.078, 2.5, 0.047, 0.01, 15, gold)
    for (let j = -7; j <= 15; j++) b.box(s * 1.413, 0.078, j * 0.643, 0.114, 0.01, 0.114, gold, PI / 4)
    b.box(7.58 * s, 7.295, 0, 0.68, 14.6, 21, stone)
    b.box(0, 7.31, 10.37 * s, 15.8, 14.6, 0.74, 0xc39165)
    for (const [y, h, c] of [
      [0.94, 1.8, umber],
      [1.92, 0.14, gold],
      [9.63, 0.4, bronze],
      [9.94, 0.18, gold],
      [12.6, 0.56, cream],
    ]) {
      b.box(s * 7.12, y, 0, 0.47, h, 20.2, c)
      b.box(0, y, s * 9.86, 14.5, h, 0.51, c)
    }
    for (const z of [-9.6, -4.8, 0, 4.8, 9.6]) {
      column(b, s * 5.8, z)
      b.box(7.12 * s, 6.26, z, 0.51, 12.49, 0.66, cream)
    }
    for (const z of [-7.2, -2.4, 2.4, 7.2]) {
      b.at(s * 7.23, 0, z, (-s * PI) / 2, () => stained(b, 0, 2.31, 0, 2.91, 6.61))
    }
    tapestry(b, s * 3.74, 10.1, -9.36, 2.21, 6.38)
    b.at(s * 4.1, 0, 9.3, PI, () => tapestry(b, 0, 9, 0, 2.34, 5.93))
  }
  for (const z of [-9.6, -4.8, 0, 4.8, 9.6]) ribs(b, z)
  for (let j = 0; j < 32; j++) {
    const p = (i, z) => [6.24 * cos((i * PI) / 32), 8.1 + 5.71 * sin((i * PI) / 32), z]
    b.quad(p(j, -10), p(j + 1, -10), p(j + 1, 10), p(j, 10), j % 2 ? night : blue)
  }
  b.box(0, 14, 0, 15, 0.31, 21, night)
  arch(b, 0, 1, -9.98, 6.09, 11.24, 0.36, bronze)
  arch(b, 0, 1, -9.57, 5.67, 11.04, 0.23, night)
  rose(b, 0, 8.46, -9.02, 2.31)
  b.at(0, 0, 9.98, PI, () => {
    arch(b, 0, 0, 0, 5.38, 7.64, 0.44, bone)
    arch(b, 0, 0, 0.48, 4.84, 7.31, 0.24, bronze)
    arch(b, 0, 0, 0.73, 4.59, 7.19, 0.08, umber)
    for (const i of [-1, 1]) {
      b.box(i * 0.06, 3.23, 0.86, 0.08, 6.49, 0.07, bronze)
      b.ring(i * 0.42, 1.72, 0.91, 0.16, 0.06, gold)
    }
    rose(b, 0, 5.38, 1, 1.1)
  })
}
export function royalHall() {
  const scene = new T.Scene(),
    b = new Batch()
  shell(b)
  throne(b)
  const lights = []
  for (const z of [-3.97, 3.98]) {
    chandelier(b, 0, 8.79, z, 1.48)
    const l = new T.PointLight(0xffaf59, 62, 16, 1.8)
    l.position.set(0, 8.13, z)
    scene.add(l)
    lightSprite(scene, 0, 9.18, z, 6, 0xffb255, 0.41)
  }
  for (const s of [-1, 1])
    for (const z of [-5.1, 0.36, 5.16]) {
      const x = s * 4.01
      b.cyl(x, 0.97, z, 0.063, 0.135, 1.84, bronze, 10)
      b.cyl(x, 0.17, z, 0.16, 0.46, 0.33, gold, 10)
      b.cyl(x, 1.82, z, 0.23, 0.123, 0.22, gold, 9)
      for (let j = -1; j <= 1; j++) {
        b.beam([x, 1.78, z], [x + j * 0.35, 2.05 - abs(j) * 0.32, z], 0.05, gold)
        candle(b, x + 0.35 * j, 2.22 - abs(j) * 0.32, z)
      }
      const l = new T.PointLight(0xff902d, 9, 6, 1.64)
      l.position.set(x, 2.5, z)
      scene.add(l)
      lights.push({ point: l, sp: lightSprite(scene, x, 2.41, z, 2.13, 0xffac36, 0.73) })
    }
  b.finish(scene)
  const sun = new T.DirectionalLight(0xffe8c1, 1.15)
  sun.position.set(-7, 12, 5)
  sun.castShadow = true
  sun.shadow.autoUpdate = false
  sun.shadow.needsUpdate = true
  sun.shadow.mapSize.setScalar(1536)
  sun.shadow.camera.left = sun.shadow.camera.bottom = -13
  sun.shadow.camera.right = sun.shadow.camera.top = 13
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.bias = -0.0005
  sun.shadow.normalBias = 0.032
  const ambient = new T.HemisphereLight(0xffdecc, 0xbf9a96, 1.39)
  const glow = new T.PointLight(0xffcd91, 27, 11, 1.69)
  glow.position.set(0, 5.12, -4.88)
  scene.add(sun, ambient, glow)
  lightSprite(scene, 0, 8.46, -8.62, 8, 0x88ccff, 0.38)
  const dust = new T.BufferGeometry(),
    points = []
  for (let i = 0; i < 450; i++) points.push(rand(-6, 6), rand(-4, 11), rand(-9, 9))
  dust.setAttribute('position', new T.Float32BufferAttribute(points, 3))
  const motes = new T.Points(
    dust,
    new T.PointsMaterial({
      map: spriteMap(),
      color: 0xffedac,
      size: 0.079,
      transparent: true,
      opacity: 0.76,
      depthWrite: false,
      blending: T.AdditiveBlending,
    }),
  )
  scene.add(motes)
  return {
    scene,
    setMode(i) {
      sun.intensity = [1.15, 0.72, 0.36][i]
      ambient.intensity = [1.39, 0.93, 0.59][i]
      ambient.color.setHex([0xffdecc, 0xffb880, 0x8fbcff][i])
    },
    update(t) {
      motes.position.y = sin(t * 0.17) * 1.33
      motes.rotation.y = sin(t * 0.07) * 0.24
      lights.forEach(({ point, sp }, i) => {
        const f = 1 + 0.068 * sin(5 * t + 1.7 * i) + 0.051 * sin(8 * t + i)
        point.intensity = 10 * f
        sp.material.opacity = 0.79 * f
      })
    },
  }
}

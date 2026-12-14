import { T, Batch, PI, sin, cos, abs, rand, lightSprite } from './model.js'
const teak = 0xac572d,
  oak = 0x753317,
  sea = 0x115064,
  dark = 0x482619,
  rope = 0xf3bc70,
  brass = 0xffc252
export function launch(scene) {
  const boat = new T.Group(),
    b = new Batch()
  const length = 2.76
  const hull = (u, h, s) => [
    u * length,
    0.16 + h + 0.29 * u ** 4,
    s * (1.02 - 0.98 * u * u) * (0.89 + h * 0.29),
  ]
  for (const side of [-1, 1]) {
    const levels = [-0.46, -0.17, 0.005, 0.155, 0.3, 0.371, 0.45, 0.515]
    const paint = [dark, oak, teak, 0xc06a35, sea, brass, teak, rope]
    for (let i = 0; i < 20; i++) {
      const u = i * 0.1 - 1,
        v = u + 0.1
      for (let j = 0; j < levels.length - 1; j++) {
        const l = levels[j],
          k = levels[j + 1]
        b.quad(hull(u, l, side), hull(v, l, side), hull(v, k, side), hull(u, k, side), paint[j])
      }
      b.beam(hull(u, 0.51, side), hull(v, 0.51, side), 0.098, 0xffb960)
      if (i % 2 === 1) {
        b.beam(hull(u, 0.46, side), hull(u, -0.033, side), 0.082, 0x6e331c)
        b.rock(...hull(u, 0.385, side), 0.045, 0.042, 0.046, brass)
      }
    }
    b.box(side * length, 0.69, 0, 0.115, 0.85, 0.14, dark, 0, 0, -side * 0.12)
    b.box(side * length, 0.99, 0, 0.143, 0.19, 0.16, brass, 0, 0, -side * 0.12)
  }
  for (let i = -6; i <= 6; i++) {
    const u = i * 0.135
    b.box(u * length, 0.113, 0, 0.36, 0.086, (1.025 - u * u) * 1.71, i % 2 ? teak : oak)
  }
  for (const u of [-0.63, -0.12, 0.47]) {
    const w = 1.94 * (1 - u * u)
    b.box(u * length, 0.46, 0, 0.46, 0.12, w, 0xd78043)
    for (const s of [-1, 1]) {
      b.box(u * length, 0.3, w * 0.39 * s, 0.31, 0.32, 0.11, dark)
      b.rock(u * length, 0.523, w * 0.38 * s, 0.034, 0.021, 0.034, brass)
    }
  }
  b.box(-1.73, 0.56, 0, 0.43, 0.13, 0.81, sea)
  for (let i = 0; i < 4; i++)
    b.ring(1.3, 0.56 + i * 0.053, -0.13, 0.234 - i * 0.017, 0.034, rope, 0, PI / 2, 17)
  b.cyl(2.27, 0.87, 0, 0.063, 0.069, 0.99, dark, 9)
  b.box(2.1, 1.32, 0, 0.53, 0.064, 0.07, brass)
  b.ring(1.92, 1.23, 0, 0.084, 0.019, brass)
  b.cyl(1.92, 1.11, 0, 0.065, 0.202, 0.13, sea, 6)
  b.cyl(1.92, 0.78, 0, 0.181, 0.131, 0.081, dark, 6)
  b.unlit(() => b.cyl(1.92, 0.943, 0, 0.132, 0.121, 0.277, 0xffe894, 6))
  for (let i = 0; i < 4; i++)
    b.box(1.92 + 0.119 * sin((i * PI) / 2), 0.935, 0.119 * cos((i * PI) / 2), 0.022, 0.27, 0.022, brass)
  b.finish(boat, false)
  lightSprite(boat, 1.92, 0.94, 0, 1.52, 0xffa641, 0.85)
  const oars = []
  for (const side of [-1, 1]) {
    const o = new Batch()
    o.cyl(0, 0, 0.62, 0.038, 0.048, 2.83, 0xebad5b, 9, 0, PI / 2)
    o.cyl(0, 0, -0.63, 0.061, 0.062, 0.34, dark, 9, 0, PI / 2)
    o.box(0, 0, 2.18, 0.26, 0.066, 0.79, 0xd4883d)
    o.box(0, 0, 2.48, 0.27, 0.074, 0.14, sea)
    o.rock(0, 0, 0, 0.082, 0.105, 0.1, brass, 1)
    const pivot = o.finish(boat, false)
    pivot.position.set(0.31, 0.702, side * 1.026)
    pivot.rotation.order = 'YXZ'
    oars.push({ pivot, side })
  }
  let phase = 0.48
  scene.add(boat)
  return {
    boat,
    move(t, dt, a, r, velocity, turn) {
      boat.position.set(r * sin(a), 0.058 + 0.047 * sin(1.51 * t), r * cos(a))
      boat.rotation.set(0.038 * sin(1.23 * t), a - turn, 0.022 * cos(1.65 * t), 'YXZ')
      boat.userData.speed = velocity
      const power = Math.min(1, abs(velocity) * 0.5)
      phase += dt * velocity * 0.91
      for (const { pivot, side } of oars) {
        pivot.rotation.y = (side === 1 ? 0 : PI) + side * (-0.54 + power * (0.58 * cos(phase) + 0.38))
        pivot.rotation.x = 0.286 + power * 0.159 * sin(phase) + 0.013 * cos(t * 2.19)
        pivot.rotation.z = 0.28 + 0.42 * power * sin(phase + 0.44)
      }
    },
  }
}
export function gulls(parent) {
  const flock = []
  const material = new T.MeshLambertMaterial({ color: 0xfffbf0, side: T.DoubleSide })
  const g = new T.BufferGeometry()
  g.setAttribute(
    'position',
    new T.Float32BufferAttribute(
      [0, 0, 0, -0.13, 0.21, 0.48, 0.13, 0.21, 0.49, -0.13, 0.21, 0.48, 0.13, 0.21, 0.49, -0.19, 0.11, 1.04],
      3,
    ),
  )
  g.computeVertexNormals()
  for (let i = 0; i < 14; i++) {
    const bird = new T.Group()
    const b = new Batch()
    b.rock(0, 0, 0, 0.33, 0.084, 0.085, 0xfff7e5)
    b.rock(0.31, 0.025, 0, 0.104, 0.081, 0.081, 0xfff7e5)
    b.rock(0.42, 0.024, 0, 0.1, 0.029, 0.035, 0xffbb56)
    b.finish(bird, false, false)
    const wings = [new T.Mesh(g, material), new T.Mesh(g, material)]
    wings[1].scale.z = -1
    bird.add(...wings)
    parent.add(bird)
    const speed = rand(0.092, 0.19)
    bird.scale.setScalar(rand(0.54, 0.96))
    flock.push({ bird, wings, speed, a: i * 0.54, r: rand(23, 37), y: rand(9, 27) })
  }
  return (t) => {
    for (const { bird, wings, speed, a, r, y } of flock) {
      const k = a + t * speed
      bird.position.set(r * sin(k), y + sin(k * 3.3) * 0.9, r * cos(k))
      bird.rotation.y = k
      const beat = sin(t * 4.1 + a) * (0.33 + 0.29 * cos(0.8 * t + a))
      wings[0].rotation.x = beat
      wings[1].rotation.x = -beat
    }
  }
}

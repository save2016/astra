import { T, Batch, vec, sin, cos, tau } from './model.js'
const white = 0xfff9e4
function swan(parent) {
  const b = new Batch()
  b.rock(0, 0.23, 0, 0.81, 0.327, 0.416, white, 1)
  for (const s of [-1, 1]) {
    b.rock(-0.09, 0.33, 0.256 * s, 0.64, 0.28, 0.17, 0xfffdf7, 1, 0, 0, -0.187)
    for (let k = 0; k < 3; k++)
      b.rock(
        -0.45,
        0.403 + 0.058 * k,
        s * (0.307 - 0.041 * k),
        0.401,
        0.082,
        0.074,
        white,
        1,
        0,
        0,
        -0.1 - 0.144 * k,
      )
  }
  b.rock(-0.61, 0.35, 0, 0.372, 0.102, 0.221, white, 1, 0, 0, -0.33)
  const curve = new T.CatmullRomCurve3(
    [
      [0.47, 0.26],
      [0.64, 0.53],
      [0.55, 0.879],
      [0.584, 1.182],
      [0.845, 1.294],
    ].map(([x, y]) => vec(x, y, 0)),
  )
  b.put(new T.TubeGeometry(curve, 15, 0.097, 7, false), 0, 0, 0, 1, 1, 1, white)
  b.rock(0.864, 1.259, 0, 0.21, 0.162, 0.132, white, 1)
  b.rock(1.029, 1.228, 0, 0.094, 0.083, 0.094, 0x2b2324, 1)
  b.rock(1.138, 1.178, 0, 0.155, 0.06, 0.087, 0xff9320, 1, 0, 0, -0.31)
  for (const s of [-1, 1]) b.rock(0.957, 1.285, s * 0.099, 0.031, 0.031, 0.032, 0x1b1b21, 1)
  // Shallow, broken wakes diverge behind the birds.
  for (let i = 0; i < 3; i++)
    for (const s of [-1, 1]) {
      const p = (t) => [0.6 - 2.4 * t, 0.023 + i * 0.003, s * (Math.sqrt(t) * 0.72 + 0.13 * i)]
      for (let k = 0; k < 7; k++) {
        if ((i + k) % 5 === 0) continue
        b.beam(p(k / 7), p((k + 1) / 7), 0.018, 0xa8ddda)
      }
    }
  return b.finish(parent, false)
}
export function lakeBirds(parent) {
  const bird = swan(parent),
    flock = []
  for (let i = 0; i < 8; i++) {
    const mesh = i === 0 ? bird : bird.clone()
    const scale = i % 2 ? 0.76 : 0.955
    mesh.scale.setScalar(scale)
    parent.add(mesh)
    flock.push(mesh)
  }
  return (t) => {
    flock.forEach((mesh, i) => {
      const a = -1.09 + (Math.floor(i / 2) * tau) / 4 + 0.068 * (i % 2) + t * 0.0176
      const r = 31.85 + (i % 2) * 1.07 + 0.58 * cos(t * 0.155 + i)
      mesh.position.set(sin(a) * r, 0.018 * sin(1.57 * t + i), cos(a) * r)
      mesh.rotation.set(
        0.023 * cos(1.6 * t + i),
        a + 0.06 * cos(0.41 * t + i),
        0.028 * sin(1.21 * t + i),
        'YXZ',
      )
    })
  }
}

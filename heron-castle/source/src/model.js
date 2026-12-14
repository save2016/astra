import * as T from 'three'
export { T }
export const { sin, cos, PI, sqrt, abs, min, max, pow } = Math,
  tau = PI * 2
export const vec = (...a) => new T.Vector3(...a)
export const clamp = T.MathUtils.clamp,
  lerp = T.MathUtils.lerp
let seed = 7781
export const rand = (a = 0, b = 1) => {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
  return a + ((b - a) * seed) / 4294967296
}
export const pick = (a) => a[Math.floor(rand() * a.length)]
export const tint = (c, v) => new T.Color(c).multiplyScalar(v)
const unit = new T.BoxGeometry(1, 1, 1).toNonIndexed()
const cache = new Map()
const mat = new T.Matrix4(),
  quat = new T.Quaternion(),
  rot = new T.Euler(),
  point = vec(),
  scale = vec()
function cached(k, fn) {
  if (!cache.has(k)) {
    const g = fn()
    cache.set(k, g.index ? g.toNonIndexed() : g)
  }
  return cache.get(k)
}
const palette = new Map()
function paint(c) {
  if (c.isColor) return c
  if (!palette.has(c)) palette.set(c, new T.Color(c))
  return palette.get(c)
}
const normal = new T.Matrix3(),
  n = vec()
export class Batch {
  constructor() {
    this.container = new T.Group()
    this.root = new T.Matrix4()
    this.data = {}
    this.mode = 'wall'
  }
  at(x, y, z, ry, draw, rx = 0, rz = 0) {
    const prev = this.root
    this.root = new T.Matrix4()
      .makeRotationFromEuler(rot.set(rx, ry, rz, 'YXZ'))
      .setPosition(x, y, z)
      .premultiply(prev)
    draw(this)
    this.root = prev
  }
  unlit(fn) {
    const old = this.mode
    this.mode = 'glow'
    fn()
    this.mode = old
  }
  put(g, x, y, z, w, h, d, c, ry = 0, rx = 0, rz = 0) {
    mat
      .compose(point.set(x, y, z), quat.setFromEuler(rot.set(rx, ry, rz, 'YXZ')), scale.set(w, h, d))
      .premultiply(this.root)
    normal.getNormalMatrix(mat)
    const a = (this.data[this.mode] ??= { p: [], n: [], c: [] })
    const pos = g.attributes.position.array,
      nor = g.attributes.normal.array
    const col = paint(c)
    for (let i = 0; i < pos.length; i += 3) {
      point.fromArray(pos, i).applyMatrix4(mat)
      n.fromArray(nor, i).applyMatrix3(normal).normalize()
      a.p.push(point.x, point.y, point.z)
      a.n.push(n.x, n.y, n.z)
      a.c.push(col.r, col.g, col.b)
    }
  }
  box(x, y, z, w, h, d, c, ry, rx, rz) {
    this.put(unit, x, y, z, w, h, d, c, ry, rx, rz)
  }
  cyl(x, y, z, rt, rb, h, c, sides = 16, ry = 0, rx = 0, rz = 0) {
    const r = max(rb, rt)
    const g = cached(
      'cy' + [sides, (rt / r).toFixed(4), (rb / r).toFixed(4)],
      () => new T.CylinderGeometry(rt / r, rb / r, 1, sides),
    )
    this.put(g, x, y, z, r, h, r, c, ry, rx, rz)
  }
  rock(x, y, z, w, h, d, c, detail = 0, ry = 0, rx = 0, rz = 0) {
    this.put(
      cached('r' + detail, () => new T.IcosahedronGeometry(1, detail)),
      x,
      y,
      z,
      w,
      h,
      d,
      c,
      ry,
      rx,
      rz,
    )
  }
  ring(x, y, z, r, t, c, ry = 0, rx = 0, sides = 32) {
    const g = cached('t' + [sides, (t / r).toFixed(3)], () => new T.TorusGeometry(1, t / r, 6, sides))
    this.put(g, x, y, z, r, r, r, c, ry, rx)
  }
  beam(a, b, t, c, thick = t) {
    const dir = vec(...b).sub(vec(...a)),
      len = dir.length()
    if (len < 0.0001) return
    const mid = vec(...a).lerp(vec(...b), 0.5)
    this.box(
      mid.x,
      mid.y,
      mid.z,
      t,
      len,
      thick,
      c,
      Math.atan2(dir.x, dir.z),
      Math.acos(clamp(dir.y / len, -1, 1)),
    )
  }
  tri(a, b, c, color) {
    const data = (this.data[this.mode] ??= { p: [], n: [], c: [] })
    const A = vec(...a).applyMatrix4(this.root),
      B = vec(...b).applyMatrix4(this.root),
      C = vec(...c).applyMatrix4(this.root)
    data.p.push(...A.toArray(), ...B.toArray(), ...C.toArray())
    n.subVectors(B, A).cross(C.sub(A)).normalize()
    const col = paint(color)
    for (let i = 0; i < 3; i++) {
      data.n.push(n.x, n.y, n.z)
      data.c.push(col.r, col.g, col.b)
    }
  }
  quad(a, b, c, d, col) {
    this.tri(a, b, d, col)
    this.tri(b, c, d, col)
  }
  finish(parent, shadow = true, receive = true) {
    for (const [mode, { p, n, c }] of Object.entries(this.data)) {
      const g = new T.BufferGeometry()
      g.setAttribute('position', new T.Float32BufferAttribute(p, 3))
      g.setAttribute('normal', new T.Float32BufferAttribute(n, 3))
      g.setAttribute('color', new T.Float32BufferAttribute(c, 3))
      const opts = { vertexColors: true, side: T.DoubleSide }
      const m =
        mode === 'glow'
          ? new T.MeshBasicMaterial(opts)
          : new T.MeshLambertMaterial({ ...opts, flatShading: true })
      const mesh = new T.Mesh(g, m)
      mesh.castShadow = shadow && mode !== 'glow'
      mesh.receiveShadow = receive && mode !== 'glow'
      mesh.material.shadowSide = T.DoubleSide
      this.container.add(mesh)
    }
    this.data = {}
    parent?.add(this.container)
    return this.container
  }
}
export function arch(b, x, y, z, w, h, d, c, rise = w * 0.5) {
  const k = [w, h, d, rise].map((n) => n.toFixed(3)).join(',')
  const g = cached('a' + k, () => {
    const s = new T.Shape()
    s.moveTo(-w / 2, 0)
    s.lineTo(-w / 2, h - rise)
    for (let i = 1; i <= 14; i++)
      s.lineTo((-cos((i * PI) / 14) * w) / 2, h - rise + sin((i * PI) / 14) * rise)
    s.lineTo(w / 2, 0)
    s.closePath()
    return new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 8 })
  })
  b.put(g, x, y, z, 1, 1, 1, c)
}
export function archway(b, w, deck, depth, rise, spring, c, trim) {
  // Opening that carries a real bridge deck. Side normals are double-sided.
  const f = depth / 2,
    r = w / 2
  for (let i = 0; i < 24; i++) {
    const a = (i * PI) / 24,
      t = ((i + 1) * PI) / 24
    const x0 = -r * cos(a),
      x1 = -r * cos(t),
      y0 = spring + rise * sin(a),
      y1 = spring + rise * sin(t)
    b.quad([x0, y0, -f], [x1, y1, -f], [x1, y1, f], [x0, y0, f], tint(c, i % 2 ? 0.67 : 0.72))
    for (const dz of [-f + 0.21, 0, f - 0.21]) {
      b.beam([x0, y0, dz], [x1, y1, dz], 0.093, tint(trim, 0.7), 0.095)
    }
    for (const s of [-1, 1]) {
      const z = s * f
      b.quad([x0, y0, z], [x1, y1, z], [x1, deck, z], [x0, deck, z], c)
      const p = z + s * 0.06,
        o = i === 11 || i === 12 ? 0.55 : 0.36
      b.quad(
        [x0, y0, p],
        [x1, y1, p],
        [-(r + o) * cos(t), y1 + o * sin(t), p],
        [-(r + o) * cos(a), y0 + o * sin(a), p],
        tint(trim, rand(0.84, 1.04)),
      )
    }
  }
}
export function spriteMap() {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext('2d'),
    g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  for (const [x, c] of [
    [0, '#fff'],
    [0.12, '#ffffffa0'],
    [0.32, '#ffffff3d'],
    [1, '#ffffff00'],
  ])
    g.addColorStop(x, c)
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 128, 128)
  return new T.CanvasTexture(canvas)
}
let glowMap
export function lightSprite(parent, x, y, z, size, color, alpha = 0.6) {
  glowMap ??= spriteMap()
  const sp = new T.Sprite(
    new T.SpriteMaterial({
      map: glowMap,
      color,
      transparent: true,
      opacity: alpha,
      depthWrite: false,
      blending: T.AdditiveBlending,
    }),
  )
  sp.position.set(x, y, z)
  sp.scale.setScalar(size)
  parent.add(sp)
  return sp
}

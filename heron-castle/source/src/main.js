import { T, PI, sin, cos, abs, clamp, lerp } from './model.js'
import { buildCastle, fly } from './castle.js'
import { landscape, garden } from './grounds.js'
import { launch, gulls } from './boat.js'
import { outdoors } from './sky.js'
import { ui, icon, $, announce } from './ui.js'
import { royalHall } from './hall.js'
import { ambient } from './sound.js'
import { riverCamera } from './river-camera.js'
import { lakeBirds } from './lake-birds.js'

function start() {
  const canvas = $('world'),
    app = $('app'),
    guide = $('guide')
  ui()
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    powerPreference: 'high-performance',
  })
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const camera = new T.PerspectiveCamera(54, 1, 0.06, 400)
  const scene = new T.Scene(),
    sky = outdoors(scene, renderer)
  buildCastle(scene)
  landscape(scene)
  const fountain = garden(scene),
    birds = gulls(scene),
    vessel = launch(scene),
    swans = lakeBirds(scene)
  const hall = royalHall()
  const audio = ambient()
  const views = [...$('views').children]
  const keys = new Set(),
    pressed = {}
  let mode = 0,
    day = 0,
    time = 0,
    automatic = false,
    changing = 0,
    alternate = false
  let angle = -0.61,
    radius = 43,
    velocity = 0,
    drift = 0,
    yaw = 0,
    pitch = 0,
    zoom = 1
  let x = 0,
    z = 0,
    stickX = 0,
    stickY = 0,
    joyID = null
  let screenAspect = 1,
    clock = performance.now(),
    frames = 0
  function resize() {
    const w = innerWidth,
      h = innerHeight
    screenAspect = w / h
    camera.aspect = screenAspect
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75, Math.sqrt(2200000 / (w * h))))
    renderer.setSize(w, h, false)
    sky.resize(w, h)
  }
  addEventListener('resize', resize)
  resize()
  function reset(lensOnly = false) {
    yaw = 0
    pitch = 0
    zoom = 1
    if (lensOnly) return
    if (mode === 1) {
      x = 0
      z = 14.68
    }
    if (mode === 2) {
      x = 0
      z = 8.3
    }
    if (mode === 0) {
      radius = 43
      angle = -0.61
      velocity = drift = 0
    }
  }
  const positions = [
    ['船外跟随', '船内视角'],
    ['庭院正门', '泉边回望'],
    ['大厅全景', '王座近景'],
    ['远望石桥', '远望群山'],
    ['斜向俯瞰', '垂直俯瞰'],
  ]
  function labelLens() {
    $('lens').setAttribute('aria-pressed', String(alternate))
    $('lens').setAttribute('aria-label', positions[mode][alternate ? 0 : 1] + ' · V')
  }
  function positionLens() {
    reset(mode === 0)
    if (alternate) {
      if (mode === 1) {
        x = -3
        z = 4.13
        yaw = 2.54
        pitch = -0.106
      }
      if (mode === 2) {
        x = 1.95
        z = 0.37
        yaw = -0.252
        pitch = 0.021
      }
      if (mode === 3) {
        yaw = 3.49
        pitch = 0.225
      }
      if (mode === 4) {
        yaw = 0.73
        pitch = 0.897
        zoom = 1.175
      }
    }
  }
  function switchLens() {
    alternate = !alternate
    labelLens()
    positionLens()
    announce(positions[mode][Number(alternate)])
  }
  $('lens').onclick = switchLens
  $('door').onclick = () => change(mode === 1 ? 2 : 1)
  function setAuto(on) {
    automatic = on
    icon($('play'), on ? 'pause' : 'play')
    $('auto').setAttribute('aria-pressed', String(on))
    $('autoLabel').textContent = on ? '暂停游览' : mode === 0 ? '自动环游' : '自动游览'
  }
  function change(i) {
    clearTimeout(changing)
    $('fade').style.opacity = '.93'
    changing = setTimeout(() => {
      mode = i
      setAuto(false)
      alternate = false
      labelLens()
      if (mode === 0 && views[i].hasAttribute('aria-current')) reset()
      else if (mode === 0) {
        reset(true)
        velocity = drift = 0
      } else reset()
      app.classList.toggle('inside', i === 1 || i === 2)
      app.classList.toggle('air', i > 2)
      views.forEach((v, n) => {
        if (i === n) v.setAttribute('aria-current', 'true')
        else v.removeAttribute('aria-current')
      })
      $('fade').style.opacity = 0
      clearMovement()
    }, 155)
  }
  views.forEach((v, i) => (v.onclick = () => change(i)))
  $('auto').onclick = () => setAuto(!automatic)
  $('time').onclick = () => {
    day = (day + 1) % 3
    sky.setMode(day)
    hall.setMode(day)
    icon($('time'), ['sun', 'sunset', 'moon'][day], '切换至' + ['黄昏', '月夜', '晴昼'][day])
    announce(['晴昼', '黄昏', '月夜'][day])
  }
  $('sound').onclick = async () => {
    const on = await audio.toggle()
    icon($('sound'), on ? 'audio' : 'mute', on ? '关闭环境音' : '开启环境音')
    $('sound').setAttribute('aria-pressed', String(on))
  }
  function clearMovement() {
    keys.clear()
    pressed.back = pressed.forward = false
    stickX = stickY = 0
    $('thumb').style.transform = 'none'
    joyID = null
  }
  addEventListener('blur', clearMovement)
  const controls = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']
  addEventListener('keydown', (e) => {
    if (guide.open || e.metaKey || e.ctrlKey || e.altKey) return
    if (controls.includes(e.code)) {
      keys.add(e.code)
      e.preventDefault()
      if (automatic) setAuto(false)
    }
    if (e.code === 'Space') e.preventDefault()
    if (e.repeat) return
    if (e.key >= '1' && e.key <= '5' && e.key.length === 1) change(Number(e.key) - 1)
    if (e.code === 'Space') setAuto(!automatic)
    if (e.code === 'KeyH') app.classList.toggle('clean')
    if (e.code === 'KeyV') switchLens()
    if (e.code === 'KeyE' && !$('door').hidden) $('door').click()
    if (e.code === 'Escape') app.classList.remove('clean')
  })
  addEventListener('keyup', (e) => keys.delete(e.code))
  guide.addEventListener('close', clearMovement)
  for (const id of ['back', 'forward']) {
    const el = $(id)
    el.onpointerdown = (e) => {
      el.setPointerCapture(e.pointerId)
      pressed[id] = true
      velocity = id === 'back' ? -1.35 : 1.35
      setAuto(false)
    }
    el.onlostpointercapture = () => (pressed[id] = false)
  }
  function stick(e) {
    if (joyID !== e.pointerId) return
    const r = $('stick').getBoundingClientRect()
    const dx = e.clientX - r.left - r.width / 2,
      dy = e.clientY - r.top - r.height / 2
    const d = Math.max(32, Math.hypot(dx, dy))
    stickX = dx / d
    stickY = -dy / d
    $('thumb').style.transform = 'translate(' + stickX * 28 + 'px,' + -stickY * 28 + 'px)'
  }
  $('stick').onpointerdown = (e) => {
    joyID = e.pointerId
    e.target.setPointerCapture(e.pointerId)
    stick(e)
    setAuto(false)
  }
  $('stick').onpointermove = stick
  $('stick').onlostpointercapture = clearMovement
  const pointers = new Map()
  let pinch = 0
  function distance() {
    const [a, b] = pointers.values()
    return Math.hypot(a.x - b.x, a.y - b.y)
  }
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY })
    if (pointers.size === 2) pinch = distance()
  }
  canvas.onlostpointercapture = (e) => pointers.delete(e.pointerId)
  canvas.ondblclick = () => {
    positionLens()
    setAuto(false)
  }
  function scale(f) {
    zoom = clamp(zoom * f, 0.52, 1.33)
  }
  canvas.onwheel = (e) => {
    e.preventDefault()
    scale(Math.exp(clamp(e.deltaY, -250, 250) * 0.0013))
  }
  canvas.onpointermove = (e) => {
    const old = pointers.get(e.pointerId)
    if (!old) return
    const dx = e.clientX - old.x,
      dy = e.clientY - old.y
    old.x = e.clientX
    old.y = e.clientY
    if (pointers.size === 2) {
      const d = distance()
      if (d > 1 && pinch > 1) scale(pinch / d)
      pinch = d
      return
    }
    if (mode !== 0 && automatic) setAuto(false)
    const factor = Math.min(0.008, 3.6 / innerHeight) * zoom
    const orbit = mode === 4 || (mode === 0 && !alternate)
    yaw -= dx * factor
    pitch += dy * factor * (orbit ? 0.63 : 0.53)
    limitAngles()
  }
  function limitAngles() {
    pitch =
      mode === 0 && !alternate
        ? clamp(pitch, -0.14, 1.14)
        : mode === 4
          ? clamp(pitch, -0.31, 0.897)
          : clamp(pitch, mode === 3 ? -0.98 : -1.15, 1.13)
  }
  const down = (a, b) => Number(keys.has(a) || keys.has(b))
  function canWalk(a, b) {
    if (mode === 1) {
      if (abs(a) > 7.93 || b < 3.26 || b > 15.82 || Math.hypot(a, b - 8.28) < 2.61) return false
      if (abs(a) > 3.22 && (b < 7.42 || b > 9.47)) return false
      if (b > 13.66 && abs(a) > 1.92) return false
      return true
    }
    if (abs(a) > 4.98 || b < -8.74 || b > 8.72) return false
    for (const k of [-5.1, 0.36, 5.16]) if (Math.hypot(abs(a) - 4.01, b - k) < 0.67) return false
    if (b < -4.59 && abs(a) < 4.12) return false
    return true
  }
  const smooth = (v, a, b) => T.MathUtils.smoothstep(v, a, b)
  function cameraStep(dt) {
    const vertical =
      down('KeyW', 'ArrowUp') -
      down('KeyS', 'ArrowDown') +
      Number(!!pressed.forward) -
      Number(!!pressed.back) +
      stickY
    const horizontal = down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft') + stickX
    const ease = 1 - Math.exp(-dt * 4.2)
    if (automatic && (mode === 1 || mode === 2)) yaw += dt * 0.155
    const tall = clamp((1.22 - screenAspect) * 1.4, 0, 1)
    if (mode === 0) {
      const target = automatic ? 3.72 : clamp(vertical, -1, 1) * 5.4
      velocity = lerp(velocity, target, ease)
      drift = lerp(drift, horizontal * 3.15, ease)
      angle += (dt * velocity) / radius
      const nearBridge = 1 - smooth(1 - cos(angle), 0.013, 0.124)
      radius = clamp(radius + drift * dt, 40.1 * nearBridge + 36 * (1 - nearBridge), 49 - 5.35 * nearBridge)
      vessel.move(time, dt, angle, radius, velocity, Math.atan2(drift, Math.max(2.5, abs(velocity))))
      riverCamera(camera, vessel.boat, angle, yaw, pitch, zoom, tall, alternate)
    } else if (mode === 4) {
      yaw += (horizontal * 0.91 + (automatic ? 0.121 : 0)) * dt
      pitch += vertical * 0.55 * dt
      limitAngles()
      const a = -0.73 + yaw,
        e = 0.67 + pitch,
        r = (84 + 42 * tall) * Math.max(0.62, zoom)
      camera.position.set(sin(a) * r * cos(e), 10 + r * sin(e), cos(a) * r * cos(e))
      camera.lookAt(0, 9, 0)
      camera.fov = 48 + 17 * tall
    } else {
      const room = mode === 2,
        tower = mode === 3
      if (tower) {
        yaw += (horizontal * 0.86 + (automatic ? 0.18 : 0)) * dt
        pitch += vertical * 0.59 * dt
        limitAngles()
        const a = 2.55 - yaw
        camera.position.set(10 - sin(a) * 1.85, 26.5, -6 - cos(a) * 1.85)
        camera.rotation.set(-0.49 + pitch, a, 0, 'YXZ')
      } else {
        const d = (dt * 3.51) / Math.max(1, Math.hypot(vertical, horizontal))
        const dx = d * (sin(yaw) * vertical + cos(yaw) * horizontal),
          dz = d * (-cos(yaw) * vertical + sin(yaw) * horizontal)
        if (canWalk(x + dx, z)) x += dx
        if (canWalk(x, z + dz)) z += dz
        camera.position.set(
          x,
          (room ? 2.11 : 6.47) + sin(time * 8) * Math.min(0.03, Math.hypot(dx, dz) * 0.35),
          z,
        )
        camera.rotation.set((room ? 0.164 : 0.245) + pitch, -yaw, 0, 'YXZ')
      }
      camera.fov = clamp(((room ? 64 : 70) + 16 * tall) * zoom, 32, 102)
    }
    const doorNear =
      mode === 1
        ? z < 5.88 && abs(x) < 2.25 && cos(yaw) > 0.32
        : mode === 2 && z > 6.25 && abs(x) < 2.25 && cos(yaw) < -0.42
    if ($('door').hidden === doorNear) {
      $('door').hidden = !doorNear
      $('door').textContent = mode === 1 ? '进入王座大厅  ·  E' : '返回喷泉庭院  ·  E'
    }
    $('pin').style.transform =
      'rotate(' +
      ((mode === 0 ? -angle : mode === 4 ? 0.73 - yaw : mode === 3 ? yaw - 2.55 : yaw) * 180) / PI +
      'deg)'
    camera.updateProjectionMatrix()
  }
  function tick(now) {
    const dt = guide.open ? 0 : Math.min(0.1, Math.max(0, (now - clock) * 0.001))
    clock = now
    time += dt
    cameraStep(dt)
    if (mode !== 2) {
      scene.fog.density = mode === 4 ? 0.00507 : 0.008
      fly(time)
      fountain(time)
      birds(time)
      swans(time)
      sky.updateTime(time)
      if (mode !== 1) sky.renderWater(camera, vessel.boat)
      renderer.render(scene, camera)
    } else {
      hall.update(time)
      renderer.render(hall.scene, camera)
    }
    audio.update(time, mode, velocity, day)
    if (frames === 0) $('loading').style.opacity = '0'
    frames++
    requestAnimationFrame(tick)
  }
  canvas.onwebglcontextlost = (e) => {
    e.preventDefault()
    $('loading').textContent = '图形设备重置中 …'
    $('loading').style.opacity = '1'
  }
  canvas.onwebglcontextrestored = () => location.reload()
  tick(clock)
}
try {
  start()
} catch (e) {
  $('loading').innerHTML =
    '<div>无法启动游览</div><span>请使用开启图形加速的新版 Chrome 或 Edge 浏览器</span>'
  console.error(e)
}

import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'

const browser = await chromium.launch({
  channel: process.env.CASTLE_BROWSER || 'chrome',
  headless: true,
  args: ['--enable-unsafe-swiftshader'],
})
try {
  const errors = [],
    network = []
  const page = await browser.newPage({ viewport: { width: 920, height: 592 }, offline: true })
  page.on('request', (r) => {
    if (!r.url().startsWith('file:')) network.push(r.url())
  })
  page.on('pageerror', (e) => errors.push(e.stack))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  await page.addInitScript(() => {
    // Advance only the tour's animation frames. Do not change the shipped game state or assets.
    let clock = 0,
      callback
    window.requestAnimationFrame = (fn) => {
      callback = fn
    }
    window.advance = (n) => {
      if (!clock) clock = performance.now()
      for (let i = 0; i < n; i++) {
        clock += 100
        callback(clock)
      }
      const angle = parseFloat(document.querySelector('#pin').style.transform.slice(7))
      return angle
    }
    window.sample = () => {
      window.advance(1)
      const canvas = document.querySelector('#world')
      const gl = canvas.getContext('webgl2')
      if (gl.isContextLost()) throw Error('context lost')
      const c = document.createElement('canvas')
      c.width = 40
      c.height = 28
      const ctx = c.getContext('2d')
      ctx.drawImage(canvas, 0, 0, c.width, c.height)
      const a = ctx.getImageData(0, 0, c.width, c.height).data
      const sample = new Set()
      for (let i = 0; i < a.length; i += 4) sample.add((a[i] << 16) + (a[i + 1] << 8) + a[i + 2])
      const visible = sample.size
      if (visible < 45) throw Error('blank or obscured frame, colors=' + visible)
      return [...a]
    }
  })
  await page.goto(new URL('../白鹭城堡.html', import.meta.url).href, { waitUntil: 'load' })
  const advance = (n) => page.evaluate((n) => window.advance(n), n)
  const sample = () => page.evaluate(() => window.sample())
  const click = (id) => page.evaluate((id) => document.getElementById(id).click(), id)
  const press = (key) => page.keyboard.press(key)
  async function hold(key, n) {
    await page.keyboard.down(key)
    const result = await advance(n)
    await page.keyboard.up(key)
    return result
  }
  function diff(a, b) {
    const d = a.reduce((s, v, i) => s + Math.abs(v - b[i]), 0) / a.length
    assert.ok(d > 2, 'screen changed too little: ' + d)
  }
  async function selected(i) {
    await page.waitForTimeout(350)
    await advance(1)
    assert.equal(
      await page
        .locator('#views button')
        .nth(i - 1)
        .getAttribute('aria-current'),
      'true',
    )
  }
  assert.deepEqual(errors, [])
  assert.equal(await page.locator('#loading').evaluate((el) => el.style.opacity), '0')
  const first = await sample()
  const start = await advance(2)
  const fwd = await hold('w', 18)
  assert.ok(fwd < start - 8)
  const reverse = await hold('s', 24)
  assert.ok(reverse > fwd + 9)
  await advance(15)
  const beforeSide = await sample()
  await hold('a', 19)
  diff(beforeSide, await sample())
  await hold('d', 16)
  await press('1')
  await selected(1)
  const initial = await advance(2)
  await click('auto')
  const route = []
  for (const count of [58, 12, 10, 100, 180, 180, 190]) {
    route.push(await advance(count))
    await sample()
  }
  assert.ok(route[0] > 0 && route[1] < 3 && route[2] < 0)
  assert.ok(initial - route.at(-1) > 360)
  await press('Space')
  assert.equal(await page.locator('#auto').getAttribute('aria-pressed'), 'false')
  await advance(26)
  const paused = await advance(1)
  assert.ok(Math.abs((await advance(12)) - paused) < 0.03)
  console.log(
    'Boat forward, reverse, radial movement, bridge and lap passed',
    route.map((a) => a.toFixed(2)),
  )
  for (let i = 1; i <= 5; i++) {
    await press(String(i))
    await selected(i)
    const primary = await sample()
    await press('v')
    assert.equal(await page.locator('#lens').getAttribute('aria-pressed'), 'true')
    diff(primary, await sample())
    await click('lens')
    await click('auto')
    const p = await sample()
    await advance(18)
    diff(p, await sample())
    await click('auto')
  }
  console.log('Five locations, ten camera positions and automatic tours passed')
  await press('2')
  await selected(2)
  await hold('w', 4)
  await hold('d', 8)
  await hold('w', 25)
  await hold('a', 8)
  assert.equal(await page.locator('#door').isVisible(), true)
  await press('e')
  await selected(3)
  await page.mouse.move(70, 300)
  await page.mouse.down()
  await page.mouse.move(586, 300, { steps: 5 })
  await page.mouse.up()
  await advance(1)
  assert.equal(await page.locator('#door').isVisible(), true)
  await click('door')
  await selected(2)
  await press('1')
  await selected(1)
  const outdoor = await sample()
  await click('time')
  const sunset = await sample()
  await click('time')
  const night = await sample()
  diff(outdoor, sunset)
  diff(sunset, night)
  await click('time')
  await page.mouse.wheel(0, -290)
  await page.waitForTimeout(100)
  diff(outdoor, await sample())
  await page.locator('#sound').click({ timeout: 4500 })
  assert.equal(await page.locator('#sound').getAttribute('aria-pressed'), 'true')
  await hold('w', 12)
  await click('sound')
  await click('help')
  assert.ok(await page.locator('#guide').isVisible())
  await press('Escape')
  await press('h')
  assert.equal(await page.locator('#views').isVisible(), false)
  await press('h')
  console.log('Door links, orbit, zoom, light, sound toggle, help and hidden UI passed')
  for (const [width, height] of [
    [320, 620],
    [390, 844],
    [512, 480],
    [667, 375],
    [768, 1024],
    [800, 600],
    [1042, 640],
    [1221, 780],
    [1440, 900],
  ]) {
    await page.setViewportSize({ width, height })
    await page.waitForTimeout(65)
    const issues = await page.evaluate(() => {
      const rects = [...document.querySelectorAll('.identity,header button,.footer button')]
        .map((el) => [el.id || el.innerText, el.getBoundingClientRect()])
        .filter(([, r]) => r.width)
      const bad = []
      for (let i = 0; i < rects.length; i++) {
        const [label, a] = rects[i]
        if (a.x < 0 || a.y < 0 || a.right > innerWidth + 0.5 || a.bottom > innerHeight + 0.5)
          bad.push(label + ' outside of screen')
        for (let j = 0; j < i; j++) {
          const [name, b] = rects[j]
          if (
            Math.min(a.right, b.right) > Math.max(a.x, b.x) + 1 &&
            Math.min(a.bottom, b.bottom) > Math.max(a.y, b.y) + 1
          )
            bad.push(label + ' overlaps ' + name)
        }
      }
      return bad
    })
    assert.deepEqual(issues, [], width + 'x' + height + ' ' + issues.join(','))
    await sample()
  }
  const touch = await browser.newPage({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
    offline: true,
  })
  touch.on('pageerror', (e) => errors.push(e.stack))
  touch.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  await touch.goto(new URL('../白鹭城堡.html', import.meta.url).href)
  const session = await touch.context().newCDPSession(touch)
  async function finger(type, points) {
    await session.send('Input.dispatchTouchEvent', {
      type,
      touchPoints: points.map(([x, y], id) => ({ id, x, y })),
    })
  }
  const button = await touch.locator('#forward').boundingBox()
  const pin = () => touch.locator('#pin').evaluate((el) => parseFloat(el.style.transform.slice(7)))
  const before = await pin()
  await finger('touchStart', [[button.x + 17, button.y + 18]])
  await touch.waitForTimeout(800)
  await finger('touchEnd', [])
  assert.ok((await pin()) < before - 0.1)
  await finger('touchStart', [
    [102, 405],
    [245, 405],
  ])
  await finger('touchMove', [
    [72, 390],
    [304, 420],
  ])
  await finger('touchEnd', [])
  await touch.locator('#views button').nth(1).tap()
  await touch.waitForTimeout(440)
  const handle = await touch.locator('#stick').boundingBox()
  assert.ok(handle)
  const p = [handle.x + 45, handle.y + 45]
  await finger('touchStart', [p])
  await finger('touchMove', [[p[0] + 20, p[1] - 27]])
  await touch.waitForTimeout(300)
  assert.ok(await touch.locator('#thumb').evaluate((el) => el.style.transform.startsWith('translate')))
  await finger('touchEnd', [])
  await touch.locator('#lens').tap()
  assert.equal(await touch.locator('#lens').getAttribute('aria-pressed'), 'true')
  await touch.close()
  console.log('Emulated touch paddling, pinch input, joystick and camera toggle passed')
  assert.deepEqual(network, [])
  assert.deepEqual(errors, [])
  console.log('Responsive controls, offline-only loading and console passed')
} finally {
  await browser.close()
}

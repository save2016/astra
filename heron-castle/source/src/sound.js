// Synthetic, local soundscape. Nothing is loaded or played before the sound button is used.
export function ambient() {
  let ctx,
    output,
    wind,
    water,
    river,
    hiss,
    enabled = false,
    nextBird = 0,
    nextSplash = 0,
    nextBell = 0
  function band(hz, q) {
    const filter = ctx.createBiquadFilter()
    filter.type = 'bandpass'
    filter.frequency.value = hz
    filter.Q.value = q
    const g = ctx.createGain()
    g.gain.value = 0
    hiss.connect(filter).connect(g).connect(output)
    return g.gain
  }
  function setup() {
    ctx = new AudioContext()
    output = ctx.createGain()
    output.gain.value = 0
    output.connect(ctx.destination)
    const noise = ctx.createBuffer(2, ctx.sampleRate * 5, ctx.sampleRate)
    for (let c = 0; c < 2; c++) {
      const data = noise.getChannelData(c)
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1
    }
    hiss = ctx.createBufferSource()
    hiss.buffer = noise
    hiss.loop = true
    wind = band(295, 0.71)
    water = band(1360, 0.96)
    river = band(639, 0.71)
    hiss.start()
  }
  function chime(t, hz, end, vol, len) {
    const tone = ctx.createOscillator(),
      gain = ctx.createGain()
    tone.frequency.setValueAtTime(hz, t)
    tone.frequency.exponentialRampToValueAtTime(end, t + len)
    gain.gain.setValueAtTime(0.00001, t)
    gain.gain.exponentialRampToValueAtTime(vol, t + 0.042)
    gain.gain.exponentialRampToValueAtTime(0.00001, t + len)
    tone.connect(gain).connect(output)
    tone.start(t)
    tone.stop(t + len + 0.015)
  }
  function splash(t) {
    const g = ctx.createGain(),
      filter = ctx.createBiquadFilter()
    filter.type = 'bandpass'
    filter.Q.value = 0.61
    filter.frequency.setValueAtTime(1450, t)
    filter.frequency.exponentialRampToValueAtTime(410, t + 0.63)
    g.gain.setValueAtTime(0.0001, t)
    g.gain.linearRampToValueAtTime(0.128, t + 0.117)
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.89)
    hiss.connect(filter).connect(g).connect(output)
    setTimeout(() => {
      hiss.disconnect(filter)
      g.disconnect()
    }, 1320)
  }
  document.addEventListener('visibilitychange', () => {
    if (enabled) {
      if (document.hidden) ctx.suspend()
      else ctx.resume()
    }
  })
  return {
    async toggle() {
      if (!ctx) setup()
      enabled = !enabled
      if (enabled) await ctx.resume()
      output.gain.setTargetAtTime(enabled ? 0.52 : 0, ctx.currentTime, 0.132)
      if (!enabled)
        setTimeout(() => {
          if (!enabled) ctx.suspend()
        }, 810)
      return enabled
    },
    update(t, mode, speed, day) {
      if (!enabled || document.hidden) return
      const now = ctx.currentTime
      const gust = 0.82 + 0.12 * Math.sin(t * 1.72) + 0.06 * Math.cos(t * 3.8)
      wind.setTargetAtTime((mode === 2 ? 0.018 : mode === 3 ? 0.1 : 0.063) * gust, now, 0.42)
      water.setTargetAtTime((mode === 0 ? 0.038 : mode === 1 ? 0.068 : 0.003) * gust, now, 0.31)
      river.setTargetAtTime(mode === 0 ? 0.056 : mode === 1 ? 0.036 : 0.004, now, 0.31)
      if (mode === 0 && Math.abs(speed) > 1 && now > nextSplash) {
        splash(now)
        nextSplash = now + (Math.PI * 2) / (Math.abs(speed) * 0.91)
      }
      if (mode !== 2 && day !== 2 && now > nextBird) {
        const f = 1280 + Math.random() * 530
        chime(now, f, f * 1.52, 0.027, 0.39)
        chime(now + 0.19, f * 1.3, f * 0.91, 0.021, 0.33)
        nextBird = now + 4 + Math.random() * 7
      }
      if ((mode === 2 || mode === 3) && now > nextBell) {
        for (const k of [1, 2.001, 2.79, 4.1]) chime(now, 293.66 * k, 293.5 * k, 0.036 / k, 5.59 / k)
        nextBell = now + 15
      }
    },
  }
}

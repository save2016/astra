const paths = {
  lens: 'M3 7.5H7L9 4h6l2 3.5h4a1 1 0 0 1 1 1V19a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V8.5a1 1 0 0 1 1-1ZM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
  sun: 'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19m0-14-1.4 1.4M6.4 17.6 5 19M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
  sunset: 'M2 16h20M5 20h14M6 16a6 6 0 1 1 12 0M12 3v3M3 7l2 2m16-2-2 2',
  moon: 'M21 14.3A9 9 0 0 1 9.7 3 9.4 9.4 0 1 0 21 14.3ZM16 4v5m-2.5-2.5h5',
  mute: 'M11 4 6 9H3v6h3l5 5ZM16 10l5 5m0-5-5 5',
  audio: 'M11 4 6 9H3v6h3l5 5ZM15 9q3 3 0 6m3-9q6 6 0 12',
  help: 'M21.4 12a9.4 9.4 0 1 1-18.8 0 9.4 9.4 0 1 1 18.8 0ZM9.2 9a2.83 2.8 0 1 1 4.4 2.4Q12 12.4 12 14m0 3h.01',
  full: 'M3.5 9V4H9m6 0h5.5v5M3.5 15v5H9m6 0h5.5v-5',
  exit: 'M4 9h5V4m6 0v5h5M4 15h5v5m6 0v-5h5',
  boat: 'M2 13q10 2 20-1l-3 5H5ZM9 14l7-11 2 1-7 10M2 20q2-1.7 5 0 2.5 1.5 5 0t5 0q2.5 1.5 5 0M6 8l3 3',
  garden:
    'M3 13h18q-1 5-9 5t-9-5Zm5 8h8m-4-3v3M7 8h10q-1 3-5 3t-5-3Zm5 3v2m0-5V5q3-5 6 0M6 5q3-5 6 0M4 9v1m16-1v1',
  hall: 'M2 9 12 3l10 6H2ZM3 20h18M2 22h20M5 11v6m5-6v6m4-6v6m5-6v6',
  tower: 'M6 21h12l-1-9 3-4V4h-3v3h-3V4h-4v3H7V4H4v4l3 4ZM7 12h10m-5 9v-4',
  air: 'M2 13l6-6 4 4 4-5 6 7M2 17l10 5 10-5M2 13l10 5 10-5M11 4h2',
  play: 'M6 3.8Q6 2 8 3l12 8q1.5 1 0 2L8 21q-2 1-2-.8Z',
  pause: 'M6 4h4v16H6Zm8 0h4v16h-4Z',
  left: 'M15 6l-6 6 6 6',
  right: 'M9 6l6 6-6 6',
  close: 'M5 5l14 14M19 5 5 19',
  eye: 'M2 12Q12-4 22 12 12 28 2 12Zm13 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
}
export const $ = (id) => document.getElementById(id)
export function icon(el, name, title) {
  const fill = name === 'play' || name === 'pause' ? 'currentColor' : 'none'
  el.innerHTML =
    '<svg viewBox="0 0 24 24" aria-hidden="true" fill="' +
    fill +
    '" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="' +
    paths[name] +
    '"/></svg>' +
    el.textContent
  if (title) el.setAttribute('aria-label', title)
}
let toast
export function announce(msg) {
  $('status').textContent = msg
  $('status').classList.add('live')
  clearTimeout(toast)
  toast = setTimeout(() => $('status').classList.remove('live'), 1650)
}
export function ui() {
  document.querySelectorAll('[data-icon]').forEach((el) => icon(el, el.dataset.icon))
  const d = $('guide')
  $('help').onclick = () => d.showModal()
  $('close').onclick = $('resume').onclick = () => d.close()
  d.onclick = (e) => {
    const r = d.getBoundingClientRect()
    if (
      e.target === d &&
      (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
    )
      d.close()
  }
  $('show').onclick = () => $('app').classList.remove('clean')
  $('full').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    } catch {
      announce('请使用浏览器全屏功能')
    }
  }
  document.onfullscreenchange = () =>
    document.fullscreenElement ? icon($('full'), 'exit', '退出全屏') : icon($('full'), 'full', '全屏')
}

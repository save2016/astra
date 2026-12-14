import { T, vec, PI, sin, cos, abs, clamp, lerp, min } from './model.js'
const smooth = T.MathUtils.smoothstep
const offset = vec()
export function riverCamera(camera, boat, angle, yaw, pitch, zoom, tall, seated) {
  if (seated) {
    // Sit behind the oarlocks facing the bow. The castle is on the port side.
    camera.position.set(-1.14, 1.64, 0.012).applyQuaternion(boat.quaternion).add(boat.position)
    camera.rotation.set(-0.061 + pitch, angle - PI / 2 + 0.56 - yaw, 0, 'YXZ')
    camera.fov = clamp((80 + 12 * tall) * zoom, 38, 110)
    return
  }
  const look = angle + yaw
  const distance = (14.2 + tall * 1.4) * min(zoom, 1.12)
  const approaching = (1 - smooth(abs(boat.position.x), 5.7, 21)) * smooth(boat.position.z, 20, 30)
  const elevation = 0.263 + lerp(pitch, min(pitch, 0.055), approaching)
  const offsetR = distance * cos(elevation)
  const p = camera.position
  p.set(
    boat.position.x + offsetR * sin(look),
    0.51 + distance * sin(elevation),
    boat.position.z + offsetR * cos(look),
  )
  // Stay over clear water even when looking outward from the inner bank.
  const r = Math.hypot(p.x, p.z),
    k = clamp(r, 30.4, 60) / r
  p.x *= k
  p.z *= k
  // Keep both the camera and its sightline to the boat clear of the bridge.
  const closestToArch = boat.position.x * p.x <= 0 ? 0 : min(abs(boat.position.x), abs(p.x))
  const near = 1 - smooth(closestToArch, 3.24, 10.8)
  const under = near * smooth(p.z, 19, 30)
  if (under > 0) {
    const sideways = 1 - smooth(abs(p.x), 3.2, 10.9)
    p.z = lerp(p.z, clamp(p.z, 35.9, 51.1), under * sideways)
    p.y = lerp(p.y, min(2.16, p.y), under)
  }
  offset.subVectors(p, boat.position)
  const dir = Math.atan2(offset.x, offset.z)
  const lift = -Math.atan2(offset.y - 0.6, Math.hypot(offset.x, offset.z))
  const close = 1 - smooth(offset.length(), 4, 11)
  const rear = smooth(-cos(angle), -0.65, 0.72)
  const short = 1 - smooth(innerHeight, 440, 780)
  camera.fov = 60 + 27 * tall + 6 * rear + 11 * close
  camera.rotation.set(
    lift + 0.307 + 0.008 * tall + 0.039 * rear - 0.096 * close - 0.041 * short,
    dir,
    0,
    'YXZ',
  )
}

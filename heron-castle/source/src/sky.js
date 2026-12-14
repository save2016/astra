import { T, vec, PI, sin, cos } from './model.js'
const noise = `
float h(vec2 p) {
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
 p3+=dot(p3,p3.yzx+19.19);
 return fract((p3.x+p3.y)*p3.z);
}
float noise2(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1)),f.x),f.y);
}
float clouds(vec2 p){
 return .52*noise2(p)+.26*noise2(p*2.12+32.)+.14*noise2(p*4.3+62.)+.08*noise2(p*8.4);
}
`
export function outdoors(scene, renderer) {
  const skyTime = { value: 0 },
    mode = { value: 0 },
    sunDir = { value: vec(-0.47, 0.42, -0.8).normalize() }
  const sky = new T.Mesh(
    new T.SphereGeometry(322, 36, 18),
    new T.ShaderMaterial({
      side: T.BackSide,
      depthWrite: false,
      uniforms: { t: skyTime, mode, sunDir },
      vertexShader: `varying vec3 vDir;
   void main(){vDir=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.0);}`,
      fragmentShader: `
   varying vec3 vDir;
   uniform float t,mode;uniform vec3 sunDir;
   ${noise}
   void main(){
    vec3 d=normalize(vDir);
    float v=max(0.,d.y);
    bool dusk=mode==1.,night=mode==2.;
    float s=max(0.,dot(d,sunDir));
    vec3 lo=night?vec3(.26,.35,.52):dusk?vec3(1.,.73,.46):vec3(.97,.92,.78);
    vec3 hi=night?vec3(.025,.058,.165):dusk?vec3(.26,.22,.51):vec3(.105,.48,.81);
    vec3 mid=night?vec3(.105,.168,.36):dusk?vec3(.89,.43,.41):vec3(.43,.77,.96);
    vec3 col=mix(lo,mid,smoothstep(.0,.24,v));
    col=mix(col,hi,smoothstep(.16,.77,v));
    col+=pow(s,7.)*(dusk?vec3(.34,.31,.07):night?vec3(.07,.06,.15):vec3(.23,.21,.12));
    if(v>.012){
     vec2 p=d.xz/(v+.12)*1.63+vec2(.009*t,0.);
     float f=clouds(p)*.85+.15*clouds(p*4.);
     float a=smoothstep(.48,.565,f)*smoothstep(.02,.185,v);
     vec3 cloud=mix(vec3(.84,.91,.98),vec3(1.,.994,.922),smoothstep(.45,.64,f));
     if(dusk) cloud=mix(vec3(.76,.36,.44),vec3(1.,.86,.62),smoothstep(.43,.68,f));
     if(night) cloud=vec3(.21,.23,.42);
     col=mix(col,cloud,a*(night?.38:.93));
     if(night){
       vec2 starUV=(d.xz/(v+.38))*186.;
       float light=step(.975,h(floor(starUV)))*(1.-smoothstep(0.,.18,length(fract(starUV)-.5)));
       col+=light*smoothstep(.08,.36,v)*(.8+.2*sin(2.*t+starUV.x));
     }
    }
    col=mix(col,vec3(1.,1.,.91),smoothstep(.9987,.999,s));
    col+=pow(s,260.)*(night?.165:.29);
    gl_FragColor=vec4(pow(col,vec3(2.2)),1.);
    #include <colorspace_fragment>
   }`,
    }),
  )
  sky.frustumCulled = false
  sky.renderOrder = -20
  scene.add(sky)
  const hemi = new T.HemisphereLight(),
    sun = new T.DirectionalLight()
  scene.add(hemi, sun, sun.target)
  sun.castShadow = true
  const sc = sun.shadow.camera
  Object.assign(sc, { left: -38, right: 38, top: 39, bottom: -37, far: 164, near: 1 })
  sc.updateProjectionMatrix()
  sun.shadow.mapSize.setScalar(2048)
  sun.shadow.bias = -0.00023
  sun.shadow.normalBias = 0.035
  sun.shadow.autoUpdate = false
  scene.fog = new T.FogExp2(0xb6dbe7, 0.008)
  const landLights = []
  function setMode(index) {
    mode.value = index
    const [h, g, hi, ss, si, dir, fog, orient] = [
      [0xfff6f0, 0xacc8f8, 1.71, 0xffe8c9, 2.62, [-63, 54, 4], 0xbcdfe8, [-0.28, 0.46, -0.86]],
      [0xffbaba, 0xbda4e1, 1.29, 0xffa04c, 3.56, [-64, 23, 12], 0xffb885, [-0.76, 0.17, 0.4]],
      [0x96b8ff, 0x7f8aba, 0.73, 0x93bcff, 1.05, [21, 42, -50], 0x344978, [0.9, 0.39, -0.38]],
    ][index]
    hemi.color.setHex(h)
    hemi.groundColor.setHex(g)
    hemi.intensity = hi
    sun.color.setHex(ss)
    sun.intensity = si
    sun.position.fromArray(dir)
    sun.target.position.y = 5
    sunDir.value.fromArray(orient).normalize()
    scene.fog.color.setHex(fog)
    sun.shadow.needsUpdate = true
    for (const light of landLights) light.intensity = [0, 25, 72][index]
  }
  for (const p of [
    [0, 8, 7],
    [-7.7, 6, 20],
    [16.27, 8, 7],
    [-9, 7, -17],
    [15, 8, -13],
    [-19.5, 7, 4],
  ]) {
    const l = new T.PointLight(0xff9d39, 0, 17, 1.7)
    l.position.fromArray(p)
    scene.add(l)
    landLights.push(l)
  }
  setMode(0)
  const reflection = new T.WebGLRenderTarget(800, 450, { type: T.HalfFloatType, depthBuffer: true })
  if (!renderer.extensions.has('EXT_color_buffer_float')) reflection.texture.type = T.UnsignedByteType
  const mirror = new T.PerspectiveCamera()
  const mirrorPV = new T.Matrix4(),
    boat = { value: vec() },
    boatDir = { value: new T.Vector2() },
    speed = { value: 0 }
  const water = new T.Mesh(
    new T.PlaneGeometry(202, 202),
    new T.ShaderMaterial({
      uniforms: {
        reflection: { value: reflection.texture },
        mirrorPV: { value: mirrorPV },
        t: skyTime,
        mode,
        boat,
        boatDir,
        speed,
      },
      vertexShader: `
   varying vec3 vPos;varying vec4 vMirror;
   uniform mat4 mirrorPV;
   void main(){
    vec4 world=modelMatrix*vec4(position,1.);
    vPos=world.xyz;vMirror=mirrorPV*world;
    gl_Position=projectionMatrix*viewMatrix*world;
   }`,
      fragmentShader: `
   varying vec3 vPos;varying vec4 vMirror;
   uniform sampler2D reflection;uniform float t,mode,speed;
   uniform vec3 boat;uniform vec2 boatDir;
   ${noise}
   void main(){
    vec2 p=vPos.xz;
    vec3 view=normalize(cameraPosition-vPos);
    float dist=length(cameraPosition-vPos);
    float rad=length(p);

    vec2 u=p*vec2(1.,2.7)+vec2(.25*t,.43*t);
    float r1=noise2(u)+.47*noise2(p*vec2(4.,8.)-t*.41);
    float r2=noise2(p*vec2(2.4,1.4)-t*.34);
    float wave=sin(p.y*4.9+p.x*2.3+2.*t+5.*r2)+sin(2.7*p.x-5.3*p.y-1.84*t+4.*r1);
    wave*=1.-.68*smoothstep(.37,.76,view.y);
    vec2 q=p-boat.xz;
    float along=dot(q,boatDir);
    float aside=dot(q,vec2(-boatDir.y,boatDir.x));
    float boatDist=length(vec2(along*.42,aside));
    float wake=abs(aside)-(.89-along*.18);
    float trail=exp(-8.*abs(wake+.09*wave))*(1.-smoothstep(.3,2.32,along))*smoothstep(-14.,-1.,along);
    float ring=sin(boatDist*14.-4.*t+wave)*exp(-2.*abs(boatDist-1.28));
    vec2 offset=vec2(r2-.5+.066*wave,r1-.71+wave*.135+.32*ring+trail)*vec2(.011,.032);
    vec2 uv=.5+.5*vMirror.xy/vMirror.w+offset;
    vec3 refl=texture2D(reflection,clamp(uv,.001,.999)).rgb;
    float f=pow(1.-clamp(view.y+.032*wave,.02,1.),3.);
    float shallow=1.-smoothstep(24.,35.,rad+wave*.6);
    shallow+=smoothstep(54.,66.,rad+wave*.3);
    vec3 deep=mode==2.?vec3(.003,.025,.062):mode==1.?vec3(.068,.118,.193):vec3(.008,.197,.293);
    vec3 teal=mode==2.?vec3(.012,.095,.117):mode==1.?vec3(.155,.22,.245):vec3(.03,.586,.469);
    vec3 col=mix(deep,teal,shallow*.8+.13+.13*wave);
    col=mix(col,refl*vec3(.76,.91,1.),.16+.59*f);
    col*=.46+.54*smoothstep(.74,1.54,boatDist+.064*wave);
    float foam=(smoothstep(.865,1.,r1)*.69+.3)*trail*(.28+abs(speed)*.124);
    foam+=smoothstep(.61,.96,ring)*.38;
    float glint=smoothstep(1.25,1.422,r1+.1*wave)*(1.-smoothstep(8.,52.,dist));
    float edge=(1.-smoothstep(.0,.127,abs(rad-26.6-.31*wave)))*.27*step(.48,r2);
    float shade=(1.-smoothstep(1.6,3.6,abs(p.x-4.3)))*smoothstep(19.,21.,p.y);
    col*=1.-shade*(mode==0.?.24:.06);
    col+=vec3(.67,.91,1.)*(glint+foam+edge)*(mode==2.?.24:.88);
    gl_FragColor=vec4(col,1.);
    #include <colorspace_fragment>
   }`,
    }),
  )
  water.rotation.x = -PI * 0.5
  scene.add(water)
  function renderWater(camera, pose) {
    boat.value.copy(pose.position)
    boatDir.value.set(cos(pose.rotation.y), -sin(pose.rotation.y))
    speed.value = pose.userData.speed || 0
    camera.updateMatrixWorld()
    mirror.position.copy(camera.position)
    mirror.position.y *= -1
    const dest = camera.getWorldDirection(vec())
    dest.y *= -1
    mirror.up.set(0, -1, 0)
    mirror.lookAt(dest.add(mirror.position))
    mirror.near = camera.near
    mirror.far = camera.far
    mirror.fov = camera.fov
    mirror.aspect = camera.aspect
    mirror.updateProjectionMatrix()
    mirror.updateMatrixWorld()
    // Clip the virtual camera at the surface so that underwater rocks never cover the reflection.
    const plane = new T.Plane(vec(0, 1, 0), 0).applyMatrix4(mirror.matrixWorldInverse)
    const cp = new T.Vector4(...plane.normal.toArray(), plane.constant)
    const el = mirror.projectionMatrix.elements
    const q = new T.Vector4(Math.sign(cp.x) / el[0], Math.sign(cp.y) / el[5], -1, (1 + el[10]) / el[14])
    cp.multiplyScalar(2 / cp.dot(q))
    el[2] = cp.x
    el[6] = cp.y
    el[10] = cp.z + 1
    el[14] = cp.w
    mirrorPV.multiplyMatrices(mirror.projectionMatrix, mirror.matrixWorldInverse)
    water.visible = false
    renderer.setRenderTarget(reflection)
    renderer.render(scene, mirror)
    renderer.setRenderTarget(null)
    water.visible = true
  }
  function resize(w, h) {
    const s = Math.min(0.64, 1024 / Math.max(w, h))
    reflection.setSize(Math.ceil(w * s), Math.ceil(h * s))
  }
  return {
    setMode,
    renderWater,
    resize,
    updateTime(t) {
      skyTime.value = t
    },
  }
}

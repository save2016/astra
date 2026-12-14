flush()
phase('调校天光',84)
const skyUniform={
 globe:{value:daySky},turn:{value:.1},tint:{value:col(0xfff6e9)},air:{value:col(0xe8ddd1)},strength:{value:1.1},lightDir:{value:vec(-.8,.71,.5)}
}
const sky=new T.Mesh(new T.SphereGeometry(2160,48,28),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,uniforms:skyUniform,
 vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 dir;uniform sampler2D globe;uniform vec3 tint,air,lightDir;uniform float turn,strength;
 void main(){
 vec3 d=normalize(dir);
 vec2 uv=vec2(fract(atan(d.z,d.x)/6.2831853+.5+turn),asin(clamp(d.y*.94,0.,1.))/3.14159265+.5);
 vec3 c=texture2D(globe,uv).rgb*strength*tint;
 c=c/(.77+c*.57);
 float facing=max(0.,dot(d,normalize(lightDir)));
 c+=vec3(1.,.74,.38)*(.48*pow(facing,9.)+2.*pow(facing,200.));
 c=mix(air,c,smoothstep(-.035,.19,d.y)*.94);
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`}))
scene.add(sky);permanent.add(sky)
const target=new T.WebGLRenderTarget(1,1,{samples:4,depthTexture:new T.DepthTexture(1,1),colorSpace:T.SRGBColorSpace,minFilter:T.NearestFilter,magFilter:T.NearestFilter})
const screen=new T.Scene(),screenCamera=new T.OrthographicCamera(-1,1,1,-1,0,1)
const grade={image:{value:target.texture},zbuf:{value:target.depthTexture},size:{value:new T.Vector2()},near:{value:.12},far:{value:2600},warm:{value:.05}}
const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
 uniforms:grade,
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 v;uniform sampler2D image,zbuf;uniform vec2 size;uniform float near,far,warm;
 float depth(vec2 q){return near*far/(far-texture2D(zbuf,q).x*(far-near));}
 float random(vec2 st){return fract(52.982*fract(dot(st,vec2(.0671,.00584))));}
 void main(){
 vec3 c=texture2D(image,v).rgb;
 float z=depth(v);float ao=0.;
 if(z<270.){
 float r=random(gl_FragCoord.xy);
 for(int k=0;k<10;k++){
 float t=float(k)+r,angle=2.4*t;
 vec2 offset=vec2(cos(angle),sin(angle))*(1.5+t*t*.16)/size;
 float a=z-depth(v+offset),b=z-depth(v-offset);
 float span=max(z*.012,.18);
 ao+=max(0.,(a+b-.002*z)/span)*exp(-2.*(abs(a)+abs(b))/span);
 }
 }
 c*=1.-min(.42,ao*.32);
 c*=vec3(1.+warm,.997,1.-warm*.6);
 c=c*(1.10+.12*c)/(1.+.27*c);
 c=pow(max(c,vec3(0.)),vec3(1.045));
 float f=length(v-.5);c*=1.03-.38*f*f;
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 gl_FragColor.rgb+=(random(gl_FragCoord.xy)-.5)*.013;
 }`}))
screen.add(quad)
let air=false,season=2,time=0,dirty=true
function sunUpdate(){
 const eve=time===2,noon=time===1
 const snow=season===3
 skyUniform.globe.value=eve?duskSky:daySky
 skyUniform.turn.value=eve?.316:[.047,.64,.17,.453][season]
 skyUniform.strength.value=eve?.74:noon?1.35:1.24
 skyUniform.tint.value.set(eve?0xffc3ac:snow?0xc9d9ec:[0xfff9f7,0xcfe9ff,0xfff3e6][season])
 let fog=eve?0xf1b184:snow?0xd8e2ef:0xe0dace
 scene.fog.color.set(fog);skyUniform.air.value.set(fog)
 sun.color.set(eve?0xffa565:noon?0xfff1d9:snow?0xfff1de:[0xffeacb,0xfff2d9,0xffddad][season])
 sun.intensity=eve?2.65:noon?3.3:snow?2.45:3.1
 hem.color.set(eve?0xffebe0:0xe6eeff);hem.groundColor.set(eve?0xe5bba4:0xe8ccc1)
 hem.intensity=eve?1.03:1.39
 skyUniform.lightDir.value.set(eve?-1:noon?-.45:.8,eve?.32:noon?1.35:[.88,1.32,.72,.57][season],eve?.38:noon?.6:.66).normalize()
 grade.warm.value=eve?.075:snow?-.045:.016
 for(let [tile,c] of tileShades){tile.map=snow?snowy:slate;tile.color.set(snow?white:c)}
 summerTrees.color.copy(evergreen.color);springTrees.color.copy(foliage.color)
 hanging.color.set([0x9caf52,0x6d9c38,0xdba238,0xdddfe1][season])
 willow.color.copy(hanging.color)
 blooms.color.set([0xffc0c9,0xee879a,0xd99361,0xdce5e6][season])
 lotusM.color.set([0x96ad38,0x6a913d,0x936d39,0xc3c4c8][season])
 roofMat.map=snow?snowy:goldTile;ridgeMat.color.set(snow?0xe1e6e8:0xf7aa26)
 for(let [material,base,ice,shade] of paved){
 material.map=snow?ice:base;material.bumpScale=snow?.009:.036
 if(snow)material.color.set(0xeaf3fb)
 else material.color.copy(shade)
 }
 renderer.shadowMap.needsUpdate=true;dirty=true
}

const previewBuffer=new T.WebGLRenderTarget(1,1,{depthTexture:new T.DepthTexture(1,1),colorSpace:T.SRGBColorSpace})
let shadowKey=''
function updateLod(){
 const p=cam.position,chunks=current.pieces
 const X=air?focus.x:Math.round(p.x/36)*36,Z=air?focus.z:Math.round(p.z/36)*36
 let extent=air?max(145,min(760,radius*.75)):158
 let key=[area,X,Z,Math.ceil(extent/30),air].join()
 if(key===shadowKey)return
 shadowKey=key
 for(let item of chunks)item.o.visible=true
 for(let [o,c,r] of lods)o.visible=area===8||(area&&air&&r>350)||c.distanceToSquared(p)<r*r
 if(!area&&!air&&Math.abs(p.x)<64){
 // Solid buildings and gate terraces hide the precincts beyond them.
 const edge=[-560,-478,-389,-354,-310,-216,-121,-65,0,209,374]
 const behind=edge.filter(v=>v<p.z-15).at(-2)??-950
 const ahead=edge.filter(v=>v>p.z+15)[1]??750
 for(let item of chunks){
 const {o,c,r}=item
 if((c.z+r<behind-18||c.z-r>ahead+18||Math.abs(c.x)-r>151)&&r<196)o.visible=false
 }
 }
 const R=extent*2
 sun.target.position.set(X,0,Z);sun.position.copy(skyUniform.lightDir.value).multiplyScalar(R+100).add(sun.target.position)
 const c=sun.shadow.camera
 Object.assign(c,{left:-extent,right:extent,top:extent,bottom:-extent,near:.5,far:R*2+200})
 c.updateProjectionMatrix()
 renderer.shadowMap.needsUpdate=true
}
function resize(){
 cam.aspect=innerWidth/innerHeight
 renderer.setPixelRatio(min(devicePixelRatio,1.7,Math.sqrt(2900000/(innerWidth*innerHeight))))
 renderer.setSize(innerWidth,innerHeight)
 target.setSize(canvas.width,canvas.height)
 const factor=low?.52:.83
 previewBuffer.setSize(Math.round(canvas.width*factor),Math.round(canvas.height*factor));grade.size.value.set(canvas.width,canvas.height)
 dirty=true
}
function draw(fast=false){
 updateLod()
 waterMirror.visible=area?area!==8&&area!==6&&(!air||radius<230):!air&&(cam.position.x< -415||abs(cam.position.z-300)<60)
 sky.visible=area!==8;renderer.setClearColor(area===8?0x302b26:0);grade.far.value=cam.far=area===8?5500:2600
 cam.near=air?1.2:.115;grade.near.value=cam.near
 cam.updateProjectionMatrix();sky.position.copy(cam.position)
 scene.fog.density=area===8?.000175:air?min(.00051,.285/radius):season===3?.0033:area?.00172:.00185
 const buffer=fast?previewBuffer:target
 grade.image.value=buffer.texture;grade.zbuf.value=buffer.depthTexture
 grade.size.value.set(buffer.width,buffer.height)
 renderer.setRenderTarget(buffer);renderer.render(scene,cam)
 renderer.setRenderTarget(null);renderer.render(screen,screenCamera)
 dirty=false
}
sunUpdate()
resize();window.addEventListener('resize',resize)

import {Reflector} from "./reflect.js"
import * as T from './three.js'
import {RGBELoader} from './hdr.js'
const $=s=>document.getElementById(s)
function phase(text,n){$('bar').style.width=n+'%';$('phase').textContent=text}
const pi=Math.PI, sin=Math.sin,cos=Math.cos, abs=Math.abs, min=Math.min,max=Math.max,
clamp=T.MathUtils.clamp,vec=(...p)=>new T.Vector3(...p),col=c=>new T.Color(c)
let seed=1785
function random(){seed=seed*16807%2147483647;return seed/2147483647}
const any=a=>a[Math.floor(random()*a.length)]
const frameWait=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
const canvas=document.createElement('canvas')
const context=canvas.getContext('webgl2',{alpha:false,antialias:false})
if(!context){phase('需要支持 WebGL 2 的浏览器，请打开硬件加速。',0);throw Error('No WebGL')}
const renderer=new T.WebGLRenderer({canvas,context})
document.body.append(canvas)
const scene=new T.Scene(),cam=new T.PerspectiveCamera(47,1,.12,2600)
scene.fog=new T.FogExp2(0xe5dfd4,.0017)
const sun=new T.DirectionalLight(0xffe0b5,3),hem=new T.HemisphereLight(0xfffeff,0xcbad96,1.4)
scene.add(sun,hem,sun.target)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
renderer.shadowMap.needsUpdate=true
const low=innerWidth<720 || /swiftshader|llvmpipe/i.test(context.getParameter(context.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL||context.RENDERER))
sun.castShadow=true;sun.shadow.mapSize.setScalar(low?2048:4096)
sun.shadow.normalBias=.045;sun.shadow.bias=-.00013
phase('铺设青砖与琉璃',19)
const asset=name=>name
const readImg=async file=>{const a=new Image();a.src=asset(file);await a.decode();return a}
const [plasterSrc,marbleSrc,pavingSrc,brickSrc,daySky,duskSky]=await Promise.all([
 ...['plaster.jpg','marble.jpg','paving.jpg','brick.jpg'].map(readImg),
 ...['day.hdr','evening.hdr'].map(n=>new RGBELoader().loadAsync(asset(n))),document.fonts.load('48px Kai')
])
function texture(w,h,draw,repeatX=1,repeatY=1){
 const c=document.createElement('canvas');c.width=w;c.height=h
 draw(c.getContext('2d'),w,h)
 let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;t.repeat.set(repeatX,repeatY)
 return t
}
function mono(img,gain=1,contrast=1){
 return texture(1024,1024,(a,w,h)=>{
 a.filter='grayscale(100%) contrast('+contrast+') brightness('+gain+')'
 a.drawImage(img,0,0,w,h);a.filter='none'
 })
}
const limestone=mono(marbleSrc,1.19,.74),brickmap=mono(brickSrc,2.28,.81),granite=mono(pavingSrc,1.68,.92),lime=mono(plasterSrc,1.46,.72)
const basic=(color,opts={})=>new T.MeshLambertMaterial({color,...opts})
const shiny=(color,shininess=23,specular=0x373331,opts={})=>new T.MeshPhongMaterial({color,specular,shininess,...opts})
const plain=basic('white'),wood=shiny(0xffffff,20,0x211815,{map:lime}),stone=shiny(0xffffff,9,0x171612,{map:limestone,bumpMap:limestone,bumpScale:.02}),metal=shiny(0xffffff,32,0x917654),plaster=basic(0xffffff,{map:lime})
const copper=0x514431,verdigris=0x3b534b,gild=0xf0b445,brass=0xc99134,red=0xb82a17,red2=0x851d13,red3=0x4b0c08,ochre=0xc57d14,navy=0x113348,green=0x10675c,white=0xf5f2e9,ash=0xbeb9b1,coal=0x3f4247
const goldTile=texture(256,512,(a,w,h)=>{
 const g=a.createLinearGradient(0,0,w,0)
 for(let [t,c] of [[0,'#7a410b'],[.06,'#b26613'],[.15,'#ffcb4e'],[.21,'#ffdf78'],[.29,'#fdbc38'],[.39,'#8c4d0a'],[.42,'#633609'],[.48,'#bd7814'],[.65,'#e09315'],[.91,'#f2b036'],[1,'#aa6811']])g.addColorStop(t,c)
 a.fillStyle=g;a.fillRect(0,0,w,h)
 for(let j=0;j<4;j++){
 let y=j*h/4
 a.fillStyle='#59260070';a.fillRect(0,y,w,8);a.fillStyle='#fff4b45e';a.fillRect(0,y+8,w,5)
 a.fillStyle='#421e0026';a.fillRect(0,y,w,23)
 }
 for(let i=0;i<9000;i++){a.fillStyle=random()<.5?'#6131111c':'#fff5d21f';a.fillRect(random()*w,random()*h,random()*5,random()*5)}
})
let roofMat=shiny('white',31,0x6e5530,{map:goldTile,side:T.DoubleSide,bumpMap:goldTile,bumpScale:.052})
const snowy=texture(256,512,(a,w,h)=>{
 a.drawImage(goldTile.image,0,0);a.globalCompositeOperation='source-atop'
 let g=a.createLinearGradient(0,0,w,0);['#96a3adcc','#fffdf9fa','#d6e3efdd','#f3f8fafd','#b3bfc9fb'].forEach((c,i)=>g.addColorStop(i*.25,c));a.fillStyle=g;a.fillRect(0,0,w,h)
})
const ridgeMat=shiny(0xf7aa26,42,0x9b763a)
function rosette(a,x,y,r,n=10){
 a.save();a.translate(x,y);a.lineWidth=max(.75,r*.043);a.strokeStyle='#fed679'
 for(let i=0;i<n;i++){
 a.rotate(2*pi/n);a.beginPath();a.ellipse(0,r*.52,r*.15,r*.45,0,0,pi*2);a.stroke()
 }
 a.fillStyle='#ffcd5e';a.beginPath();a.arc(0,0,r*.19,0,pi*2);a.fill();a.restore()
}
function cloud(a,x,y,r,ink){
 a.save();a.translate(x,y);a.strokeStyle=ink;a.lineWidth=1.6
 for(let k=0;k<3;k++){
 a.rotate(pi*2/3);a.beginPath()
 for(let j=0;j<90;j++){let t=j*.104,rr=(1-j/96)*r;a.lineTo(cos(t)*rr+r*.77,sin(t)*rr)}
 a.stroke()
 }
 a.restore()
}
function dragon(a,x,y,r,ink='#efc15f'){
 a.save();a.translate(x,y);a.scale(r/100,r/100)
 a.strokeStyle=ink;a.fillStyle=ink
 for(let k=0;k<120;k++){
 let t=k/119*2.85*pi-.64,rr=83-k*.55,u=cos(t)*rr,v=sin(t)*rr
 a.save();a.translate(u,v);a.rotate(t)
 a.lineWidth=1.35;a.beginPath();a.arc(0,0,8+k*.024,.12,pi-.12);a.stroke()
 a.beginPath();a.moveTo(6,-2);a.lineTo(19,-5);a.lineTo(8,1);a.fill();a.restore()
 if(k%30===7){
 a.beginPath();a.lineWidth=3;a.moveTo(u,v);a.lineTo(u*.65,v*.82);a.lineTo(u*.62+13,v*.52);a.stroke()
 for(let j=-2;j<3;j++){a.beginPath();a.moveTo(u*.62+13,v*.52);a.lineTo(u*.62+14+j*5,v*.52-12+abs(j)*3);a.stroke()}
 }
 }
 for(let k of [-1,1]){
 a.lineWidth=4;a.beginPath();a.moveTo(k*5,-4);a.bezierCurveTo(k*37,-40,k*2,-18,k*26,-45);a.stroke()
 a.beginPath();a.ellipse(k*9,0,9,7,0,0,2*pi);a.fill();a.lineWidth=1.5
 a.beginPath();a.moveTo(k*4,19);a.bezierCurveTo(k*24,36,k*25,-10,k*51,8);a.stroke()
 }
 a.fillRect(-11,1,23,17);a.fillRect(-13,21,26,4);a.restore()
}
const beamMap=texture(1024,192,(a,w,h)=>{
 a.fillStyle='#092941';a.fillRect(0,0,w,h)
 a.strokeStyle='#e7b653';a.lineWidth=3
 for(let y of [6,13,h-13,h-6]){a.beginPath();a.moveTo(0,y);a.lineTo(w,y);a.stroke()}
 for(let k of [1,-1]){
 a.save();a.translate(k>0?0:w,0);a.scale(k,1)
 a.fillStyle='#167060';a.beginPath();a.moveTo(4,19);a.lineTo(284,19);a.lineTo(334,93);a.lineTo(284,173);a.lineTo(4,173);a.closePath();a.fill();a.stroke()
 for(let i=0;i<5;i++)for(let j=0;j<2;j++)cloud(a,37+i*53,50+85*j,14,'#f3cc74')
 dragon(a,140,95,67)
 for(let j=0;j<2;j++){a.lineWidth=4;a.beginPath();a.moveTo(310+12*j,19);a.quadraticCurveTo(422+j*20,108,310+12*j,173);a.stroke()}
 for(let i=0;i<3;i++)cloud(a,407,43+54*i,13,'#69ba9f')
 a.restore()
 }
 dragon(a,512,96,75);a.strokeStyle='#e5bf63';a.lineWidth=2;a.beginPath();a.ellipse(512,96,88,77,0,0,pi*2);a.stroke()
})
const beam=basic('white',{map:beamMap})
const panelTexture=texture(512,768,(a,w,h)=>{
 a.fillStyle='#3e100c';a.fillRect(0,0,w,h)
 for(let i=0;i<4;i++){
 let x=i*128;a.fillStyle='#8c2115';a.fillRect(x+3,2,122,764)
 a.lineWidth=1.5;a.strokeStyle='#cb8039';a.strokeRect(x+9,9,110,750)
 for(let y of [17,131,496,579]){
 let ht=({17:99,131:347,496:65,579:162})[y]
 a.fillStyle=y<490?'#211716':'#68140d';a.fillRect(x+14,y,100,ht)
 a.strokeStyle='#b65120';a.lineWidth=3;a.strokeRect(x+14,y,100,ht)
 if(y<490){
 a.save();a.beginPath();a.rect(x+16,y+2,96,ht-4);a.clip()
 for(let v=0;v<ht+20;v+=25)for(let u=0;u<=100;u+=25){
 let X=x+u+14,Y=y+v
 a.lineWidth=2.8;a.strokeStyle='#a7451e';a.beginPath();a.moveTo(X-12.5,Y);a.lineTo(X,Y-12.5);a.lineTo(X+12.5,Y);a.lineTo(X,Y+12.5);a.closePath();a.stroke()
 a.fillStyle='#ecb958';a.fillRect(X-2.5,Y-2.5,5,5)
 }
 a.restore()
 }else{dragon(a,x+64,y+ht/2,min(41,ht*.43),'#ce8138');for(let n of [-1,1])cloud(a,x+64+n*30,y+ht*.15,7,'#a34e21')}
 }
 for(let v of [122,486,570,749])for(let u of [11,117]){a.fillStyle='#f3b34e';a.fillRect(x+u-6,v-4,12,8)}
 }
})
const panelMat=basic('white',{map:panelTexture,side:T.DoubleSide})
const coffer=texture(256,256,(a,w,h)=>{
 a.fillStyle='#113638';a.fillRect(0,0,w,h)
 for(let j of [4,11,24,28,34]){a.lineWidth=j===24?12:2;a.strokeStyle=j===24?'#8c2a14':'#f1b74b';a.strokeRect(j,j,w-2*j,h-2*j)}
 dragon(a,128,128,84);for(let x of [55,201])for(let y of [55,201])rosette(a,x,y,19)
})
const slabMap=texture(512,1024,(a,w,h)=>{
 a.drawImage(limestone.image,0,0,w,h)
 a.strokeStyle='#928e83';a.lineWidth=3
 for(let i of [8,20,40])a.strokeRect(i,i,w-i*2,h-i*2)
 for(let i=0;i<65;i++)cloud(a,60+random()*390,50+random()*920,12+random()*16,'#8f847463')
 for(let j of [0,1])for(let y of [185,510,835])dragon(a,256+j*3,y+j*4,149,j?'#fffbed':'#625a50')
})
const carved=basic('white',{map:slabMap})
const railMap=texture(384,160,(a,w,h)=>{
 a.drawImage(limestone.image,0,0,w,h)
 for(let k=0;k<2;k++){
 a.save();a.translate(k*3,k*4);a.strokeStyle=k?'#fffef8':'#837768';a.lineWidth=3
 for(let i of [9,17])a.strokeRect(i,i,w-2*i,h-2*i)
 for(let i of [52,111,270,327])cloud(a,i,80,16,a.strokeStyle)
 dragon(a,192,80,55,a.strokeStyle);a.restore()
 }
})
const railStone=basic('white',{map:railMap})
phase('勾勒斗拱与和玺彩画',38)
await frameWait()
// World axes are metres. The centre of Taihe Dian is the local origin.
const cube=new T.BoxGeometry(),round=new T.CylinderGeometry(.5,.5,1,12),thin=new T.CylinderGeometry(.5,.5,1,6),orbGeo=new T.SphereGeometry(.5,14,10),smallOrb=new T.IcosahedronGeometry(.5,0),plane=new T.PlaneGeometry(),ring=new T.TorusGeometry(.44,.06,7,18)
const batches=new Map(),tmp=new T.Object3D(),lods=[],blocks=[],terraces=[],ramps=[]
let detail=0
const up=vec(0,1,0),rotation=(x=0,y=0,z=0)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z,'YXZ'))
function group(g,m,x,z){
 let cell=detail?82:133
 let key=[g.id,m.id,detail,Math.floor((x+cell/2)/cell),Math.floor((z+cell/2)/cell)].join('_')
 if(!batches.has(key))batches.set(key,{g,m,detail,p:[],c:[]})
 return batches.get(key)
}
function add(g,c,x,y,z,w,h,d,rot=0,m=plain){
 let b=group(g,m,x,z)
 tmp.position.set(x,y,z);tmp.scale.set(w,h,d)
 if(typeof rot==='number')tmp.rotation.set(0,rot,0);else tmp.quaternion.copy(rot)
 tmp.updateMatrix();tmp.matrix.toArray(b.p,b.p.length);col(c).toArray(b.c,b.c.length)
}
const box=(...p)=>add(cube,...p),cyl=(...p)=>add(round,...p),
 orb=(...p)=>add(orbGeo,...p),bead=(...p)=>add(smallOrb,...p),
 face=(c,x,y,z,w,h,rot,m)=>add(plane,c,x,y,z,w,h,1,rot,m)
function bar(a,b,d,c,g=thin,m=plain){
 const v=vec(...a),u=vec(...b).sub(v),l=u.length()
 if(l<.0001)return
 v.addScaledVector(u,.5)
 add(g,c,...v,d,l+.012,d,new T.Quaternion().setFromUnitVectors(up,u.normalize()),m)
}
function mesh(g,m,x=0,y=0,z=0,shadows=true){
 const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=shadows;o.receiveShadow=true;scene.add(o)
 if(detail){g.computeBoundingSphere();lods.push([o,g.boundingSphere.center.clone().add(o.position),g.boundingSphere.radius+detail])}
 return o
}
function flush(){
 for(let {g,m,p,c,detail:range} of batches.values()){
 const o=new T.InstancedMesh(g,m,p.length/16)
 o.instanceMatrix.array.set(p);o.instanceColor=new T.InstancedBufferAttribute(new Float32Array(c),3)
 o.castShadow=g!==smallOrb&&g!==thin&&g!==ring&&range!==83&&(g!==plane||m===panelMat);o.receiveShadow=true;scene.add(o)
 o.computeBoundingSphere()
 const far=g===thin||g===smallOrb?188:g===round?235:g===orbGeo||g===vesselShape||g===ring?196:0
 if(far||range)lods.push([o,o.boundingSphere.center,o.boundingSphere.radius+(range||far),true])
 }
 batches.clear()
}
function blocked(x,z,w,d){blocks.push([x,z,w/2,d/2])}
function paving(x,z,w,d,y,src=granite,color=0xe2dcd2,repeatX=8,repeatY=8){
 const t=src.clone();t.repeat.set(w/repeatX,d/repeatY);t.needsUpdate=true
 const mat=shiny(color,21,0x24211d,{map:t,bumpMap:t,bumpScale:.036})
 if(src===brickmap){
 const snow=winterBrick.clone()
 snow.repeat.copy(t.repeat);snow.needsUpdate=true
 paved.push([mat,t,snow,mat.color.clone()])
 }
 let o=mesh(new T.PlaneGeometry(w,d),mat,x,y,z,false);o.rotation.x=-pi/2
 return mat
}
function geometry(p,u,i){
 let g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setIndex(i);g.computeVertexNormals();return g
}
function ridgeBeast(x,y,z,dx,dz,scale,index){
 const s=scale
 let head=[x+dx*s*.23,y+.43*s,z+dz*s*.23]
 bead(ochre,x,y+.22*s,z,.33*s,.43*s,.53*s,Math.atan2(dx,dz),metal)
 bead(0xefaa30,...head,.31*s,.34*s,.3*s,0,metal)
 bar([x,y+.28*s,z],head,.21*s,gild,thin,metal)
 bar([x-dx*s*.22,y+.24*s,z-dz*s*.22],[x-dx*s*.29,y+s*(.39+.13*(index%3)),z-dz*s*.29],.09*s,gild)
 if(index%2===0)bar(head,[head[0]-.11*s*dx,head[1]+.22*s,head[2]-.11*s*dz],.077*s,gild)
}
function chiwen(x,y,z,sign,s){
 const r=sign*s
 for(let i=0;i<9;i++){
 let f=i/8,X=x+r*(.23+.5*sin(f*pi)-f*f*.77)
 orb(i%2?0xcf7910:0xe39d20,X,y+s*(.53+2.55*f),z,s*(2.1-1.72*f),s*(.88-.45*f),s*(1.08-.69*f),0,metal)
 }
 for(let k of [-1,1]){
 orb(gild,x+r*.26,y+1.39*s,z+k*.42*s,s*.78,s*.77,s*.26,0,metal)
 bead(ochre,x+r*.11,y+1.46*s,z+k*.56*s,.32*s,.27*s,.13*s)
 for(let j=0;j<4;j++)bar([x+1.1*r,y+s*(.73+.37*j),z+k*s*.26],[x+1.53*r,y+s*(.99+.37*j),z+k*s*.34],.17*s,gild)
 }
 bar([x-.29*r,y+1.67*s,z],[x-.55*r,y+3.05*s,z],.18*s,gild)
}
function roof(x,y,z,w,d,h,{skirt=0,quality=1,animals=5,gable=false}={}){
 const a=w/2,b=d/2,run=skirt||b,L=a-run,scale=min(1.03,max(.34,w/64)),kick=min(1.55,run*.25,w*.024)
 const tip=skirt?min(h*.32,.54):0
 const p=[],u=[],idx=[]
 function at(s,t,f){
 let k=1-f,halfW=a-run*(gable&&!skirt?min(.38,f):f)
 let X=s%2?halfW:t*halfW,Z=s%2?t*(b-run*f):b-run*f
 if(s>=2){X=-X;Z=-Z}
 let rise=h*(f*(skirt?.58:.42)+f*f*(skirt?.42:.58))
 let up=kick*Math.pow(k,2.4)*Math.pow(abs(t),7)
 return [x+X,y+rise+up,z+Z]
 }
 for(let s=0;s<4;s++){
 const nx=quality===2?72:quality?32:8,ny=quality===2?18:quality?10:4
 for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
 const P=at(s,i*2/nx-1,j/ny),n=p.length/3
 if(gable&&!skirt&&s%2&&j/ny>.38){P[0]+=(s===1?-.065:.065)}
 p.push(...P);u.push(((s%2?P[2]:P[0])+.1)/.295,j/ny*Math.hypot(h,run)/1.12)
 if(i&&j){
 let a=n-nx-2,b=n-nx-1,c=n,d=n-1
 if(s%2)idx.push(a,d,c,a,c,b);else idx.push(a,b,c,a,c,d)
 }
 }
 if(!quality)continue
 const n=quality===2?48:22
 for(let j=0;j<n;j++){
 let A=at(s,j*2/n-1,0),B=at(s,(j+1)*2/n-1,0)
 const shift=(v,t)=>[v[0],v[1]+t,v[2]]
 bar(shift(A,-.22*scale),shift(B,-.22*scale),.46*scale,red3,cube)
 bar(shift(A,-.025*scale),shift(B,-.025*scale),.24*scale,0xe9a024,thin,metal)
 bar(shift(A,-.4*scale),shift(B,-.4*scale),.1*scale,0xac6b28)
 }
 for(let i=0;i<16;i++){
 let A=at(s,s%2?-1:1,i/16),B=at(s,s%2?-1:1,(i+1)/16)
 A[1]+=.19*scale;B[1]+=.19*scale
 bar(A,B,.49*scale,'white',thin,ridgeMat)
 }
 let k=detail;detail=83
 let ntiles=Math.floor((s%2?d:w)/.295)
 for(let j=0;j<ntiles;j++){
 let [X,Y,Z]=at(s,(j+.5)*2/ntiles-1,0)
 if(quality===2)bead(0xfeb543,X,Y+.045,Z,.235,.225,.235,0,metal)
 }
 if(quality===2){
 const dx=s>1?-1:1,dz=s%2?-dx:dx
 for(let j=0;j<=animals;j++){
 let [X,Y,Z]=at(s,s%2?-1:1,(.43+j*.54)*scale/(run*1.4))
 ridgeBeast(X,Y+.38*scale,Z,dx,dz,scale*(j===0?1.46:1),j)
 }
 }
 detail=k
 }
 mesh(geometry(p,u,idx),roofMat)
 box(red3,x,y-.27*scale,z,w-2.25*scale,.51*scale,d-2.25*scale)
 box(navy,x,y-.62*scale,z,w-3.25*scale,.29*scale,d-3.25*scale)
 if(skirt)return
 if(L>.4){
 let l=L+(gable?b*.62:0)
 box(0xd78c1b,x,y+h+.41*scale,z,l*2+.32*scale,.95*scale,.87*scale,0,metal)
 box('white',x,y+h+.94*scale,z,l*2+.5*scale,.2*scale,1.06*scale,0,ridgeMat)
 if(quality)for(let k of [-1,1])chiwen(x+k*l,y+h,z,k,scale)
 }else{
 for(let i=0;i<5;i++)cyl(gild,x,y+h+i*.29*scale,z,(2-i*.34)*scale,.34*scale,(2-i*.34)*scale,0,metal)
 orb(0xffca58,x,y+h+1.74*scale,z,1.26*scale,1.31*scale,1.26*scale,0,metal)
 }
}
const giltMap=texture(512,1024,(a,w,h)=>{
 let g=a.createLinearGradient(0,0,512,0)
 ;['#9d611c','#deb05a','#b17a2f','#edc774','#9d611c'].forEach((c,i)=>g.addColorStop(i/4,c))
 a.fillStyle=g;a.fillRect(0,0,w,h)
 for(let i=0;i<67;i++)cloud(a,random()*w,random()*h,13+random()*18,'#88531399')
 for(let y of [253,764]){
 dragon(a,258,y+4,216,'#66370d')
 dragon(a,256,y,216,'#ffdf82')
 }
 for(let i=0;i<32000;i++){a.fillStyle=random()>.5?'#68300824':'#fff7b924';a.fillRect(random()*w,random()*h,3,3)}
},1,1.6)
const goldRelief=shiny(white,26,0x98653c,{map:giltMap,bumpMap:giltMap,bumpScale:.095})
const screenMap=texture(256,1024,(a,w,h)=>{
 a.fillStyle='#451c0f';a.fillRect(0,0,w,h);a.lineWidth=3
 for(let i of [7,16,25]){
 a.strokeStyle=i===16?'#925324':'#d09040';a.strokeRect(i,i,w-i*2,h-i*2)
 }
 for(let y of [180,512,846]){
 for(let k of [-1,1]){
 cloud(a,136,y+k*112,23,'#ab7334')
 }
 dragon(a,128,y,85,'#e2aa52')
 }
})
const inlay=shiny(white,32,0x8f6132,{map:screenMap,bumpMap:screenMap,bumpScale:.049})
const textile=texture(768,1024,(a,w,h)=>{
 a.fillStyle='#97140e';a.fillRect(0,0,w,h)
 a.strokeStyle='#d39036';a.lineWidth=6
 for(let j of [15,43,82])a.strokeRect(j,j,w-2*j,h-2*j)
 for(let i=0;i<18;i++)for(let x of [61,w-61])rosette(a,x,38+i*54,19,8)
 for(let i=0;i<27;i++)cloud(a,113+random()*540,100+random()*798,22,any(['#dfa841','#d8cca6','#4f8c8a']))
 dragon(a,384,492,248,'#ffde86')
})
const carpet=basic(white,{map:textile})
function couplet(x,y,z,s,words){
 const t=texture(160,2048,(a,w,h)=>{
 a.fillStyle='#d69232';a.fillRect(0,0,w,h)
 a.strokeStyle='#4b260d';a.lineWidth=4;a.strokeRect(6,6,w-12,h-12)
 a.font='121px Kai,serif';a.fillStyle='#2a1309';a.textAlign='center';a.textBaseline='middle'
 ;[...words].forEach((v,i)=>a.fillText(v,w/2,91+132*i))
 })
 box(0x56240e,x,y,z,.79*s,8.05*s,.36*s,0,wood)
 face(white,x,y,z+.186*s,.689*s,7.81*s,0,basic('white',{map:t}))
}

function plaque(x,y,z,title,w,rot=0,vertical=false){
 const map=texture(vertical?512:1024,vertical?1024:384,(a,W,H)=>{
 const tablet=title==='建极绥猷';a.fillStyle=tablet?'#edb648':'#0a1b2d';a.fillRect(0,0,W,H)
 for(let k of [3,16,29,48,56]){
 a.strokeStyle=tablet?'#66260d':k===29?'#ba7e33':'#f6ce7c';a.lineWidth=k===29?23:6;a.strokeRect(k,k,W-k*2,H-k*2)
 }
 for(let j of [28,W-28])for(let k of [29,H-29])rosette(a,j,k,24)
 for(let i=90;i<W-60;i+=45)for(let j of [28,H-28])cloud(a,i,j,7,'#ffe193')
 a.shadowColor='#1a0d0a';a.shadowBlur=6;a.shadowOffsetY=5;a.textAlign='center';a.textBaseline='middle'
 const letters=[...title],step=(vertical?H-150:W-140)/letters.length
 a.fillStyle=tablet?'#21130a':'#ffda79';a.font=min(vertical?290:230,step*.93)+'px Kai'
 letters.forEach((l,i)=>a.fillText(l,vertical?W/2:W-70-step*(i+.5),vertical?75+step*(i+.5):H*.53))
 })
 let h=w*(vertical?2:.375)
 box(0x6a3218,x,y,z,w+.09,h+.09,.23,rot)
 face('white',x+sin(rot)*.12,y,z+cos(rot)*.12,w,h,rot,new T.MeshBasicMaterial({map}))
}
function bracketRow(x,y,z,w,n,s,k){
 const old=detail;detail=121
 for(let i=0;i<=n;i++){
 let X=x-w/2+i*w/n
 for(let j=0;j<4;j++){
 let Y=y+s*(j*.22+.1),Z=z+k*j*.32*s
 box([green,navy,green,navy][j],X,Y,Z,s*(.51+j*.45),s*.22,s*(.64+.21*j))
 box(j%2?0x094752:0x135345,X,Y+.077*s,Z+k*.12*s,s*.25,.23*s,s*(1.05+j*.35))
 for(let side of [-1,1])box(0xd49a4f,X+side*s*(.16+j*.21),Y+s*.02,Z+.36*s,.12*s,.18*s,.16*s)
 }
 }
 detail=old
}
function colonnade(x,z,w,d,y,h,bays,depth,s,gate=false){
 for(let k of [-1,1]){
 let Z=z+k*d/2
 box(red3,x,y+h-1.61*s,Z,w+.9*s,1.59*s,1.25*s)
 for(let j of [-1,1])box(ochre,x,y+h-(1.89+j*.54)*s,Z,w+.77*s,.069*s,1.42*s)
 for(let i=0;i<=bays;i++){
 let X=x-w/2+i*w/bays
 column(X,y,Z,h-1.93*s,s)
 if(i<bays)face('white',X+w/bays*.5,y+h-1.87*s,Z+.65*k*s,w/bays,1.07*s,k>0?0:pi,beam)
 }
 for(let j=1;j<depth;j++)column(x+k*w/2,y,z-d/2+j*d/depth,h-1.87*s,s)
 box(red3,x+k*w/2,y+h-1.55*s,z,1.26*s,1.72*s,d)
 for(let j=0;j<depth;j++)face('white',x+k*(w/2+.64*s),y+h-1.89*s,z-d/2+(j+.5)*d/depth,d/depth,1.05*s,k*pi/2,beam)
 bracketRow(x,y+h-1.37*s,Z,w,bays*4,s,k)
 const old=detail;detail=148
 for(let j=0;j<Math.ceil(w/.36);j++){
 const X=x-w/2+j*.36
 box(j%2?0x995027:red3,X,y+h-.48*s,Z+k*1.38*s,.225,.22*s,3.38*s)
 box(0xc59860,X,y+h-.48*s,Z+k*3.08*s,.18,.17*s,.058)
 }
 detail=old
 }
}
function column(x,y,z,h,s,dragonPillar=false){
 let color=dragonPillar?white:red
 cyl(color,x,y+h/2,z,s,h,s,0,dragonPillar?goldRelief:wood)
 cyl(0x999790,x,y+.17*s,z,s*1.46,.34*s,s*1.46,0,stone)
 cyl(0xded7c6,x,y+.37*s,z,s*1.28,.14*s,s*1.28,0,stone)
 for(let j of [.46,h/s-.58,h/s-.47])cyl(dragonPillar?brass:0x691808,x,y+j*s,z,s*1.035,.082*s,s*1.035,0,metal)

}
function hall(x,z,w,d,y,H,n,title,type='double',quality=1){
 const s=min(1.04,H/(type==='double'||type==='xie'?26.92:17))
 const two=type==='double'||type==='xie',gate=type==='gate'||type==='portal',open=type==='pavilion'
 const h=H*(two?.381:gate?.535:.49),top=y+h,depth=w>50?5:3
 const over=7.54*s
 colonnade(x,z,w,d,y,h,n,depth,s,gate)
 if(two){
 roof(x,top,z,w+over,d+over,2.18*s,{quality,skirt:5.3*s,animals:n===11?10:7})
 box(red2,x,top+2.45*s,z,w-2.44*s,4.9*s,d-2.44*s)
 for(let k of [-1,1]){
 let Z=z+k*(d/2-1.14*s)
 for(let j=0;j<n;j++){
 let W=(w-2.4*s)/n,X=x-(w-2.4*s)*.5+W*(j+.5)
 face(white,X,top+2.88*s,Z,W-.28*s,1.36*s,k>0?0:pi,beam)
 box(red,X+W*.5,top+2.77*s,Z,.43*s,2.28*s,.56*s)
 }
 bracketRow(x,top+3.54*s,Z,w-2.6*s,4*n,s,k)
 }
 roof(x,top+5.19*s,z,w+3.5*s,d+3.5*s,H-h-6.37*s,{quality,animals:n===11?10:7,gable:type==='xie'})
 }else roof(x,top,z,w+over,d+over,H-h-1.48*s,{quality,gable:type==='gate'||type==='hall',animals:7})
 let W=w/n,Z=z+d/2-3.4*s,back=z-d/2+3.4*s
 if(!gate&&!open){
 for(let k of [-1,1]){
 let X=x+k*(w/2-1.35*s)
 box(red2,X,y+h*.45,z,.65,h*.9,d-6.5*s,0,wood);if(y<10)blocked(X,z,.65,d-6.5*s)
 for(let i=0;i<n;i++){
 let C=x-w/2+W*(i+.5),A=k===1?Z:back
 let middle=i===Math.floor(n/2)&&y<10
 if(!middle){
 face('white',C,y+(h-2.15*s)/2,A,W,h-2.15*s,0,panelMat)
 box(red2,C-W*.5,y+h*.42,A,.37*s,h*.84,.44*s)
 box(red2,C+W*.5,y+h*.42,A,.37*s,h*.84,.44*s)
 if(y<10)blocked(C,A,W,.3)
 }else{
 for(let q of [-1,1])face(white,C+W*.47*q,y+(h-2.15*s)/2,A-.21*k*W,W*.46,h-2.15*s,pi/2,panelMat)
 }
 face('white',C,y+h-1.59*s,A+.05*k,W,1.22*s,k>0?0:pi,beam)
 box(red3,C,y+h-1.1*s,A,W,2.2*s,.14)
 }
 }
 }else if(gate){
 for(let i=0;i<n;i++){
 let C=x-w/2+W*(i+.5)
 if(abs(i-Math.floor(n/2))<=1)continue
 box(red2,C,y+h*.4,z,W,h*.8,.64,0,wood);blocked(C,z,W,.65)
 if(abs(i-Math.floor(n/2))===2)for(let a=-3;a<=3;a++)for(let j=1;j<=8;j++)bead(gild,C+a*W*.122,y+j*h*.083,z+.36,.13,.13,.13,0,metal)
 }
 }
 if(title)plaque(x,top-2.62*s,z+d/2+1.39*s,title,n===11?7.62*s:5.8*s)
 let ceiling=coffer.clone();ceiling.repeat.set(n*4,depth*4);ceiling.needsUpdate=true
 face(white,x,top-.86*s,z,w,d,rotation(pi/2),basic('white',{map:ceiling}))
 if(!gate&&!open){
 paving(x,z,w,d,y+.031,granite,0x534b43,5,5)
 if(n===11)throne(x,y,z,h,s,'建极绥猷')
 if(title==='乾清宫')throne(x,y,z,h,s,'正大光明')
 }
}
function throne(x,y,z,h,s,name){
 const old=detail;detail=110
 const at=(c,a,b,d,w,H,D,m=plain)=>box(c,x+a*s,y+b*s,z+d*s,w*s,H*s,D*s,0,m)
 at(0x8a2316,0,.062,7.7,4.6,.036,15)
 face(white,x,y+.097*s,z+8.38*s,4.35*s,9.53*s,rotation(-pi/2),carpet)
 face(white,x,y+.677*s,z+2.54*s,3.7*s,2.34*s,rotation(-pi/2+.473),carpet)
 for(let i=0;i<6;i++)at(i%2?0x542114:0x693020,0,.09+i*.17,-1,11-i*.42,.18,8.7-i*.65,wood)
 at(gild,0,1.007,-1,9.15,.065,5.6,metal)
 at(0xb2260e,0,1.055,-1,8.87,.05,5.4)
 for(let j=-3;j<=3;j++){
 let H=4.72-abs(j)*.39,X=j*1.16
 at(0x98531c,X,1+H/2,-2.74,1.18,H,.37,metal)
 at(0x71280f,X,1+H/2,-2.51,.98,H-.26,.14,wood)
 face(white,x+X*s,y+(1+H/2)*s,z-2.273*s,.86*s,(H-.21)*s,0,inlay)
 at(0x6b260a,X,1.05+H,-2.75,1.23,.16,.45,wood)
 for(let k of [-1,1])bar([x+X*s,y+(H+1.34)*s,z-2.73*s],[x+(X+k*.59)*s,y+(H+1.12)*s,z-2.73*s],.13*s,brass,cube,metal)
 for(let k of [-1,1])at(brass,X+k*.42,1+H/2,-2.36,.095,H-.45,.07,metal)
 bead(gild,x+X*s,y+(H+1.19)*s,z-2.74*s,.33*s,.45*s,.33*s,0,metal)
 }
 for(let j of [-1,1]){
 for(let i of [-1,0,1])column(x+j*5.1*s,y,z+i*6*s,h-.55*s,1*s,true)
 if(name==='建极绥猷')couplet(x+j*4.53*s,y+4.26*s,z+1.2*s,s,j>0?'帝命式于九围兹惟艰哉奈何弗敬':'天心佑夫一德永言保之遹求厥宁')
 for(let d of [-.62,.62])at(gild,1.19*j,1.71,d-1,.21,1.33,.21,metal)
 at(gild,1.19*j,2.37,-1,.28,.19,1.69,metal)
 for(let i=0;i<3;i++)bead(gild,x+j*1.19*s,y+2.49*s,z-(.36+i*.59)*s,.28*s,.39*s,.28*s,0,metal)
 for(let d of [2.5,5.25]){
 let X=x+j*(d===2.5?3.37:4.3)*s
 cyl(0x382315,X,y+.21*s,z+d*s,.91*s,.38*s,.91*s,0,wood)
 for(let i=0;i<6;i++)bar([X+.29*s*cos(i*pi/3),y+.35*s,z+(d+.29*sin(i*pi/3))*s],[X+.4*s*cos(i*pi/3),y+1.29*s,z+(d+.4*sin(i*pi/3))*s],.071*s,brass,thin,metal)
 cyl(0x5e3819,X,y+1.31*s,z+d*s,.99*s,.14*s,.99*s,0,wood)
 vessel(X,y+1.42*s,z+d*s,.57*s,false)
 }
 }
 at(gild,0,1.93,-1,2.72,.23,1.76,metal);at(red,0,2.08,-1,2.28,.14,1.42,wood)
 at(gild,0,2.73,-1.79,2.65,1.72,.26,metal)
 face(white,x,y+2.86*s,z-1.64*s,2.4*s,1.38*s,0,goldRelief)
 at(0x9e631e,0,1.43,-1,2.46,.73,1.38,metal)
 face(white,x,y+1.49*s,z-.291*s,2.19*s,.55*s,0,inlay)
 for(let i=-3;i<=3;i++){
 let X=x+i*.364*s,Y=y+(3.62-.031*i*i)*s
 orb(brass,X,Y,z-1.71*s,.42*s,.3*s,.19*s,0,metal)
 bar([X-.19*s,Y+.32*s,z-1.64*s],[X,Y+.02*s,z-1.64*s],.083*s,gild)
 bar([X+.19*s,Y+.32*s,z-1.64*s],[X,Y+.02*s,z-1.64*s],.083*s,gild)
 }
 for(let j of [-1,1]){
 for(let d of [-.75,-1.24])for(let i=0;i<6;i++)orb(i%2?gild:brass,x+1.14*j*s,y+s*(1.98+i*.055),z+d*s,.17*s,.12*s,.17*s,0,metal)
 for(let i=0;i<6;i++)at(i%2?gild:brass,0,1.16+i*.12,-1,2.5+i*.015,.045,1.48,metal)
 }
 plaque(x,y+h-2.9*s,z+3.46*s,name,5.42*s)
 for(let i=0;i<5;i++)cyl(i%2?navy:gild,x,y+h-(.98+i*.17)*s,z,(7.5-i)*s,.14*s,(7.5-i)*s,0,metal)
 orb(gild,x,y+h-2*s,z,.55*s,.61*s,.55*s,0,metal)
 blocked(x,z-1,8*s,4.9*s)
 const light=new T.PointLight(0xffd99b,43*s*s,15*s);light.position.set(x-1.8*s,y+4.7*s,z+3.52*s);scene.add(light)
 detail=old
}
// Three levels of white marble, with balustrades separating the flights.
function rail(x,z,X,Z,y,endY=y){
 const len=Math.hypot(X-x,Z-z),n=Math.ceil(len/2.35)
 const dx=(X-x)/n,dz=(Z-z)/n,dy=(endY-y)/n,l=Math.hypot(dx,dz),rot=Math.atan2(-dz,dx)
 let old=detail
 bar([x,y+.85,z],[X,endY+.85,Z],.152,white,thin,stone)
 bar([x,y+.18,z],[X,endY+.18,Z],.24,ash,cube,stone)
 for(let i=0;i<=n;i++){
 let A=x+dx*i,B=y+dy*i,C=z+dz*i
 box(white,A,B+.625,C,.283,1.25,.283,0,stone)
 detail=153
 for(let j of [.21,.95,1.18])box(white,A,B+j,C,.372,.092,.372,0,stone)
 bead(white,A,B+1.34,C,.326,.43,.326,0,stone)
 if(!dy){
 box(0xd3cec3,A,B-.27,C+.37,.31,.3,.77,0,stone)
 bead(white,A,B-.27,C+.74,.33,.32,.39,0,stone)
 }
 detail=old
 if(i===n)continue
 let slope=Math.atan2(dy,l)
 box(white,A+dx/2,B+dy/2+.5,C+dz/2,Math.hypot(l,dy),.6,.122,rotation(0,rot,slope),railStone)
 }
}
function foundation(x,z,w,d,y,h){
 box(ash,x,y+h*.5,z,w,h,d,0,stone)
 for(let k of [0,.13,.72,.89])box(k===.72?ash:white,x,y+h*k+.095,z,w+.42,.19,d+.42,0,stone)
 box(white,x,y+h-.082,z,w+.64,.164,d+.64,0,stone)
 terraces.push({x,z,w,d,h:y+h})
}
function stairs(x,z,w,y,h,dir=1,imperial=false,side=false){
 const n=Math.round(h/.164),run=n*.355
 const rot=side?pi/2:0
 for(let j=0;j<n;j++){
 const v=(j+.5)*dir*.355
 box(j%2?0xe6dfd3:0xeae4da,x+(side?v:0),y+h*(1-(j+.5)/n),z+(side?0:v),w,h/n+.005,.364,rot,stone)
 }
 ramps.push({x,z,w,y,h,run,dir,side})
 let span=min(w*.37,4.1)
 if(imperial){
 let a=Math.atan2(h,run)
 face(white,x,y+h*.5+.134,z+dir*run/2,span,Math.hypot(run,h),rotation(-pi/2+dir*a),carved)
 for(let k of [-1,1])bar([x+k*span/2,y+h+.21,z],[x+k*span/2,y+.21,z+dir*run],.31,white,cube,stone)
 }
 for(let k of [-1,1]){
 let X=x+(side?0:k*w/2),Z=z+(side?k*w/2:0)
 rail(X,Z,X+(side?dir*run:0),Z+(side?0:dir*run),y+h,y)
 }
}
function singleTerrace(x,z,w,d,h,sw){
 foundation(x,z,w,d,0,h)
 for(let k of [-1,1]){
 let Z=z+k*d/2
 stairs(x,Z,sw,0,h,k,true)
 rail(x-w/2,Z,x-sw/2,Z,h);rail(x+sw/2,Z,x+w/2,Z,h)
 rail(x+k*w/2,z-d/2,x+k*w/2,z+d/2,h)
 }
}
function altar(x,z,width,depth,front,back,stairsWidth){
 for(let i=0;i<3;i++){
 let w=width+(2-i)*9,d=depth+(2-i)*14,h=2.71,y=i*h
 foundation(x,z,w,d,y,h)
 const X=w/2,Z=d/2
 for(let k of [-1,1]){
 let sideX=x+k*X
 rail(sideX,z-Z,sideX,z-3.7,y+h)
 rail(sideX,z+3.7,sideX,z+Z,y+h)
 stairs(sideX,z,7.4,y,h,k,false,true)
 if(k===1?!front:!back){
 rail(x-X,z+k*Z,x-14,z+k*Z,y+h);rail(x+14,z+k*Z,x+X,z+k*Z,y+h)
 continue
 }
 const A=z+k*Z,B=stairsWidth/2
 stairs(x,A,stairsWidth,y,h,k,true)
 let offset=w*.286
 for(let side of [-1,1]){
 let C=x+side*offset
 stairs(C,A,6.8,y,h,k)
 rail(x+side*X,A,C+side*3.4,A,y+h)
 rail(C-side*3.4,A,x+side*B,A,y+h)
 }
 }
 }
}
const vesselShape=new T.LatheGeometry([[0,.15],[.41,.15],[.49,.21],[.5,.28],[.46,.31],[.62,.4],[.78,.65],[.8,.96],[.74,1.25],[.63,1.43],[.64,1.48],[.72,1.51],[.72,1.56],[.59,1.56],[.58,1.43],[.66,1.27],[.67,.99],[0,.99]].map(v=>new T.Vector2(...v)),32)
function vessel(x,y,z,s,gold=false){
 let c=gold?0xe0a537:verdigris
 cyl(ash,x,y+.12*s,z,1.86*s,.24*s,1.86*s,0,stone)
 add(vesselShape,c,x,y+.1*s,z,s,s,s,0,metal)
 for(let k of [-1,1]){
 orb(c,x+k*.76*s,y+1.21*s,z,.39*s,.47*s,.47*s,0,metal)
 add(ring,c,x+k*.91*s,y+.98*s,z,.54*s,.54*s,.54*s,pi/2,metal)
 }
 cyl(0x241c13,x,y+1.23*s,z,1.23*s,.03*s,1.23*s)
}
function ding(x,y,z,s){
 let c=0x41554d
 cyl(white,x,y+.14*s,z,1.77*s,.28*s,1.77*s,0,stone)
 for(let i=0;i<3;i++){
 let a=i*2*pi/3
 bar([x+.49*s*cos(a),y+.3*s,z+.49*s*sin(a)],[x+.38*s*cos(a),y+1*s,z+.38*s*sin(a)],.145*s,c,round,metal)
 }
 orb(c,x,y+1.2*s,z,1.45*s,1.1*s,1.45*s,0,metal)
 for(let j of [.92,1.42,1.63])cyl(0x293f3a,x,y+j*s,z,1.49*s,.095*s,1.49*s,0,metal)
 cyl(c,x,y+1.91*s,z,.76*s,.59*s,.76*s,0,metal)
 for(let j=0;j<4;j++)cyl(c,x,y+s*(2.19+j*.13),z,s*(1.23-j*.31),.14*s,s*(1.23-j*.31),0,metal)
 orb(c,x,y+2.74*s,z,.38*s,.44*s,.38*s,0,metal)
 for(let k of [-1,1])add(ring,c,x+k*.73*s,y+1.66*s,z,.49*s,.74*s,.69*s,0,metal)
}
function crane(x,y,z,s){
 const c=verdigris
 cyl(ash,x,y+.33*s,z,1.39*s,.66*s,1.39*s,0,stone)
 orb(c,x,y+1.61*s,z,.62*s,.62*s,1.22*s,0,metal)
 for(let k of [-1,1])bar([x+k*.11*s,y+.66*s,z],[x+k*.12*s,y+1.6*s,z],.052*s,c)
 let P=[[0,1.65,.45],[0,1.95,.66],[0,2.43,.46],[0,2.7,.49],[0,2.81,.68]]
 for(let i=1;i<P.length;i++)bar([x,y+s*P[i-1][1],z+s*P[i-1][2]],[x,y+s*P[i][1],z+s*P[i][2]],s*(.23-.026*i),c)
 orb(c,x,y+2.81*s,z+.68*s,.22*s,.21*s,.29*s,0,metal)
 bar([x,y+2.8*s,z+.74*s],[x,y+2.74*s,z+1.27*s],.068*s,c)
}
function turtle(x,y,z,s){
 cyl(ash,x,y+.33*s,z,1.74*s,.67*s,1.74*s,0,stone)
 orb(verdigris,x,y+1.11*s,z,1.25*s,.94*s,1.79*s,0,metal)
 for(let k of [-1,1])for(let j of [-1,1])orb(verdigris,x+k*.52*s,y+.81*s,z+.52*s*j,.31*s,.42*s,.59*s,0,metal)
 orb(verdigris,x,y+1.41*s,z+.97*s,.46*s,.61*s,.64*s,0,metal)
}
function royalTerrace(){
 altar(0,7,109,66,true,false,14)
 altar(0,-121,108,52,false,true,13)
 for(let i=0;i<3;i++){
 let w=41+(2-i)*9
 foundation(0,-60,w,72,2.71*i,2.71)
 for(let k of [-1,1])rail(k*w/2,-95,k*w/2,-26,2.71*(i+1))
 }
 for(let k of [-1,1]){
 for(let i=0;i<9;i++)ding(k*(9.5+5.26*i),8.13,36.9,1.09)
 crane(10.5*k,8.13,26.3,1.14);turtle(16*k,8.13,26.3,1.17)
 vessel(k*29,8.13,22,1.37,true)
 vessel(k*38,8.13,19.5,1.37,true)
 const X=k*24
 box(white,X,8.87,31,1.52,1.48,1.52,0,stone)
 if(k>0){
 add(round,white,X,10,31,2.24,.18,2.24,rotation(.81),stone)
 bar([X,9.41,30.35],[X,10.8,31.73],.06,copper)
 }else cyl(verdigris,X,9.9,31,1.32,.69,1.32,0,metal)
 }
}
const winterBrick=texture(1024,1024,(a,w,h)=>{
 a.drawImage(brickmap.image,0,0)
 a.fillStyle='#ebf3f5c7';a.fillRect(0,0,w,h)
 a.globalAlpha=.19;a.drawImage(lime.image,0,0)
})
const paved=[]
const court=paving(0,-168.5,754,797,-.035,brickmap,0xa2a4a4,7.4,6.8)
paving(0,131,9.8,163,.006,granite,0xe4e0d6,5.1,5.6)
for(let x of [-4.7,-1.45,1.45,4.7])box(white,x,.035,131,.3,.092,163,0,stone)
royalTerrace()
hall(0,0,63.96,37.2,8.13,26.92,11,'太和殿','double',2)
hall(0,-65,24.15,24.15,8.13,20.8,5,'中和殿','pyramid',2)
hall(0,-121,54.8,28,8.13,23.3,9,'保和殿','xie',2)
phase('起建宫墙与门阙',52)
await frameWait()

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

// Secondary precincts share simpler roof and wall meshes for the city panorama.
const roofLibrary=new Map()
function lowRoof(w,d,h){
 const key=w+','+d+','+h
 if(roofLibrary.has(key))return roofLibrary.get(key)
 let p=[],uv=[],indices=[],l=max(0,w-d)*.5
 for(let s=0;s<4;s++)for(let j=0;j<=3;j++)for(let i=0;i<=8;i++){
 let t=i/4-1,k=j/3,b=d*.5*(1-k),a=l+b
 let X=s%2?a:t*a,Z=s%2?b*t:b
 if(s>=2){X=-X;Z=-Z}
 let n=p.length/3
 p.push(X,h*(.56*k+.44*k*k)+d*.052*(1-k)**2*abs(t)**6,Z)
 uv.push((s%2?Z:X)/.32,k*d*.55)
 if(i*j)s%2?indices.push(n-10,n-1,n,n-10,n,n-9):indices.push(n-10,n-9,n,n-10,n,n-1)
 }
 let g=geometry(p,uv,indices);roofLibrary.set(key,g);return g
}
function row(x,z,w,d=8,h=5,side=false,y=0,portico=false,pass=false){
 let rot=side?pi/2:0
 let rise=d*.36
 const place=(color,A,B,W,H,D,m=plain)=>box(color,x,y+B,z,W,H,D,rot,m)
 if(!pass){
 place(red2,0,h*.46,w,h*.91,d,wood)
 blocked(x,z,side?d:w,side?w:d)
 }
 place(0xafa595,0,.22,w+1,.45,d+1,stone)
 place(navy,0,h-.39,w+1.22,.8,d+1.1)
 place(0x6a2415,0,h-.1,w+2.14,.21,d+2.23)
 add(lowRoof(w+3,d+3,rise),'white',x,y+h,z,1,1,1,rot,roofMat)
 place('white',0,h+rise+.12,max(.65,w-d+.63),.35,.47,ridgeMat)
 let n=max(1,Math.round(w/4))
 for(let k of [-1,1]){
 let dir=k===1?rot:rot+pi
 for(let j=0;j<=n;j++){
 let X=(j/n-.5)*w
 let at=(a,b)=>side?[x+b*k,z-a]:[x+a,z+b*k]
 let [A,B]=at(X,d/2+.45)
 if(portico||w<65)add(thin,red,A,y+h*.5,B,.38,h,.38,0,wood)
 else box(red,A,y+h*.5,B,.36,h,.36,0,wood)
 if(j===n)continue
 const old=detail;detail=121
 ;[A,B]=at(X+w/n*.5,d/2+.59)
 face(white,A,y+h-.43,B,w/n,.6,dir,beam)
 if(!pass){
 ;[A,B]=at(X+w/n*.5,d/2+.02)
 face(0xf9e8ce,A,y+h*.475,B,w/n-.16,h-.96,dir,panelMat)
 }
 detail=old
 }
 }
}
function wall(x,z,w,side=false,h=4.6,thick=1.15){
 const r=side?pi/2:0
 box(0xb33322,x,h*.5,z,w,h,thick,r,plaster)
 box(0x99918b,x,.38,z,w,.76,thick+.14,r,stone)
 box(0x641f10,x,h,z,w,.18,thick+.48,r)
 add(lowRoof(w,thick+.78,.64),'white',x,h+.08,z,1,1,1,r,roofMat)
 box('white',x,h+.76,z,w,.15,.24,r,ridgeMat)
 blocked(x,z,side?thick:w,side?w:thick)
}
function tower(x,z,size,base=0){
 const d=size*.69
 row(x,z,size,d,size*.32,false,base,true)
 row(x,z,size*.83,d*.78,size*.22,false,base+size*.45,true)
}
function gateVault(x,z,width,height,depth){
 let s=new T.Shape()
 s.moveTo(-width/2,height);s.lineTo(-width/2,4.3)
 s.absarc(0,4.3,width/2,pi,0,true)
 s.lineTo(width/2,height);s.closePath()
 let g=new T.ExtrudeGeometry(s,{bevelEnabled:false,depth,curveSegments:20})
 mesh(g,basic(0x942516),x,0,z-depth/2)
 for(let k of [-1,1]){
 let X=x+k*(width/2-.13)
 box(red2,X,3,z,.25,6,4,0,wood)
 for(let i=0;i<9;i++)for(let j=0;j<9;j++)bead(gild,X-.16*k,.5+i*.58,z-1.75+j*.44,.15,.15,.15,0,metal)
 }
 for(let k of [-1,1]){
 const Z=z+k*(depth*.5+.032)
 const arch=new T.RingGeometry(width*.5,width*.5+.36,32,1,0,pi)
 mesh(arch,basic(0xb2a08b,{side:T.DoubleSide}),x,4.3,Z)
 for(let j of [-1,1])box(ash,x+j*(width*.5+.17),2.15,Z,.34,4.3,.15,0,stone)
 }
}
function gateBase(z,w,d,arches){
 let X=-w/2
 for(let [a,r] of [...arches,[w/2,0]]){
 const right=a-r,l=right-X,C=(right+X)/2
 box(0xb83220,C,5.6,z,l,11.2,d,0,plaster)
 box(0x94877a,C,.74,z,l,1.48,d+.42,0,stone)
 blocked(C,z,l,d)
 if(r)gateVault(a,z,r*2,11.2,d)
 X=a+r
 }
 box(white,0,11.26,z,w+.27,.26,d+.42,0,stone)
 for(let k of [-1,1])rail(-w/2,z+k*d/2,w/2,z+k*d/2,11.3)
}
function wumen(){
 gateBase(374,120,28,[[-39,2.45],[-14,2.9],[0,3.58],[14,2.9],[39,2.45]])
 hall(0,374,56,18,11.33,24.9,9,'午门','double',2)
 for(let k of [-1,1]){
 let X=52.5*k
 box(0xb53222,X,5.65,424,14.9,11.3,72,0,plaster)
 blocked(X,424,14.9,72)
 box(ash,X,.64,424,15.44,1.28,72,0,stone)
 box(white,X,11.29,424,15.32,.29,72,0,stone)
 for(let i of [374,451])tower(X,i,16,11.4)
 row(X,413,57,6.5,5.4,true,11.4,true)
 rail(X-7.4,388,X-7.4,460,11.4);rail(X+7.4,388,X+7.4,460,11.4)
 }
}
const riverZ=x=>283+25*Math.cos(clamp(x/101,-1,1)*pi*.71)
const bridges=[-33,-16,0,16,33]
function jinshui(){
 const water=shiny(0x437574,90,0xa4c2cc)
 box(0x4b8279,0,-.66,300,228,.1,99,0,water)
 for(let k of [-1,1]){
 let p=[],u=[],idx=[]
 for(let j=0;j<=110;j++){
 let X=j*2-110,Z=riverZ(X)+k*7,T=k>0?360:230
 p.push(X,-.034,Z,X,-.034,T);u.push(X/7.4,Z/6.8,X/7.4,T/6.8)
 if(j){
 let n=j*2
 if(k>0)idx.push(n-2,n-1,n,n,n-1,n+1);else idx.push(n-2,n,n-1,n-1,n,n+1)
 let prev=riverZ(X-2)+k*7
 bar([X-2,-.37,prev],[X,-.37,Z],.96,ash,cube,stone)
 if(!bridges.some(b=>abs(b-(X-1))<(b===0?5:3.6)))rail(X-2,prev,X,Z,0)
 }
 }
 mesh(geometry(p,u,idx),court,0,0,0,false)
 }
 for(let X of bridges){
 let Z=riverZ(X),w=X===0?9:5.6
 for(let i=0;i<12;i++){
 let t=i/12*pi,Y=1.31*sin(t),Y1=1.31*sin(t+pi/12),A=Z-12+2*i
 box(white,X,(Y+Y1)*.5-.19,A+1,w,.4,2.11,rotation(-Math.atan((Y1-Y)/2)),stone)
 for(let k of [-1,1])rail(X+k*w/2,A,X+k*w/2,A+2,Y,Y1)
 }
 }
}
function lion(x,y,z,k){
 const c=0x89704a
 for(let i=0;i<4;i++)box(i%2?ash:white,x,y+[.1,.45,1,.0][i],z,i%2?2:2.32,i===1?1:.23,i%2?2.5:2.73,0,stone)
 orb(c,x,y+2.34,z,1.64,2.32,2.1,0,metal)
 for(let j of [-1,1]){
 orb(c,x+.54*j,y+1.75,z-.27,.82,1.23,1.62,0,metal)
 cyl(c,x+.43*j,y+1.88,z+.71,.43,1.43,.43,0,metal)
 orb(c,x+.43*j,y+1.26,z+.87,.56,.36,.7,0,metal)
 }
 orb(c,x,y+3.46,z+.47,1.58,1.74,1.63,0,metal)
 for(let i=0;i<22;i++){
 let a=i*pi/11
 bead(c,x+cos(a)*.87,y+3.58+sin(a)*.79,z+.67,.34,.35,.48,0,metal)
 }
 for(let i of [-1,1]){
 orb(0x392e19,x+i*.31,y+3.71,z+1.18,.23,.14,.18)
 orb(c,x+i*.18,y+3.31,z+1.27,.51,.38,.4,0,metal)
 }
 orb(c,x,y+3.05,z+1.22,.76,.27,.4,0,metal)
 orb(0x977338,x+.57*k,y+1.47,z+1.28,.74,.74,.74,0,metal)
}
wumen()
jinshui()
singleTerrace(0,209,77,34,3.4,17)
hall(0,209,60,24,3.4,20,9,'太和门','gate',2)
for(let k of [-1,1]){
 lion(k*12,0,236,k)
 for(let X of [54,93])row(k*X,209,X===54?30:29,8,5.4)
 row(73*k,209,14,8,7,false,0,true,true)
 for(let z of [115,285,-62]){
 let l=z===285?139:z===115?168:157
 row(k*109,z,l,8.7,6.4,true)
 }
 for(let z of [105,0,-122]){
 if(z===105)tower(101*k,z,29)
 else row(91*k,z,26,10,7)
 }
 row(81*k,0,16,10,9,false,0,true,true)
 row(k*109,17,22,10,7,true,0,true,true)
 wall(k*108,-170,47,true)
 wall(k*108,359,13,true)
 row(k*80,-191,56,9,6.5)
}
phase('布置内廷与御花园',66)
await frameWait()
paving(0,375,754,30,-.035,brickmap,0xa5a4a3,7.4,6.8)
for(let k of [-1,1])paving(k*243.5,295,267,130,-.035,brickmap,0xa5a4a3,7.4,6.8)
paving(0,454,125,130,-.036,brickmap,0xa5a4a3,7.4,6.8)
paving(0,262,7.4,68,-.006,granite,white,6,6);paving(0,355,7.4,70,-.006,granite,white,6,6)
// Inner court
singleTerrace(0,-216,44,19,2.4,11)
hall(0,-216,30,11,2.4,14.8,5,'乾清门','gate',2)
for(let k of [-1,1]){
 row(k*44,-216,42,7,4.6)
 lion(k*7.5,0,-199,k)
 vessel(k*18,2.4,-208.8,1.15,true)
 row(k*54,-306,152,7.4,5.7,true)
 row(k*54,-393,17,7.5,5.7,true)
 wall(k*54,-226,11,true);wall(k*54,-385,8,true)
}
paving(0,-192,7,35,.01,granite,white,5,5)
paving(0,-256,7,71,.01,granite,white,5,5)
singleTerrace(0,-310,72,43,2.82,13)
hall(0,-310,42.6,20.3,2.82,20.1,9,'乾清宫','double',2)
for(let k of [-1,1]){
 for(let i=0;i<5;i++)ding(k*(9.7+i*4.9),2.82,-291,.8)
 vessel(26.6*k,2.82,-296,1.2,true);crane(13*k,2.82,-296,1)
}
foundation(0,-353,30,44,0,2.82)
for(let k of [-1,1])rail(k*15,-375,k*15,-331,2.82)
hall(0,-354,17.8,17.8,2.82,15,3,'交泰殿','pyramid',2)
singleTerrace(0,-389,67,31,2.82,11)
hall(0,-389,42,16,2.82,18.6,9,'坤宁宫','double',2)
function cabinet(x,y,z,w,h){
 box(0x55200d,x,y+h*.5,z,w,h,.85,0,wood)
 for(let i=0;i<5;i++){
 for(let j=0;j<7;j++)box(any([0x855426,0xd3a558,0x783015,0x432616,0x1a3a37]),x+(i-2)*w*.185,y+.25+j*h/7,z+.46,w*.17,h*.112,.31)
 box(brass,x+(i-2)*w*.185,y+h+.057,z,w*.18,.09,.74,0,metal)
 }
}
function desk(x,y,z,s){
 for(let a of [-1,1])for(let b of [-1,1])box(0x37170b,x+a*s*1.7,y+s*.48,z+b*.59*s,.11*s,.98*s,.1*s,0,wood)
 box(0x531b0c,x,y+1.04*s,z,3.84*s,.19*s,1.48*s,0,wood)
 box(0xdac089,x,y+1.16*s,z,1.45*s,.03*s,.92*s)
 for(let j=0;j<4;j++)box(j%2?0x22494b:0xe7d5ac,x+s*1.3,y+s*(1.18+j*.092),z,.61*s,.086*s,.89*s,.067*j)
 cyl(brass,x-s*1.24,y+s*1.38,z,.32*s,.44*s,.32*s,0,metal)
 for(let i=0;i<6;i++)bar([x-s*1.24,y+s*1.41,z],[x+s*(-1.57+i*.112),y+1.96*s,z+.1],.038,coal)
}
for(let [z,y] of [[-65,8.13],[-121,8.13],[-354,2.82],[-389,2.82]]){
 for(let k of [-1,1]){
 cabinet(k*4.9,y,z-2.1,2.9,2.96)
 vessel(k*2.77,y,z-1,.66,true)
 }
 desk(0,y,z,1.15)
 box(0x961f0b,0,y+.063,z,5,.05,5,0,wood)
 box(0x732711,0,y+1.72,z-2,3.84,3.32,.4,0,wood)
 face(white,0,y+1.88,z-1.76,3,2.8,0,basic(white,{map:coffer}))
 blocked(0,z-1,4,3.5)
}
for(let k of [-1,1]){
 for(let Z of [-65,-121]){
 vessel(k*8,8.13,Z+(Z===-65?14:17),1.05,true)
 }
}
// Imperial garden: individually branched evergreens and flowering trees
const treeLeaf=texture(256,256,(a,w,h)=>{
 for(let i=0;i<1400;i++){
 let t=random()*pi*2,r=114*Math.sqrt(random()),x=128+r*cos(t),y=128+r*sin(t)
 let v=167+random()*77+(112-y)*.41
 a.fillStyle='rgb('+v+','+v+','+v+')';a.beginPath();a.ellipse(x,y,3+random()*12,1.6+random()*5,t,0,2*pi);a.fill()
 }
})
const spray=new T.PlaneGeometry(1,1,2,2)
spray.attributes.position.setZ(4,.25);spray.computeVertexNormals()
const foliage=basic(0x768442,{alphaTest:.47,side:T.DoubleSide,map:treeLeaf}),evergreen=basic(0x375634,{alphaTest:.5,side:T.DoubleSide,map:treeLeaf})
const rockGeo=new T.DodecahedronGeometry(.5,1),bark=0x45301d
const jagged=new T.DodecahedronGeometry(.54,2)
const surface=jagged.attributes.position
for(let i=0;i<surface.count;i++){
 let p=vec().fromBufferAttribute(surface,i)
 let f=1+.136*sin(18*p.x+11*p.z)*cos(22*p.y)+.065*cos(48*p.z+32*p.y)+.114*sin(7*p.y)
 p.multiplyScalar(f);surface.setXYZ(i,...p)
}
jagged.computeVertexNormals()
const rockMat=shiny(white,8,0x0b0908,{map:lime,bumpMap:lime,bumpScale:.167})
function tree(x,z,h,pine=false){
 let mat=pine?evergreen:foliage
 let d=detail;detail=312
 let X=x+random()-.5,Z=z+random()-.5
 bar([x,0,z],[X,h*.54,Z],h*.058,bark,round)
 bar([X,h*.47,Z],[x,h*.94,z],h*.028,bark)
 for(let i=0;i<15;i++){
 let a=i*2.4,r=(pine?.26-i*.014:.41-i*.014)*h
 let B=[X,h*(.26+i*.038),Z],C=[X+cos(a)*r*.56,B[1]+.071*h,Z+sin(a)*r*.56],D=[x+cos(a)*r,B[1]+.184*h,z+sin(a)*r]
 bar(B,C,h*.018,bark);bar(C,D,h*.012,bark)
 for(let j=0;j<4;j++){
 let w=(pine?.29:.45)*h*(1-j*.08)
 let tint=any([0xfff9ed,0xcfe0b6,0xe8e5ca,0xffffff])
 add(spray,tint,D[0]+random()-.5,D[1],D[2]+random()-.5,w,w*(pine?.64:.86),1,rotation(random()*1.75-.87,a+j*.81,random()*.5),mat)
 }
 }
 detail=d
}
const turf=basic(0x718047,{map:lime})
for(let k of [-1,1]){
 wall(k*34,-416,60);wall(k*39,-517,66);wall(k*71,-467,101,true)
 for(let Z of [-435,-460,-494]){
 for(let X of [17,49]){
 if(X===49&&Z===-460)continue
 box(ash,k*X,.25,Z,22,.5,19,0,stone)
 box('white',k*X,.51,Z,21.5,.045,18.5,0,turf)
 for(let j=0;j<4;j++)tree(k*(X+random()*16-8),Z+random()*14-7,7+random()*8,j%2===0)
 for(let j=0;j<37;j++){
 let r=.42+random()*2.13
 add(jagged,any([0x968975,0xaaa59b,0x747369]),k*(X+random()*19-9.5),.68,Z+random()*17-8,r,r*(.45+random()),r,random(),rockMat)
 }
 }
 }
 singleTerrace(k*47,-461,15,15,.87,5)
 hall(k*47,-461,9.1,9.1,.87,11,3,k>0?'万春亭':'千秋亭','pavilion',1)
 for(let j=0;j<11;j++)tree(k*(64+random()*3),-425-j*8,11+random()*6,true)
}
row(0,-416,11,6,5,false,0,true,true)
row(0,-517,15,6,5,false,0,true,true)
singleTerrace(0,-478,29,22,1.38,6)
hall(0,-478,22,13,1.38,13.7,5,'钦安殿','hall',1)
paving(0,-465,7.45,97,.01,granite,white,4,4)
paving(0,-461,87,6,.017,granite,white,4,4)
phase('展开东西宫苑',74)
await frameWait()
// Eastern and western courts. Repeating courtyards retain the major lanes.
function compound(x,z,w,d,n=2){
 for(let k of [-1,1]){
 wall(x+k*w*.49,z,d,true,4.9)
 wall(x+k*(w*.25+3),z+d/2,w*.5-6)
 }
 wall(x,z-d/2,w, false,4.9)
 row(x,z+d/2,12,5.5,4.5,false,0,true,true)
 for(let i=0;i<n;i++){
 let Z=z-d/2+d/n*(i+.37)
 let W=min(39,Math.round(w*.57)),D=min(13,Math.round(d/n*.28))
 row(x,Z,W,D,7.1)
 for(let k of [-1,1]){
 let L=Math.round(d/n*.57)
 row(x+k*(w*.5-6.5),Z+5,L,6,4.8,true)
 }
 }
}
for(let k of [-1,1]){
 for(let j=0;j<3;j++)for(let i=0;i<2;i++){
 let X=k*(99+i*58),Z=-269-j*88
 if(k!==-1||i!==0||j!==0)compound(X,Z,55,84)
 }
 compound(k*228,-347,79,201,3)
 if(k<0)compound(k*308,-370,70,245,4);else compound(303,-452,81,113,2)
 compound(k*286,-124,132,201,3)
 compound(k*158,-117,75,148,2)
 compound(k*182,24,95,114,2)
 compound(k*232,178,118,151,2)
 compound(k*323,173,50,143,2)
 compound(k*162,319,87,99,2)
 row(k*211,360,78,9,5)
 for(let j=0;j<17;j++)tree(k*(128+random()*222),-514+random()*16,9+random()*10,true)
 for(let j=0;j<15;j++)tree(k*(135+random()*210),80+random()*20,8+random()*9,true)
 row(213*k,64,47,13,8)
 row(k*170,-528,161,7,5)
}
function cityWall(x,z,length,side){
 let r=side?pi/2:0
 box(0xb03825,x,5,z,length,10,11,r,plaster)
 box(0x726b5f,x,.21,z,length,2.42,11.42,r,stone)
 box(0x8c867d,x,10,z,length,.54,11.32,r,stone)
 blocked(x,z,side?11:length,side?length:11)
 for(let k of [-1,1])box(0x888279,x+(side?5*k:0),10.73,z+(side?0:5*k),length,1.09,.66,r,stone)
}
function corner(x,z){
 box(0xbd3622,x,4.68,z,21,11.44,21,0,plaster)
 box(0x7e7062,x,.49,z,21.4,2.35,21.4,0,stone)
 box(ash,x,10.48,z,21.7,.45,21.7,0,stone)
 for(let i=0;i<3;i++){
 let w=19-i*3.8,y=10.72+i*4.9
 row(x,z,w,8-i,3.87,false,y,true)
 row(x,z,w-.4,8-i,3.91,true,y,true)
 for(let k of [-1,1])for(let a of [-1,1]){
 let u=x+k*(w/2-.29),v=z+a*(w/2-.29)
 for(let q of [-1,1]){
 let bx=x+k*(2.1-i*.21)*q,bz=z+a*(2.1-i*.21)*q
 face(white,bx,y+1.83,v+a*.35,3.36,2.84,a>0?0:pi,panelMat)
 face(white,u+k*.35,y+1.83,bz,3.36,2.84,k*pi/2,panelMat)
 }
 }
 }
 roof(x,25.26,z,14,14,4.6,{quality:2})
 for(let k of [-1,1])for(let j of [-1,1]){
 let X=x+k*6.77,Z=z+j*6.77
 box(red2,X,12.61,Z,6.1,3.87,6.1,0,wood)
 face(white,X,12.59,Z+j*3.07,5.33,2.94,j>0?0:pi,panelMat)
 face(white,X+k*3.07,12.59,Z,5.33,2.94,k*pi/2,panelMat)
 face(white,X,14.21,Z+j*3.1,6,.48,j>0?0:pi,beam)
 face(white,X+k*3.1,14.21,Z,6,.48,k*pi/2,beam)
 roof(X,14.72,Z,9.32,9.32,2.36,{quality:1})
 }
}
gateBase(-558,57,25,[[-12,2.4],[0,3],[12,2.4]])
hall(0,-558,38,14,11.3,19.2,7,'神武门','double',1)
for(let k of [-1,1]){
 cityWall(k*216,385,321,false)
 cityWall(k*202,-561,348,false)
 cityWall(k*370,-162,800,true)
 cityWall(k*370,329,112,true)
 row(k*370,256,38,17,10,true,10,true)
 box(red,k*370,5,256,15,10,38,0,plaster)
 corner(366*k,-557);corner(366*k,381)
}
// Moat, wooded landscape and the five summits of Jingshan
const moat=shiny(0x476c73,65,0x738899)
box('white',0,-.94,-86,862,.23,1070,0,moat)
const land=basic(0x78714d,{map:lime})
box('white',0,-2.88,-86,3800,1,3600,0,land)
for(let k of [-1,1]){
 box(0x96938c,428*k,-1.36,-86,3,2.74,1068,0,stone)
 box(0x96938c,0,-1.36,k*534-86,857,2.74,3,0,stone)
}
for(let i=-2;i<=2;i++){
 let y=43-abs(i)*9
 orb(0x405531,i*69,-6,-747,234,2*y+12,185,0,plaster)
 row(i*69,-747,i===0?17:12,10,6,false,y)
 if(!i)row(0,-747,14,9,5,false,y+7)
}
for(let j=0;j<420;j++){
 let x=random()*1220-610,z=random()*1480-826
 if(abs(x)<440&&abs(z+86)<550)continue
 let r=random()*13+9
 add(rockGeo,any([0x354c32,0x52623c,0x6d7446]),x,2,z,r,r*1.51,r,random())
}
// Optional ceremonial display. Separate from the permanent architecture.
const procession=new T.Group()
scene.add(procession)
const flagGeo=new T.PlaneGeometry(1,1,24,40)
let pos=flagGeo.attributes.position
for(let i=0;i<pos.count;i++){
 let u=pos.getX(i)+.5,v=.5-pos.getY(i)
 pos.setZ(i,v*(sin(u*11+v*6)*.081+sin(u*23-v*4)*.033+v*.32))
 pos.setX(i,u-.5+v*v*.17)
 pos.setY(i,.5-v+sin(7*u+v*2.6)*.024*v)
}
flagGeo.computeVertexNormals()
const colors=['#931407','#e79a10','#213449','#9c2515']
const silk=colors.map((ink,i)=>{
 let map=texture(512,1280,(a,w,h)=>{
 a.fillStyle=ink;a.fillRect(0,0,w,h)
 a.strokeStyle=i===1?'#97240f':'#ffc55b'
 for(let j of [11,21,48,55]){a.lineWidth=j===21?8:3;a.strokeRect(j,j,w-2*j,h-2*j)}
 for(let j=0;j<12;j++)for(let x of [35,477])rosette(a,x,104+j*96,12)
 for(let j=0;j<35;j++)cloud(a,84+random()*346,75+random()*1130,12+random()*20,'#ffdd7473')
 for(let j of [295,640,985]){
 let c=i===1?'#992812':'#ffd87c'
 a.strokeStyle=c;a.lineWidth=4;a.beginPath();a.arc(256,j,164,0,2*pi);a.stroke()
 dragon(a,256,j,155,c)
 }
 })
 return shiny('white',11,0x452519,{map,side:T.DoubleSide})
})
function parade(g,m,x,y,z,w,h,d,r=0){
 let o=new T.Mesh(g,m);o.position.set(x,y,z);o.scale.set(w,h,d);o.rotation.y=r;o.castShadow=o.receiveShadow=true;procession.add(o)
}
const pole=shiny(0x772012),tip=shiny(0xf6b542,46,0x956329),foot=basic(0x95918a,{map:limestone})
for(let k of [-1,1])for(let i=0;i<4;i++){
 let X=k*(18.9+i*3.45),Z=72.5-i*4.2,H=15.1-i*.48
 parade(cube,foot,X,.29,Z,1.1,.58,1.1)
 parade(round,tip,X,.86,Z,.51,.7,.51)
 parade(round,pole,X,H*.5,Z,.155,H,.155)
 for(let j of [1.29,H-.24,H-7.8])parade(round,tip,X,j,Z,.214,.23,.214)
 parade(orbGeo,tip,X,H+.18,Z,.42,.65,.42)
 parade(cube,tip,X-k*1.54,H-.14,Z,3.89,.085,.087)
 parade(flagGeo,silk[i],X-k*1.59,H-3.87,Z,2.93,7.31,2.86)
 for(let j=0;j<8;j++)parade(round,j%2?pole:tip,X-k*(.39+.362*j)+.48,H-7.88+sin(j)*.13,Z+.88,.047,.71,.047)
}
paving(-463,-550,70,256,-.032,granite,0x9a9386,6,6)
paving(0,-654,861,65,-.033,brickmap,0xb2b0ae,8,8)
paving(0,-595,16,65,.008,granite,white)
for(let k of [-1,1]){
 rail(k*8,-621,k*8,-570,0)
 for(let i=0;i<9;i++){
 let a=k*(32+i*36)
 tree(a,-632,9+random()*6,i%2===1)
 }
}
for(let j=0;j<9;j++)tree(-434,-471-j*13,9+random()*7,j%3===1)
for(let k of [-1,1])for(let j=0;j<12;j++){
 let a=k*(30+27*j)
 row(a,-666,24,12,6)
}
const waterMirror=new Reflector(new T.PlaneGeometry(855,1065),{textureWidth:864,textureHeight:512,multisample:0,clipBias:.001})
waterMirror.position.set(0,-.552,-86);waterMirror.rotation.x=-pi/2
waterMirror.material.fragmentShader=`
 varying vec4 vUv;uniform sampler2D tDiffuse;
 float r(vec2 p){return fract(sin(dot(p,vec2(34.5,67.4)))*24572.12);}
 float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(r(i),r(i+vec2(1.,0.)),f.x),mix(r(i+vec2(0.,1.)),r(i+1.),f.x),f.y);}
 void main(){
 vec2 q=vUv.xy/vUv.w;
 float n=noise(q*vec2(43.,384.))+.65*noise(q*vec2(79.,731.))-.8;
 vec3 reflected=texture2D(tDiffuse,q+vec2(n*.003,n*.018)).rgb;
 gl_FragColor=vec4(mix(vec3(.028,.109,.126),reflected*vec3(.79,.86,.92),.68)+n*.027,1.);
 #include <colorspace_fragment>
 }`
scene.add(waterMirror)

// East precinct, Qianlong's retirement palace. The image is an unmodified
// CC BY-SA 3.0 panorama by Netopyr-e. The surface maps only the historic tiles.
const wallPhoto=await readImg('nine.jpg')
const glaze=new T.Texture(wallPhoto)
glaze.colorSpace=T.SRGBColorSpace;glaze.anisotropy=8;glaze.needsUpdate=true
function nineDragons(x,z){
 const w=29.47
 box(ash,x,.24,z,w+.39,.5,.96,0,stone)
 box(white,x,.51,z,w+.46,.13,1.11,0,stone)
 box(0x307477,x,1.89,z,w,2.67,.48)
 box(ochre,x,3.29,z,w+.36,.17,.83)
 box(navy,x,3.46,z,w+.54,.16,.83)
 add(lowRoof(w+.96,1.35,.42),'white',x,3.57,z,1,1,1,0,roofMat)
 box(gild,x,4,z,w+.15,.15,.29,0,metal)
 for(let i=0;i<62;i++)box(i%2?green:0x274c42,x+(i-30.5)*.48,3.37,z-.4,.14,.18,.46)
 const pos=[],uv=[],idx=[],nx=288,ny=32
 for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
 let u=i/nx,v=j/ny,q=u*2-1
 let Y=.122+.064*q*q+v*(.757-.135*q*q)
 let shift=.024*cos(u*9*2*pi)*sin(v*pi)
 pos.push(x-w*q/2,.56+v*2.66,z-.27+shift)
 uv.push(.015+.962*u,Y)
 let n=j*(nx+1)+i
 if(i*j)idx.push(n-nx-2,n-nx-1,n,n-nx-2,n,n-1)
 }
 mesh(geometry(pos,uv,idx),shiny(white,31,0x4b5c62,{emissive:0x898c8d,emissiveMap:glaze,map:glaze,bumpMap:glaze,bumpScale:.15}))
 for(let k of [-1,1]){
 wall(x+k*31,z,32,false,3.25,.62)
 wall(x+k*46.5,z-75,150,true,5.1)
 gateMarker(x+k*30,z-16)
 }
 blocked(x,z,w,.68)
 function gateMarker(X,Z){vessel(X,0,Z,1.01,true)}
 row(x,z-45,34,11,7.4,false,0,true,true)
 plaque(x,5.21,z-38.7,'皇极门',4.77)
 singleTerrace(x,z-92,62,32,2.3,11)
 hall(x,z-92,44,19,2.3,18.3,9,'皇极殿','double',1)
 for(let k of [-1,1])row(x+39*k,z-84,78,8,5,true)
}
nineDragons(284,-235)
const landscape=texture(512,1060,(a,w,h)=>{
 a.fillStyle='#e4d0a6';a.fillRect(0,0,w,h)
 let seedVal=seed
 for(let i=0;i<8;i++){
 let y=205+i*116,q=random()*6
 a.fillStyle='rgba(56,65,57,'+(.12+i*.042)+')'
 a.beginPath();a.moveTo(0,h)
 let top=[]
 for(let j=0;j<=w;j++){
 let v=y+cos(j/115+q)*140+cos(j/47+q)*32+sin(j*.18)*5+random()*8
 top.push(v);a.lineTo(j,v)
 }
 a.lineTo(w,h);a.fill()
 for(let j=0;j<1100;j++){
 let X=Math.floor(random()*w),Y=top[X]+random()**2*191
 a.fillStyle='#35352529';a.fillRect(X,Y,random()*4,random()*14)
 }
 if(i>3)for(let j=0;j<11;j++){
 let X=Math.floor(random()*w),Y=top[X]+6
 a.fillStyle='#24291881';a.fillRect(X,Y-24,1.5,24)
 for(let k=0;k<20;k++){
 a.beginPath();a.ellipse(X+random()*18-9,Y-12-random()*22,random()*6,random()*4,0,0,pi*2);a.fill()
 }
 }
 }
 a.fillStyle='#98291c';a.fillRect(432,75,27,37)
 seed=seedVal
})
const scrollMat=basic(white,{map:landscape})
function yangxin(x,z){
 wall(x-27,z-4,84,true);wall(x+27,z-4,84,true)
 wall(x,z-45,54)
 for(let k of [-1,1]){
 wall(x+k*16,z+36,22)
 row(x+k*22,z+18,25,6,4.6,true)
 }
 row(x,z+36,10,6,4.8,false,0,true,true)
 row(x,z-21,34,11,7.6)
 row(x,z-10,11,6,5,true)
 singleTerrace(x,z,39,18,.87,8)
 hall(x,z,33,13,.87,12.4,3,'养心殿','hall',2)
 for(let k of [-1,1]){
 let X=x+k*11
 for(let j of [-1,1]){
 column(X+j*1.9,.87,z+6.5,4.38,.51)
 let u=X+j*3.64
 cabinet(u,.88,z-2,2.73,3.47)
 }
 vessel(x+k*7,0,z+12,1.24,true)
 tree(x+k*16,z+22,10,true)
 }
 for(let j=0;j<2;j++){
 let X=x-j*10.75
 box(0x4a2513,X,2.96,z-2.6,7.51,4.18,.16,0,wood)
 for(let i of [-1,0,1]){
 let u=X+i*2.22
 box(brass,u,2.79,z-2.4,1.74,3.21,.1,0,metal)
 face(white,u,2.8,z-2.32,1.6,3.09,0,scrollMat)
 }
 plaque(X,4.71,z-.98,j?'三希堂':'中正仁和',j?2.58:3.71)
 desk(X,.92,z+.12,1.05)
 box(0x661610,X,.921,z,5,.042,4.2,0,wood)
 face(white,X,.958,z,4.15,3.91,rotation(-pi/2),carpet)
 blocked(X,z-2.53,7.5,.16)
 for(let s of [-1,1]){
 vessel(X+2.78*s,.89,z-.62,.76,true)
 }
 }
 let lamp=new T.PointLight(0xffdfaa,15,13)
 lamp.position.set(x-9,4,z+2);scene.add(lamp)
}
yangxin(-99,-264)
const scrollPhoto=await readImg('boyuan.jpg')
const inkRoll=new T.Texture(scrollPhoto)
inkRoll.colorSpace=T.SRGBColorSpace;inkRoll.anisotropy=8;inkRoll.needsUpdate=true
inkRoll.offset.set(.683,.0);inkRoll.repeat.set(.167,1)
face(white,-109.75,2.172,-263.88,1.77,.813,rotation(-pi/2),basic(white,{map:inkRoll,side:T.DoubleSide}))
for(let k of [-1,1]){
 const X=-109.75+k*.87
 cyl(0xe0cda3,X,2.195,-263.88,.108,1,.108,rotation(pi/2),stone)
 for(let l of [-1,1])cyl(0x412014,X,2.195,-263.88+.538*l,.061,.113,.061,rotation(pi/2),wood)
}

// A region uses local metres. The atlas shows relative positions, not continuous distances.
const regions=[
 ['紫禁城','宫城','沿中轴穿过外朝三大殿、内廷后三宫，或到养心殿西暖阁展读《伯远帖》。',3,0,10,1580],
 ['圆明园','福海与九洲','以福海为中心，碧水环绕三岛。向北看方壶胜境，向西可到九洲与前朝。',18,-80,0,745],
 ['长春园','西洋楼与含经堂','从海晏堂的十二生肖水池到远瀛观前的大水法，再转入黄花阵。',24,0,12,540],
 ['绮春园','湖岛与寺院','小桥穿过荷塘，湖心亭与园门旁的正觉寺隔水相望。',28,0,0,450],
 ['清漪园','万寿山与昆明湖','登临佛香阁，沿长廊望南湖岛与十七孔桥。这里是后来颐和园的前身。',30,0,20,660],
 ['西苑与景山','琼岛与皇城北部','由太液池北部的白塔沿岸东行，登景山眺望紫禁城。',33,0,38,744],
 ['天坛','祈谷与祭天','循丹陛桥串联祈年殿、皇穹宇和圜丘，观赏蓝瓦与白石的祭天建筑群。',36,0,0,632],
 ['西山诸园','香山与玉泉山','循山麓古道观香山静宜园与玉泉山静明园，转入畅春园的园林意境。',39,0,26,666]
]
const added=[
 [1,'蓬岛瑶台','福海',-13,5.1,85,-.16,.035,0,0,'福海水面上的三岛借取海上仙山的意象。蓬岛瑶台倚水筑阁，以桥相接。此处从湖面望向岛上，水面可自由泛舟。'],
 [1,'方壶胜境','福海北岸',18,4.2,-67,.14,.104,0,-182,'三重殿阁临水而立，白石台基伸入湖中。方壶胜境取意海上仙山，原有大量佛像和宗教陈设。这里重现的是水岸建筑的层次。'],
 [1,'九洲清晏','后湖',-238,3.3,79,0,.105,-238,26,'九洲清晏是皇帝在园内寝居的重要场所。后湖周围分布九个岛屿，水道穿行其间，构成圆明园早期的核心景区。'],
 [1,'正大光明','前朝',-238,3.4,198,0,.096,-238,139,'正大光明殿是圆明园处理政务、接见臣工和举行典礼的正殿。殿前庭院开阔，山石树木环绕，和紫禁城前朝的广场气象不同。'],
 [1,'平湖秋月','福海西北',-154,3.3,-60,-.073,.101,-151,-102,'借西湖十景之名，临湖布置敞轩与亭台。向东回望，水天开阔，适合在暮色下看远处的岛屿。'],
 [1,'万方安和','后湖西岸',-355,16.1,-7,-.16,-.17,-345,-72,'万方安和又称万字房，曲折的殿宇架在水上。切换鸟瞰，可以看出四边转折回绕的建筑平面。'],
 [2,'海晏堂','西洋楼',0,3.45,52,0,.075,0,-8,'海晏堂前的水力钟以十二生肖依次喷水报时。此景取十二道水柱齐出的午时意象。兽首和人物由小型铜像概括，水柱轨迹与飞沫作示意表现。'],
 [2,'大水法','远瀛观',118,4.45,40,0,.103,118,-7,'大水法在远瀛观南面。石雕拱门、两侧水塔和水池组成层层展开的喷泉景观。铜版画记录了这片建筑在毁坏前的外观。'],
 [2,'黄花阵','西洋楼西端',-121,3.54,42,0,.044,-121,0,'矮墙回绕，中心设八方亭。黄花阵是一座花园迷宫。由南口入阵，沿墙行走，或用鸟瞰观察路径。'],
 [2,'含经堂','长春园南部',-5,3.3,194,0,.097,-5,135,'长春园不只有西洋楼。含经堂是中式宫殿群的重要建筑，周围原有书斋、佛堂和收藏石刻的长廊。'],
 [3,'鉴碧亭','绮春园',-17,3.4,51,-.31,.051,0,0,'绮春园在圆明园、长春园以南，由多座小园陆续合并而成。清末才改称万春园。这里以湖心亭、荷叶和曲桥表现小园水景。'],
 [3,'正觉寺','绮春园南缘',-78,3.55,151,0,.108,-78,98,'正觉寺是绮春园南部的佛寺，有独立的山门。这里选取山门、院落和佛阁，表现寺院与园林相邻的布局。'],
 [4,'佛香阁','万寿山前',-7,4.36,71,-.054,.161,0,-109,'清漪园依山面湖。佛香阁高踞万寿山前山，位于南北建筑轴线上。这里表现的是清漪园时期的意境，山体与湖面尺度作了压缩。'],
 [4,'十七孔桥','昆明湖',82,4.7,229,.022,.015,81,116,'十七孔桥由东岸通向南湖岛，中间券洞最大，两侧渐次收小。可泛舟从桥侧看孔洞与倒影，也能登上桥面。'],
 [4,'长廊','万寿山南麓',-128,2.12,-54.6,-1.54,.002,-83,-55,'长廊随湖岸延伸，连接前山各处建筑。此处以分段的彩画廊、重檐亭和湖岸杨柳表现其步移景异的空间。'],
 [5,'琼岛白塔','北海',-119,5.33,103,0,.201,-119,-48,'太液池北部的琼华岛上，白塔立在永安寺后方。山门、殿堂和塔身沿坡递升，水面映出白色覆钵与金色塔刹。'],
 [5,'五龙亭','北海北岸',-133,2.59,-123,.13,.035,-142,-193,'五座水亭沿岸展开，曲折的石桥串联其间。从湖面可见居中的重檐亭与两侧四亭。'],
 [5,'万春亭','景山',167,41.4,3,pi,-.161,167,-14,'景山五峰上各有一亭。由最高的万春亭向南，越过筒子河，可见紫禁城中轴。远景中的宫城采用缩略模型，精细场景可从总览进入。'],
 [6,'祈年殿','祈谷坛',0,3.5,-47,0,.211,0,-134,'祈年殿立在三层圆形石台上，三重蓝色琉璃瓦檐向上收分。乾隆年间三层屋面统一改作蓝瓦。此处取雷火焚毁、重建以前的形制意象。'],
 [6,'皇穹宇','圜丘坛北',0,2.63,93,0,.176,0,40,'皇穹宇是单檐圆殿，围墙以回声著称。这里保留正殿、两庑和圆墙的主体关系。'],
 [6,'圜丘','祭天坛',0,6.55,218,0,-.036,0,147,'圜丘为三层露天圆坛。清代冬至祭天时在此行礼。白石栏板和放射状石缝围绕坛心展开。'],
 [7,'昭庙','香山静宜园',-170,3.4,9,0,.205,-170,-75,'香山静宜园依山造景。昭庙建于乾隆年间，为接待六世班禅而建，汉藏建筑形式并置。此处以红台、白墙和琉璃塔概括山寺。'],
 [7,'玉峰塔','玉泉山静明园',74,4.43,48,.094,.199,65,-62,'玉泉山以泉水与塔影著称。七层玉峰塔立于山上，可隔湖看塔，也能沿山坡游览。'],
 [7,'畅春园','海淀',186,2.66,212,0,.079,186,162,'畅春园兴盛于康熙时期。这里以素瓦、池岸和书斋构成写意场景，不推定某一殿宇在咸丰年间仍保持原貌。']
]
const zoneOf=i=>i<18?0:added[i-18][0]
const placesOf=id=>stops.map((v,i)=>i).filter(i=>zoneOf(i)===id)
const galleries={
 21:['Hall_of_Rectitude_and_Honor.jpg','《圆明园四十景图》正大光明','沈源、唐岱、汪由敦 · CC BY-SA 3.0'],
 24:['Yuanmingyuan_haiyan.jpg','《西洋楼铜版画》海晏堂','清代宫廷铜版画 · 公版'],
 25:['Yuanmingyuan_dashuifa.jpg','《西洋楼铜版画》大水法正面','伊兰泰等绘制 · 公版']
}

flush()
const cache=[],permanent=new Set([sun,sun.target,hem,waterMirror])
let area=0,grounds=[],streams=[],waterFlights=[]
function capture(){
 flush()
 const group=new T.Group(),objects=scene.children.filter(o=>!permanent.has(o))
 group.add(...objects)
 const pieces=objects.filter(o=>o.isInstancedMesh).map(o=>({o,c:o.boundingSphere.center,r:o.boundingSphere.radius}))
 return {group,pieces,objects,lists:[lods.splice(0),blocks.splice(0),terraces.splice(0),ramps.splice(0)],grounds,streams,waterFlights}
}
cache[0]=capture()
let current
const builders=[]
function useRegion(id){
 if(current&&area===id)return
 if(current)scene.remove(current.group)
 area=id
 if(!cache[id]){
 for(const list of [lods,blocks,terraces,ramps])list.length=0
 grounds=[];streams=[];waterFlights=[]
 seed=1805+id*267;detail=0;builders[id]()
 cache[id]=capture()
 }
 current=cache[id];scene.add(current.group)
 ;[lods,blocks,terraces,ramps].forEach((list,i)=>{list.length=0;list.push(...current.lists[i])})
 ;({grounds,streams,waterFlights}=current)
 waterMirror.position.z=area?0:-86
 waterMirror.scale.set(area?1.56:1,area?1.24:1,1)
 renderer.shadowMap.needsUpdate=true
}
const slate=texture(256,512,(a,w,h)=>{
 a.filter='grayscale(100%) brightness(1.28)';a.drawImage(goldTile.image,0,0,w,h)
})
const tileShades=[]
function glazed(color){
 const m=shiny(color,38,0x695f52,{map:slate,bumpMap:slate,bumpScale:.058,side:T.DoubleSide})
 tileShades.push([m,color]);return m
}
const celadon=glazed(0x277066),indigo=glazed(0x214a7b),gray=glazed(0x52595e),jadeRoof=glazed(0x35744a)
const lichen=basic(white,{map:lime}),moss=basic(0x607833),blooms=basic(0xef898b),lotusM=basic(0x72a145),willow=basic(0x97b33e,{map:treeLeaf,alphaTest:.49,side:T.DoubleSide})
const padGeo=new T.CircleGeometry(.5,12,.09,pi*1.91)
const waterBlue=shiny(0x548689,57,0x756d51)
const waveMap=texture(512,512,(a,w,h)=>{
 a.fillStyle='#628d8d';a.fillRect(0,0,w,h)
 for(let j=0;j<7000;j++){
 a.fillStyle=any(['#ffffff17','#2a55573c','#aed6dd3c'])
 a.fillRect(random()*w,random()*h,random()*31,random()*2)
 }
})
const greenLake=shiny(0xc9eeea,57,0x515151,{map:waveMap})
// Clumps of leaves on a translucent cutout, reused for a distant woodland canopy.
const boughs=texture(512,512,(a,w,h)=>{
 let backup=seed
 for(let i=0;i<85;i++){
 let t=i*2.4,r=196*Math.sqrt(random()),X=256+r*cos(t),Y=256+r*sin(t)
 for(let j=0;j<46;j++){
 let q=random()*pi*2,R=49*Math.sqrt(random()),x=X+R*cos(q),y=Y+R*sin(q),l=174+random()*86+(Y-y)*.62+(230-y)*.21
 a.fillStyle='rgb('+l+','+l+','+l+')'
 a.beginPath();a.ellipse(x,y,6+random()*9,3+random()*4,t+q*.4,0,pi*2);a.fill()
 }
 }
 seed=backup
})
const summerTrees=basic(white,{map:boughs,alphaTest:.4,side:T.DoubleSide}),springTrees=summerTrees.clone()
function woodedRim(water){
 const backup=seed
 let p=[],uv=[],idx=[]
 for(let i=0;i<=224;i++){
 let t=i*pi/112,X=cos(t),Z=sin(t),r=386+26*sin(t*13)+22*cos(t*7)
 if(r*X< -270)r+=84
 if(r*Z>245&&area===5)r+=68
 for(let j=0;j<12;j++){
 let a=r+26*j,Y=j?max(.15,(sin(t*16+j*.3)+cos(t*9-j*.6)+2.1)*min(10,j*2.4)):-3
 let x=a*X,z=a*Z,n=p.length/3
 p.push(x,Y,z);uv.push(i*.17,j*.36)
 if(i*j)idx.push(n-13,n-1,n,n-13,n,n-12)
 if(j&&j<=4){
 let h=11+random()*18
 for(let u=0;u<3;u++)add(spray,any([0xd2dfcd,white,0xbfbb94]),x,Y+h*.21,z,h*1.56,h,1,rotation(.4,t+u*pi/3,random()*.46),summerTrees)
 }
 }
 }
 mesh(geometry(p,uv,idx),turf,0,0,0,false)
 seed=backup
}
function panorama(water=true,rough=1){
 if(water)box(white,0,-.91,0,1380,.45,1380,0,greenLake)
 else{box(white,0,-.24,0,1310,.45,1310,0,turf);grounds.push([0,0,640,640,0,1])}
 for(let m=0;m<3;m++){
 let p=[],uv=[],idx=[],colors=[]
 for(let i=0;i<=500;i++){
 let a=i*pi/250,r=480+138*m+cos(a*7)*23
 let h=(.56+.27*cos(a*6+4*m)+.17*sin(11*a+2*m)+.093*cos(29*a)+.038*sin(93*a)+random()*.046)*rough*(68+m*52)
 for(let j=0;j<7;j++){
 let b=j/6,R=r+b*(110+m*45)
 p.push(sin(a)*R,-2+h*b**1.55,cos(a)*R)
 uv.push(i/30,b)
 let c=col([0x748477,0x91a3a1,0xb3bcc2][m]).multiplyScalar(.78+b*.36+random()*.08)
 colors.push(...c)
 let n=p.length/3-1
 if(i*j)idx.push(n-8,n-1,n,n-8,n,n-7)
 }
 }
 let g=geometry(p,uv,idx);g.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,map:lime,fog:false}),0,0,0,false)
 }
 woodedRim(water)
}
function isle(x,z,w,d,h=.12,trees=10,rocky=true){
 const p=[],uv=[],idx=[]
 for(let i=0;i<=80;i++){
 let a=i*pi/40,r=1+.044*sin(a*6)+.041*cos(a*9+z)+.038*sin(a*3+x)
 for(let j=0;j<=5;j++){
 let k=j*.2
 p.push(x+cos(a)*r*k*w,h-(j===5?2.8:0),z+sin(a)*r*k*d)
 uv.push(i*.07,j*.24)
 let n=p.length/3-1
 if(i*j)idx.push(n-7,n-1,n,n-7,n,n-6)
 }
 }
 mesh(geometry(p,uv,idx),turf)
 grounds.push([x,z,w*.91,d*.91,h])
 if(rocky)for(let j=0;j<min(158,(w+d)*1.6);j++){
 let a=random()*2*pi,r=.9+random()*.07,t=1.1+random()*2.4
 add(rockGeo,any([0x93897a,0x555647,0x5e6553,0x8a867d]),x+cos(a)*w*r,h-1.07,z+sin(a)*d*r,t*1.38,t,t,random()*4,lichen)
 }
 for(let j=0;j<trees;j++){
 let a=j*2.4+z,r=.61+random()*.18
 grove(x+cos(a)*w*r,z+sin(a)*d*r,5+random()*9,h,j%4===1)
 }
}
function grove(x,z,h,y=0,blossom=false){
 // Preserve the approach and avoid planting through the main axes.
 for(const [id,mid,r,a,b] of [[1,-238,24,10,209],[1,-345,34,-110,9],[1,-150,15,-110,-37],[2,118,29,-38,67],[2,0,29,-29,65],[4,0,25,-126,-28],[5,-119,17,-52,115],[7,-170,38,-152,23],[7,186,17,132,226]]){
 if(area===id&&abs(mid-x)<r&&z>a&&z<b){
 for(let j=0;j<192;j++)random()
 return
 }
 }
 const old=detail;detail=358
 bar([x,y-.3,z],[x+.47,y+h*.72,z],h*.047,bark,thin)
 for(let i=0;i<8;i++){
 let t=i*2.4,k=h*(.31-i*.027),X=x+k*cos(t),Z=z+k*sin(t),Y=y+h*(.54+.06*i)
 bar([x+.32,Y-h*.25,z],[X,Y,Z],h*.019,bark)
 for(let j=0;j<3;j++){
 let w=h*(.54+random()*.14)
 add(spray,any([0xbec6ac,0xf7fff7,0xe9dbb8]),X,Y,Z,w,w*.85,1,rotation(random()*1.7-.85,j*1.03+t,random()*.7),blossom?springTrees:summerTrees)
 }
 }
 detail=old
}
function hill(x,z,w,d,h,trees=50){
 let p=[],idx=[],uv=[]
 const fn=(X,Z)=>h*max(0,1-((X-x)/w)**2-((Z-z)/d)**2)**1.4
 for(let i=0;i<=72;i++)for(let j=0;j<=16;j++){
 let a=i*pi/36,r=j/16,X=x+cos(a)*r*w,Z=z+sin(a)*r*d,n=p.length/3
 p.push(X,fn(X,Z)-(j===16?2:0),Z);uv.push(i*.145,j*.21)
 if(i*j)idx.push(n-18,n-1,n,n-18,n,n-17)
 }
 mesh(geometry(p,uv,idx),turf)
 grounds.push([x,z,w,d,0,2,fn])
 for(let i=0;i<trees;i++){
 let a=i*2.4,r=.29+random()*.68,X=x+r*w*cos(a),Z=z+r*d*sin(a)
 if(abs(X-x)>10||Z<z)grove(X,Z,6+random()*10,fn(X,Z)-.16,i%8===0)
 }
}
const strand=texture(256,512,(a,w,h)=>{
 for(let i=0;i<23;i++){
 let x=12+random()*224,l=225+random()*270,t=random()*6
 a.strokeStyle='#847e38';a.lineWidth=.7;a.beginPath();a.moveTo(x,0)
 for(let j=0;j<l;j+=6)a.lineTo(x+sin(j/88+t)*10,j)
 a.stroke()
 for(let j=0;j<l;j+=5){
 a.fillStyle=any(['#999','#ccc','#eee','#fff','#aaa'])
 a.beginPath();a.ellipse(x+sin(j/88+t)*10+random()*6-3,j,2.3,10,random()*1.12-.56,0,pi*2);a.fill()
 }
 }
})
const hanging=basic(0x829933,{side:T.DoubleSide,map:strand,alphaTest:.46})
function weeping(x,z,h){
 let s=h/11
 bar([x,-.8,z],[x-.62*s,h*.42,z],.69*s,bark,round)
 for(let i=0;i<15;i++){
 let t=i*2.4,r=s*(2.9+random()*2.56),X=x+cos(t)*r,Z=z+sin(t)*r,Y=h*(.68+random()*.32)
 const A=[x-.62*s,h*.38,z],B=[x+cos(t)*r*.47,Y-.99*s,z+sin(t)*r*.47],C=[X,Y,Z]
 bar(A,B,.27*s,bark);bar(B,C,.128*s,bark)
 for(let j=0;j<4;j++)add(spray,white,X,Y,Z,5.42*s,3.6*s,1,rotation(random()*2,t+j*.76),willow)
 for(let j=0;j<3;j++)face(white,X+cos(t+j*2)*s,Y-3.27*s,Z+sin(t+j*2)*s,3.9*s,7.09*s,t+j*1.08,hanging)
 }
}
function lotuses(x,z,r,n){
 let l=detail;detail=125
 for(let i=0;i<n;i++){
 let a=random()*2*pi,d=Math.sqrt(random())*r,X=x+cos(a)*d,Z=z+sin(a)*d,k=.41+random()*.64
 add(padGeo,any([0xccccb5,0xffffbb,white,0x96b2b2]),X,-.504+random()*.076,Z,k,k,1,rotation(-pi/2+random()*.115,a),lotusM)
 if(i%5)continue
 let h=random()*.54-.17
 bar([X,-.66,Z],[X,h,Z],.021,0x41612a)
 for(let j=0;j<8;j++)add(smallOrb,j%2?0xffb7d9:white,X+.12*cos(j*.785),h+.09,Z+.12*sin(j*.785),.17,.32,.14,rotation(.85,-j*.785),blooms)
 }
 detail=l
}
function spike(x,y,z,s){
 for(let i=0;i<4;i++)cyl(gild,x,y+i*.2*s,z,(1.17-i*.25)*s,.22*s,(1.17-i*.25)*s,0,metal)
 orb(gild,x,y+s*.96,z,.64*s,.68*s,.64*s,0,metal)
}
function lantern(x,y,z,s=1){
 cyl(brass,x,y-.19*s,z,.042*s,.4*s,.042*s)
 orb(0xe72f12,x,y-.78*s,z,.81*s,.94*s,.81*s,0,wood)
 for(let j of [-1,1])cyl(gild,x,y-(.78+j*.436)*s,z,.43*s,.127*s,.43*s,0,metal)
 cyl(gild,x,y-1.46*s,z,.11*s,.55*s,.11*s)
}
function roundRoof(x,y,z,R,h,N,m=celadon,inner=0){
 let p=[],uv=[],idx=[]
 let circular=N>16
 let count=circular?N:N*8
 function at(j,t){
 let u=j/(circular?1:8),a=Math.floor(u)*2*pi/N+pi/N,b=a+2*pi/N,q=u%1,r=R+(inner-R)*t
 let Y=y+h*(.41*t+.59*t*t)+(circular?0:.106*R*abs(q*2-1)**3*(1-t)**3)
 return [x+r*(sin(a)*(1-q)+sin(b)*q),Y,z+r*(cos(a)*(1-q)+cos(b)*q)]
 }
 for(let j=0;j<=count;j++){
 for(let v=0;v<=12;v++){
 let n=p.length/3
 p.push(...at(j,v/12));uv.push(Math.round(R*2*pi/.254)*j/count,h*v/7)
 if(v*j)idx.push(n-14,n-1,n,n-14,n,n-13)
 }
 bar(at(j,0),at(j+1,0),min(.23,R*.037),m===indigo?0x345982:ochre,thin,metal)
 if(!circular&&j%8===0)for(let v=0;v<8;v++)bar(at(j,v/8),at(j,(v+1)/8),.19,gild,thin,metal)
 }
 mesh(geometry(p,uv,idx),m)
 for(let j=0;j<3;j++){
 let r=R*(.96-j*.068)
 const g=new T.CylinderGeometry(r,r*.97,.23,N,1,false,pi/N)
 mesh(g,basic([red3,navy,green][j]),x,y-.08-j*.219,z)
 }
 if(!inner)spike(x,y+h,z,R*.17)
}
function rotunda(x,z,y,r,levels=1,N=8,m=celadon,open=true){
 let base=y
 for(let t=0;t<levels;t++){
 let R=r*(1-t*.1),H=R*.84,n=N>16?max(12,Math.round(R*1.75)):N
 for(let j=0;j<n;j++){
 let a=(j+.5)*2*pi/n,q=a+pi/n,X=x+R*sin(a),Z=z+R*cos(a),w=2*R*sin(pi/n),l=R*cos(pi/n)
 column(X,base,Z,H-.48,min(.51,R*.077))
 face(white,x+l*sin(q),base+H-.79,z+l*cos(q),w,.63,q,beam)
 if(!open||t>0){
 if(j!==n-1||t>0)face(white,x+l*sin(q),base+(H-1.06)/2,z+l*cos(q),w,H-1,q,panelMat)
 }
 if(open&&t===0&&j%2===0)lantern(x+(R+.51)*sin(a),base+H-.69,z+(R+.51)*cos(a),.73)
 }
 roundRoof(x,base+H,z,R*1.39,t===levels-1?R*.83:R*.35,N,m,t===levels-1?0:R*.79)
 base+=H+R*.32
 }
}
function covered(x,z,w,side=false,y=.5,m=gray){
 let r=side?pi/2:0
 box(ash,x,y-.37,z,w,.75,4.25,r,stone)
 terraces.push({x,z,w:side?4.25:w,d:side?w:4.25,h:y})
 box(navy,x,y+3.39,z,w,.32,4.16,r)
 add(lowRoof(w,5.26,1.73),white,x,y+3.56,z,1,1,1,r,m)
 let n=Math.round(w/4)
 if(area===4){
 const v=side?0:pi/2
 for(let i=0;i<=n;i++){
 let X=x+(side?0:(i/n-.5)*w),Z=z+(side?(i/n-.5)*w:0)
 box(green,X,y+2.94,Z,3.84,.54,.19,v,wood)
 for(let k of [-1,1]){
 face(white,X+(side?0:.1*k),y+2.94,Z+(side?.1*k:0),3.78,.52,v+(k<0?pi:0),beam)
 box(gild,X,y+2.68,Z,3.74,.035,.22,v,metal)
 }
 if(i===n)continue
 let A=X+(side?0:w/n/2),B=Z+(side?w/n/2:0)
 face(white,A,y+3.206,B,3.5,w/n,rotation(pi/2,v,0),inlay)
 for(let k of [-1,1]){
 box(red2,A+(side?k*1.74:0),y+.49,B+(side?0:k*1.74),w/n,.16,.31,r,wood)
 box(green,A+(side?k*1.74:0),y+.28,B+(side?0:k*1.74),w/n,.25,.16,r,wood)
 }
 }
 }
 for(let j=0;j<=n;j++)for(let k of [-1,1]){
 let u=(j/n-.5)*w,X=side?x+k*1.76:x+u,Z=side?z+u:z+k*1.76
 cyl(red,X,y+1.59,Z,.31,3.29,.31,0,wood)
 if(j<n){
 face(white,X+(side?0:w*.5/n),y+3.05,Z+(side?w*.5/n:0),w/n,.46,k===1?r:r+pi,beam)
 if(j%2===0&&k===1)lantern(X+(side?.5:0),y+2.91,Z+(side?0:.47),.69)
 }
 }
}
function span(x,z,X,Z,w=4,h=2.7,n=1){
 const dx=X-x,dz=Z-z,len=Math.hypot(dx,dz),rot=Math.atan2(-dz,dx),segments=n*6+10
 const lift=t=>.41+h*sin(t*pi)
 for(let i=0;i<segments;i++){
 let t=i/segments,u=(i+1)/segments,Y=lift(t),B=lift(u),L=Math.hypot(len/segments,B-Y)
 let A=x+dx*t,C=z+dz*t
 box(white,A+dx/(segments*2),(Y+B)*.5-.25,C+dz/(segments*2),L+.082,.5,w,rotation(0,rot,Math.atan2(B-Y,len/segments)),stone)
 for(let k of [-1,1]){
 let a=A+k*dz/len*w*.5,b=C-k*dx/len*w*.5
 rail(a,b,a+dx/segments,b+dz/segments,Y,B)
 }
 }
 for(let i=0;i<n;i++){
 const at=(t,b)=>[x+dx*(t+i)/n,b,z+dz*(t+i)/n]
 let H=lift((i+.5)/n)-.23
 for(let j=0;j<16;j++){
 let t=(1-cos(j*pi/16))*.5,u=(1-cos((j+1)*pi/16))*.5
 let a=at(t,H*sin(j*pi/16)-.61),b=at(u,H*sin((j+1)*pi/16)-.61)
 let Y=lift((i+(t+u)*.5)/n),P=(a[1]+b[1])*.5
 if(Y>P)box(ash,(a[0]+b[0])*.5,(Y+P)*.5-.18,(a[2]+b[2])*.5,(u-t)*len/n+.05,Y-P,w-.18,rot,stone)
 for(let k of [-1,1])bar([a[0]+k*dz/len*w*.495,a[1],a[2]-k*dx/len*w*.495],[b[0]+k*dz/len*w*.495,b[1],b[2]-k*dx/len*w*.495],.31,white,cube,stone)
 }
 }
 streams.push((a,b)=>{let u=((a-x)*dx+(b-z)*dz)/(len*len);return u>=0&&u<=1&&abs((a-x)*dz-(b-z)*dx)/len<w*.51?lift(u):0})
}
function boat(x,z,r=0){
 const at=(u,v)=>[x+u*cos(r)+v*sin(r),z-u*sin(r)+v*cos(r)]
 let [A,Z]=at(0,0)
 box(0x4e2617,A,-.27,Z,10,.48,3,r,wood)
 for(let j of [-1,1]){
 let [a,b]=at(j*5.8,0)
 box(0x643117,a,-.073,b,2.1,.36,2.72,rotation(0,r,j*.23),wood)
 for(let i=-2;i<=2;i++){
 let [X,B]=at(i*1.54,j*1.23)
 cyl(red,X,1.21,B,.135,2.35,.135,0,wood)
 if(abs(i)===2)lantern(X,2.2,B,.53)
 }
 }
 box(navy,A,2.33,Z,7.1,.31,3.36,r)
 add(lowRoof(7.8,4.12,1.03),white,A,2.44,Z,1,1,1,r,celadon)
}
function estate(x,z,w,d,name,y=0,m=gray){
 let old=roofMat;roofMat=m
 foundation(x,z,w+3,d+3,y,.79);stairs(x,z+d*.5+1.5,w*.27,y,.79)
 hall(x,z,w,d,y+.79,min(15,w*.43),w>27?7:5,name,'hall',1)
 roofMat=old
}
function waterHall(x,z,name,h=4){
 foundation(x,z,27,21,-.65,1.52)
 stairs(x,z+10.5,6,.02,.85)
 for(let j of [-1,1]){
 rail(x+3*j,z+10.5,x+13.5*j,z+10.5,.87)
 rail(x+13.5*j,z-10.5,x+13.5*j,z+10.5,.87)
 }
 let old=roofMat;roofMat=celadon
 hall(x,z,21,12,.87,14,5,name,'xie',1)
 roofMat=old
 for(let k of [-1,1])for(let i=0;i<2;i++)lantern(x+k*(4.24+i*4.16),4.71,z+6.56,.92)
}
function waterVillage(){
 panorama(true,.94)
 for(let i=0;i<17;i++){
 let a=i*2.4
 isle(277*cos(a),233*sin(a),61+random()*51,43+random()*38,.12,17,false)
 }
 isle(0,0,23,20,.02,2)
 isle(-57,1,17,18,.12,5)
 isle(55,13,21,16,.14,6)
 waterHall(0,0,'蓬岛瑶台')
 for(let [x,z] of [[-57,1],[55,13]]){
 foundation(x,z,12,12,-.65,1.31)
 rotunda(x,z,.66,4.65,x<0?2:1,6,x<0?gray:jadeRoof)
 }
 span(-46,6,-12,6,3.8,2.72)
 span(12,8,44,13,3.6,1.78)
 for(let k of [-1,1]){
 weeping(15*k,6,9+random()*2)
 grove(12*k,-8,12,0,true)
 grove(20*k,-17,16,0,false)
 lotuses(22*k,15,7.4,106)
 }
 weeping(-49,9,10);weeping(44,19,12)
 lotuses(-22,64,6.7,89);lotuses(-2,69,5.6,95);lotuses(34,36,8.5,120)
 isle(-42,64,13,12,.1,1);weeping(-35,65,12.7)
 isle(13,62,9.5,9,.08,0);weeping(10,62,12.6)
 boat(14,32,-.44);boat(-79,41,.57)
 isle(0,-205,90,61,.1,37)
 for(let i=-1;i<=1;i++){
 let X=i*30,Z=-182-abs(i)*10
 foundation(X,Z,32,26,-.8,2.16)
 rotunda(X,Z,1.36,8.45,i?2:3,8,celadon,false)
 rail(X-14,Z+11.6,X+14,Z+11.6,1.36)
 }
 plaque(0,6.97,-173.5,'方壶胜境',5.84)
 for(let k of [-1,1]){
 covered(k*46,-169,40,true,.71)
 rotunda(k*46,-149,.73,4.9,1,6)
 span(0,-144,k*46,-149,4.23,1.5,3)
 }
 span(0,-170,0,-144,5,1.3)
 isle(-238,157,84,76,.17,28)
 isle(-238,35,64,61,.09,18)
 isle(-238,-114,74,46,.12,19)
 isle(-151,-114,32,28,.18,4)
 span(-177,-110,-207,-110,3,1.3)
 span(-174,-11,-124,-18,3.42,1.4,3)
 for(let k of [-1,1]){
 for(let j=0;j<3;j++){
 let x=-238+k*93,z=-114+j*61
 if(k===-1&&j<2)continue
 isle(x,z,38,30,.18,8)
 if(j!==1)row(x,z,22,9,5)
 }
 row(-238+k*35,156,40,9,5,true)
 covered(-238+k*31,37,54,true,.61)
 weeping(-238+k*28,78,10)
 }
 paving(-238,161,56,65,.22,granite,0xb2aaa1)
 estate(-238,139,36,15,'正大光明',.24)
 row(-238,96,26,11,6,false,0,true,true)
 span(-238,66,-238,104,6.8,1.5,3)
 estate(-238,26,32,13,'九洲清晏',.22)
 row(-238,-2,30,11,6)
 row(-238,-116,29,11,6)
 estate(-151,-102,23,11,'平湖秋月',.24)
 weeping(-135,-95,11);weeping(-165,-96,11)
 lotuses(-149,-72,10,125)
 for(let k of [-1,1]){
 covered(-345+12*k,-72,24,false,.81)
 covered(-345,-72+k*12,24,true,.81)
 covered(-345+24*k,-72+10*k,20,true,.81)
 covered(-345-10*k,-72+24*k,20,false,.81)
 }
 rotunda(-345,-72,.86,4.36,1,4,gray)
 for(let i=0;i<11;i++){
 let z=-190+i*39
 if(i===0||i===10)row(206,z,27,12,6)
 isle(216,z,39,37,.08,9,false)
 }
 // Dense groups of courts, covered landings and willow banks around Fuhai.
 const oldTiles=roofMat
 for(let [X,Z,a] of [[138,-176,1],[218,-97,-1],[232,6,1],[225,89,-1],[155,183,1],[56,211,-1],[-50,226,1],[-141,187,-1],[-123,-183,1]]){
 isle(X,Z,41,35,.14,10,false)
 roofMat=a>0?gray:celadon
 row(X,Z-8,26,10,5.35)
 for(let j of [-1,1])row(X+j*16,Z+1,18,6,4,true)
 if(a>0)covered(X,Z+11,24,false,.42,gray)
 else rotunda(X,Z+16,.35,3.95,1,6,celadon)
 weeping(X-19,Z+15,10)
 }
 roofMat=oldTiles
 for(let [X,Z] of [[-306,129],[-317,57],[-344,-128],[90,-208],[150,113],[145,-119],[96,181],[-154,76],[-153,6]]){
 isle(X,Z,17,16,.08,5)
 rotunda(X,Z,.32,4,1,6,gray)
 weeping(X-10,Z+6,10)
 }
 span(-321,-71,-292,-71,3,1.5)
 span(-238,-61,-238,-88,4,1.2)
 span(-346,-95,-344,-120,3,1.7)
 for(let k of [-1,1]){
 covered(-238+k*20,128,19,false,.54,gray)
 lotuses(72*k,-35,12,71)
 }
}
builders[1]=waterVillage
builders[3]=()=>{
 panorama()
 isle(0,0,13,12,.03,2);foundation(0,0,12,12,-.97,1.54)
 rotunda(0,0,.57,4.82,2,8,celadon)
 plaque(0,3.18,4.58,'鉴碧亭',2.74)
 for(let k of [-1,1]){
 isle(62*k,-16,37,31,.08,12)
 span(k*6,0,k*45,-10,3.3,2.06,3)
 weeping(k*43,2,11)
 lotuses(k*13,8,9,173)
 row(k*61,-15,24,11,6)
 }
 isle(-78,112,78,62,.15,27)
 isle(-78,57,56,40,.07,19)
 paving(-78,111,47,76,.195,granite,0xbbb6a4)
 estate(-78,98,33,12,'正觉寺',.2,gray)
 rotunda(-78,61,.3,8.38,2,8,gray,false)
 for(let k of [-1,1])row(-78+26*k,115,44,9,6,true)
 for(let j=0;j<11;j++){
 let a=j*2.4
 isle(154*sin(a),159*cos(a),68,53,.1,15,false)
 }
 boat(16,25,.36);weeping(-30,38,10.65);lotuses(-23,39,7.7,74)
}
builders[4]=()=>{
 panorama(true,1.17)
 hill(0,-128,252,66,46,168)
 isle(0,-83,279,55,.03,24,false)
 for(let k of [-1,1]){
 for(let i=0;i<31;i++){
 const x=k*(53+random()*156),z=-64+random()*5
 grove(x,z,6+random()*5,.12,i%6===1)
 }
 }
 for(let k of [-1,1])for(let j=0;j<3;j++){
 let x=k*(44+j*62)
 covered(x,-55,62,false,.44,j===0?celadon:gray)
 if(j!==1)rotunda(x+27*k,-55,.51,4.49,2,8,celadon)
 weeping(k*(18+j*59),-44,12)
 }
 for(let [z,w,d,h] of [[-109,42,36,46],[-81,29,18,21],[-59,32,15,4]]){
 foundation(0,z,w,d,0,h)
 if(z===-109){
 rotunda(0,z,h,11.2,3,8,roofMat,false)
 plaque(0,h+6.7,z+10.76,'佛香阁',5.4)
 }else{row(0,z,w-4,d-4,6.37,false,h)}
 for(let k of [-1,1])rail(k*2.6,z+d*.5,k*w/2,z+d*.5,h)
 }
 for(let k of [-1,1]){
 for(let i=0;i<4;i++){
 const Z=-59-i*12.5,H=3+i*10.5,X=k*(i%2?21:35)
 box(ash,X,H*.5,Z,18,H,13,0,stone)
 terraces.push({x:X,z:Z,w:18,d:13,h:H})
 row(X,Z,15,9,5.27,false,H)
 }
 }
 // Split stone steps and glazed retaining walls below the tower.
 for(let k of [-1,1]){
 let x=k*15
 for(let i=0;i<3;i++){
 let y=4+i*12.5,z=-56-i*15
 const b=k*(i===1?29:51)
 foundation(b,z,9,14,0,y)
 rail(b-4,z+6,b+4,z+6,y)
 }
 for(let n=0;n<41;n++){
 const u=n/40,Y=22.6+23.4*u,X=k*(3+17*u)
 box(ash,X,Y*.5,-90.15,.52,Y,1.89,0,stone)
 box(white,X,Y,-90.15,.54,.21,2.12,0,stone)
 if(n%3===0)cyl(white,X,Y+.53,-89.13,.24,1.12,.24,0,stone)
 }
 bar([k*3,23.54,-89.13],[k*20,46.94,-89.13],.21,white,cube,stone)
 rail(k*3,-91,k*20,-91,46)
 for(let i=0;i<4;i++)grove(k*(45+i*9),-70,10,1,i===2)
 }
 isle(-29,116,49,38,.14,18);isle(210,112,54,97,.21,22)
 estate(-29,116,27,11,'涵虚堂',.15,celadon)
 span(6,116,156,116,7.5,6.85,17)
 foundation(171,116,18,18,-.8,1.4)
 rotunda(171,116,.6,7.19,2,8,roofMat)
 for(let i=0;i<8;i++){
 let z=-50+i*40
 isle(-248,z,17,43,.05,9,false)
 }
 boat(-38,7,.28);boat(34,55,-.6);boat(127,153,-.38);lotuses(-21,53,6,64)
}

// Western Mansions. Local frontage faces the viewer; not a surveyed footprint.
const cream=0xf1ddba,keystone=0xfff4df,flint=0xb39873
function mason(x,y,z,w,h,d,c=cream,a=0){box(c,x,y,z,w,h,d,a,stone)}
function cornice(x,y,z,w,d){
 for(let [dy,e,h,c] of [[-.22,.14,.19,flint],[-.09,.29,.11,white],[.05,.36,.2,cream],[.22,.54,.16,keystone]])mason(x,y+dy,z,w+e,h,d+e,c)
}
function relief(x,y,z,r,c=keystone){
 for(let i=0;i<12;i++){
 let a=i*pi/6
 orb(c,x+.63*r*cos(a),y+.63*r*sin(a),z,r*.94,r*.29,r*.43,rotation(0,0,a),stone)
 }
 add(ring,flint,x,y,z,1.7*r,1.7*r,r,0,stone)
 orb(gild,x,y,z+.1,.72*r,.72*r,.43*r,0,metal)
}
function arcade(x,y,z,r,c=keystone,depth=.32){
 for(let i=0;i<21;i++){
 let a=(i+.5)*pi/21
 mason(x+r*cos(a),y+r*sin(a),z,r*.23,r*.153,depth,i===10?flint:c,rotation(0,0,a))
 }
}
function pilaster(x,y,z,h,r=.34){
 cyl(cream,x,y+h*.5,z,r*1.86,h,r*1.86,0,stone)
 for(let i=0;i<10;i++){
 let a=i*pi/5
 cyl(keystone,x+r*.91*sin(a),y+h*.5,z+r*.91*cos(a),r*.19,h*.86,r*.19,0,stone)
 }
 for(let j of [-1,1]){
 let Y=y+h*.5+j*(h*.5-.14)
 mason(x,Y,z,r*2.95,.28,r*2.95,keystone)
 for(let i=0;i<3;i++)cyl(i===1?flint:white,x,Y-j*(.18+.11*i),z,(2.84-i*.29)*r,.13,(2.84-i*.29)*r,0,stone)
 }
}
function crest(x,y,z,w){
 for(let k of [-1,1]){
 for(let a of [0,.32])bar([x,y+w*.3+a,z],[x+w*.5*k,y+a,z],.26,keystone,cube,stone)
 for(let i=0;i<23;i++){
 let t=i*.25,b=.1+.023*t
 orb(cream,x+k*w*(.47-b*cos(t))*.62,y+w*(.096+b*sin(t)*.3),z+.1,w*.055,w*.069,.22,0,stone)
 }
 spike(x+k*w*.47,y+.3,z,.76)
 }
 relief(x,y+w*.16,z+.18,w*.123)
 spike(x,y+w*.31+.38,z,1.3)
}
function mansion(x,z){
 for(let [dx,n,front,h] of [[-22,3,0,12],[22,3,0,12],[-11,3,-1,11],[11,3,-1,11],[0,3,2,13.4]]){
 let X=x+dx,Z=z+front,w=11,d=12
 mason(X,h*.5,Z-d/2,w,h,d)
 blocked(X,Z-d/2,w,d)
 let old=roofMat;roofMat=celadon;roof(X,h+.37,Z-d/2,w+1.1,d+1,2.5,{quality:0,animals:0});roofMat=old
 for(let y of [.38,5,h])cornice(X,y,Z-d/2,w,d)
 for(let i=0;i<=n;i++){
 let u=X-w*.5+i*w/n
 if(i!==0||dx===0||abs(dx)===22)pilaster(u,5.26,Z+.38,h-5.37,.36)
 mason(u,2.57,Z+.16,.76,4.6,.7,keystone)
 if(i===n)continue
 let L=u+w/n/2
 for(let [y,H] of [[.7,2.54],[5.25,h-7.44]]){
 let Y=y+H
 mason(L,y+H/2,Z+.04,1.94,H,.12,0x1a343a)
 cyl(0x18353a,L,Y,Z+.04,1.91,.15,1.91,rotation(pi/2),metal)
 arcade(L,Y,Z+.19,1.08)
 for(let k of [-1,1])mason(L+k*1.08,y+H*.5,Z+.19,.23,H,.34,white)
 for(let j=-2;j<=2;j++)mason(L+j*.38,y+H*.5,Z+.145,.044,H,.07,brass)
 for(let j=0;j<H;j+=.6)mason(L,Y-j,Z+.14,1.94,.048,.08,cream)
 for(let j=0;j<7;j++)bar([L,Y,Z+.14],[L+.95*cos(j*pi/6),Y+.95*sin(j*pi/6),Z+.14],.053,brass)
 mason(L,y,Z+.21,2.56,.18,.48,white)
 }
 relief(L,h-.59,Z+.2,.38)
 }
 for(let i=-5;i<=5;i++)mason(X+i,h+.65,Z+.16,.42,.84,.48,white)
 mason(X,h+1.12,Z+.16,w,.18,.52,cream)
 if(dx===0)crest(X,h+1.21,Z+.15,w)
 }
}
function basin(x,z,r){
 for(let [R,y,c,m] of [[r,.17,ash,stone],[r-.43,.22,white,greenLake]]){
 mesh(new T.CylinderGeometry(R,R,y*2,80),m===stone?basic(c,{map:limestone}):m,x,y,z)
 }
 for(let i=0;i<72;i++){
 let a=i*pi/36
 mason(x+r*sin(a),.47,z+r*cos(a),r*.089,.49,.54,keystone,a)
 }
 grounds.push([x,z,r,r,.46])
}
function jet(x,y,z,X,Y,Z,rise,width=.09){
 waterFlights.push([x,y,z,X,Y,Z,rise,width,random()])
 let prev=[x,y,z]
 for(let i=1;i<=23;i++){
 let t=i/23,q=[x+t*(X-x),y+t*(Y-y)+4*rise*t*(1-t),z+t*(Z-z)]
 bar(prev,q,width*(1-.3*t),0xc7ebec,thin,metal)
 if(i>10)orb(white,q[0]+random()*.22-.11,q[1]+random()*.2,q[2]+random()*.25,width*.57,width*1.6,width*.59)
 prev=q
 }
 for(let j=0;j<22;j++)bead(j%2?white:0xaccbd0,X+random()-.5,Y+random()*.18,Z+random()-.5,.22,.11,.21)
}
function fountain(x,z){
 basin(x,z,11.7)
 for(let k of [-1,1]){
 stairs(x+k*6,z-11,3.8,.14,5,k,false,true)
 for(let j=0;j<6;j++){
 let a=k*(.4+j*.31),X=x+10.52*sin(a),Z=z-10.52*cos(a)
 mason(X,1.1,Z,1.83,1.58,1.68,cream,-a)
 relief(X-.72*sin(a),1.12,Z+.72*cos(a),.51)
 cornice(X,1.91,Z,1.72,1.64)
 orb(verdigris,X,2.78,Z,.92,1.38,.84,-a,metal)
 orb(copper,X,3.62,Z,.73,.69,.85,-a,metal)
 for(let s of [-1,1]){
 orb(copper,X+s*.25,3.96,Z,.18,.16+.1*(j%4),.2,0,metal)
 bar([X+s*.34,3.14,Z],[X+s*.46,2.41,Z+.24],.23,copper,round,metal)
 }
 jet(X,3.62,Z,x+.96*sin(a),.48,z+.45*cos(a),1.46,.108)
 }
 }
}
function cascade(x,z){
 mason(x,3.13,z,14,6.3,2)
 for(let dx of [-6,-4,-2.62,2.62,4,6]){
 let h=abs(dx)<3?8:6
 pilaster(x+dx,.33,z+1.24,h,.4)
 spike(x+dx,h+.35,z+1.2,.92)
 }
 cornice(x,6.14,z,14,2);cornice(x,8.4,z,6,2.4)
 mason(x,7.19,z,5.83,2.3,2)
 crest(x,8.71,z+1.06,6.7)
 arcade(x,5.13,z+1.24,1.94)
 relief(x,5.07,z+1.32,1.51)
 for(let i=0;i<4;i++)cyl(keystone,x,1.3+i*.9,z+2,5-i,.39,5-i,0,stone)
 basin(x,z+7,8)
 for(let i=0;i<13;i++){
 let a=pi*i/12
 jet(x,4.52,z+1.9,x+4*cos(a),.48,z+5+2*sin(a),1.47,.11)
 }
 for(let k of [-1,1]){
 let X=x+k*14
 basin(X,z+7,5)
 pilaster(X,.35,z+7,7,.49)
 for(let j=0;j<4;j++)cyl(verdigris,X,2+j*1.55,z+7,4-j,.34,4-j,0,metal)
 for(let j=0;j<12;j++){
 let a=j*pi/6
 jet(X,7,z+7,X+3.85*sin(a),.48,z+7+3.85*cos(a),5,.073)
 }
 }
 // Bronze stag
 let Z=z+11
 orb(brass,x,2.3,Z,2.15,1.17,1,0,metal)
 bar([x+.66,2.4,Z],[x+1.33,3.7,Z],.48,brass,round,metal)
 orb(gild,x+1.48,3.76,Z,.87,.5,.55,0,metal)
 for(let k of [-1,1]){
 for(let j of [-1,1])bar([x+k*.78,2.21,Z+j*.25],[x+k*.98,.5,Z+j*.34],.16,brass,round,metal)
 for(let j=0;j<4;j++)bar([x+1.4,3.92,Z],[x+1.7-j*.39,4.6+j*.14,Z+k*.56],.084,brass)
 for(let j=0;j<5;j++){
 let a=k*(.22+j*.57),X=x+7.29*sin(a),D=z+7+7.29*cos(a)
 orb(copper,X,.97,D,.6,.9,1.3,a,metal)
 orb(copper,X,1.61,D,.5,.68,.59,a,metal)
 jet(X,1.61,D,x,.5,Z,1.2)
 }
 }
}
function maze(x,z){
 function segment(x,z,w,d){
 mason(x,.91,z,w,1.72,d,0xd7c7ae)
 mason(x,1.84,z,w+.11,.22,d+.11,ash)
 blocked(x,z,w,d)
 }
 for(let j=0;j<6;j++){
 let w=29-j*3.85
 let opening=[0,-1,2,1,0,-1][j]
 for(let k of [-1,1]){
 if(opening===(k===1?0:2)){
 for(let i of [-1,1])segment(x+i*(w+1.8)/2,z+k*w,w-1.8,.56)
 }else segment(x,z+k*w,w*2+.51,.56)
 if(opening===k){
 for(let i of [-1,1])segment(x+k*w,z+i*(w+1.8)/2,.56,w-1.8)
 }else segment(x+k*w,z,.56,w*2+.51)
 }
 if(j<5){
 segment(x+(w-2)*(opening===1?-1:1),z-4,3.88,.56)
 segment(x-4,z+(w-2)*(opening===2?1:-1),.56,3.88)
 }
 }
 for(let i=0;i<8;i++){
 let a=(i+.5)*pi/4
 pilaster(x+4*sin(a),.12,z+4*cos(a),5.4,.32)
 }
 for(let j=0;j<20;j++){
 let a=j*pi/40
 cyl(white,x,5.5+3.4*sin(a),z,9.56*cos(a),.33,9.56*cos(a),0,stone)
 }
 spike(x,9,z,1.14)
}
builders[2]=()=>{
 panorama(true,.75)
 isle(0,-24,274,140,.04,85,false)
 paving(0,0,357,113,.096,granite,0xbcb6a6)
 for(let x of [0,118,-121]){
 for(let k of [-1,1]){
 for(let j=0;j<10;j++){
 let z=j*9-45,X=x+k*39
 grove(X,z,9+random()*7,.08,j%4===0)
 box(0x435325,X,1.02,z,3.7,2,9.2,0,lichen)
 }
 }
 for(let j=0;j<23;j++)grove(x-52+j*4.68,-52,12+random()*8)
 }
 mansion(0,-8)
 foundation(0,-5.35,12,6,.07,5.07)
 fountain(0,6.45)
 mansion(118,-23);cascade(118,-8)
 for(let k of [-1,1])row(118+k*34,-15,44,8,5.32,true)
 maze(-121,0)
 isle(-5,150,92,69,.12,27)
 paving(-5,153,85,74,.16)
 estate(-5,135,42,17,'含经堂',.18,roofMat)
 for(let k of [-1,1]){
 covered(-5+k*33,152,62,true)
 weeping(-5+k*36,181,9)
 }
 span(-5,77,-5,111,6,2.2,3)
}
function stupa(x,y,z){
 foundation(x,z,12,12,y,3)
 const pts=[[6,3],[6,4],[5,4.25],[5.4,5],[4.5,6],[4.5,7],[5.1,7.7],[5.2,8.1],[4.81,8.32],[4.91,9.1],[5.62,10.6],[5.95,12],[5.91,13.6],[5.54,15],[4.76,16.63],[3.55,17.9],[2.68,18.4],[2.63,19],[3,19.5],[3,20],[2.54,20.25],[1.1,29],[0,29]]
 mesh(new T.LatheGeometry(pts.map(p=>new T.Vector2(...p)),48),plaster,x,y,z)
 for(let i=0;i<13;i++){
 let w=5.28-i*.228
 cyl(white,x,y+20.42+i*.67,z,w,.28,w,0,stone)
 }
 cyl(verdigris,x,y+29.66,z,6,.72,6,0,metal)
 for(let i=0;i<5;i++)cyl(gild,x,y+30+i*.4,z,6-i,.42,6-i,0,metal)
 spike(x,y+32,z,1.7)
 mason(x,y+12,z+6,2.54,4.23,.5,white)
 box(red2,x,y+12,z+6.3,1.9,3.58,.19)
 relief(x,y+12,z+6.55,.87,gild)
}
builders[5]=()=>{
 panorama(true,.53)
 isle(-119,-48,82,82,.13,33)
 hill(-119,-48,71,77,34,118)
 stupa(-119,34,-48)
 for(let [z,h] of [[-24,30],[-6,21],[10,11],[24,3]]){
 foundation(-119,z,18,12,0,h)
 row(-119,z,16,9,5.9,false,h)
 }
 span(-119,29,-119,83,8,2.74,5)
 isle(-118,148,143,77,.18,31)
 isle(-133,-231,169,40,.1,26)
 for(let i=-2;i<=2;i++){
 let x=-142+i*26,z=-187+cos(i*pi)*4
 foundation(x,z,12,12,-1,1.65)
 rotunda(x,z,.65,i?4.46:5.5,i?1:2,i?4:8,i?jadeRoof:roofMat)
 if(i<2)span(x+6,z,x+20,z-cos(i*pi)*8,2.64,1.31)
 }
 boat(-103,-164,.47);boat(-84,21,-.81)
 isle(135,-12,183,132,.13,46)
 hill(167,-14,125,53,40,110)
 for(let i=-2;i<=2;i++){
 let x=167+i*43,h=[40,35,22][abs(i)]
 foundation(x,-14,16,16,0,h)
 rotunda(x,-14,h,i?4.73:7.9,2,i?8:4,i?celadon:roofMat)
 }
 foundation(167,222,227,239,-1,1.25)
 for(let i=-1;i<=1;i++)for(let j=0;j<6;j++){
 let x=167+i*71,z=124+j*37
 if(i===0){row(x,z,j===4?44:31,15,9.44);continue}
 for(let s of [-1,1])row(x+s*17,z,27,10,5.93)
 }
 for(let k of [-1,1])row(167+k*108,221,214,8,5,true)
}
function circleAltar(z,r,n,h){
 for(let j=0;j<n;j++){
 let y=j*h,R=r-j*4.34
 mesh(new T.CylinderGeometry(R,R,h,96),stone,0,y+h*.5,z)
 grounds.push([0,z,R,R,y+h])
 for(let i=0;i<96;i++){
 let a=i*pi/48,b=a+pi/48,s=sin(a),c=cos(a)
 mason(R*s,y+h-.09,z+R*c,R*.067,.22,.48,white,a)
 if(R*min(abs(s),abs(c))>2.64&&R*min(abs(sin(b)),abs(cos(b)))>2.64)rail(R*s,z+R*c,R*sin(b),z+R*cos(b),y+h)
 if(n===3)bar([s*.92,y+h+.01,z+c*.92],[R*s,y+h+.01,z+R*c],.021,ash)
 }
 for(let k of [-1,1]){
 stairs(0,z+R*k,5.4,y,h,k,true)
 stairs(k*R,z,5.4,y,h,k,true,true)
 }
 }
}
function prayer(z,base,r,levels,title){
 let y=base
 for(let i=0;i<levels;i++){
 let R=r-i*1.87,H=i?3.36:7.22,n=i?24:28
 for(let j=0;j<n;j++){
 let a=(j+.5)*2*pi/n,q=a+pi/n,w=2*R*sin(pi/n),l=R*cos(pi/n)
 column(R*sin(a),y,z+R*cos(a),H-.4,.54)
 face(white,l*sin(q),y+H-1,z+l*cos(q),w,.99,q,beam)
 if(i||j!==n-1)face(white,l*sin(q),y+(H-1.48)/2,z+l*cos(q),w,H-1.45,q,panelMat)
 if(!i)column((R-2)*sin(a),y,z+(R-2)*cos(a),H,.47)
 }
 let top=i===levels-1
 roundRoof(0,y+H,z,R+3.03,top?9.2:3.73,96,indigo,top?0:R-2.1)
 if(i===0)plaque(0,y+H-2.02,z+R+.3,title,3.7)
 y+=H+3.68
 }
}
builders[6]=()=>{
 panorama(false,.28)
 paving(0,-134,227,190,.03)
 paving(0,37,151,131,.04)
 paving(0,151,185,98,.05)
 paving(0,-10,25,126,.09)
 circleAltar(-134,37,3,1.96)
 prayer(-134,5.88,13.45,3,'祈年殿')
 circleAltar(40,15,1,1.76);prayer(40,1.76,7.54,1,'皇穹宇')
 circleAltar(147,35,3,1.65)
 for(let k of [-1,1]){
 row(83*k,-134,107,13,7,true)
 row(32*k,49,32,8,5,true)
 wall(105*k,-134,188,true)
 for(let i=0;i<94;i++)grove(k*(94+random()*61),-241+random()*491,6+random()*10)
 }
 for(let i=0;i<128;i++){
 let a=i*pi/64
 if(abs(sin(a))<.14)continue
 let X=53*sin(a),Z=42+53*cos(a)
 box(red2,X,1.73,Z,2.66,3.46,1,a,plaster)
 box(brass,X,3.52,Z,2.76,.38,1.52,a,roofMat)
 }
 for(let z of [103,192])for(let k of [-1,1]){
 for(let i=0;i<3;i++){
 let x=k*(3+5*i)
 pilaster(x,0,z,5.1,.48);spike(x,5.19,z,.79)
 }
 for(let i=0;i<2;i++)mason(k*(5.5+5*i),4.22,z,5,.74,.68)
 }
}
function pagoda(x,z,h,r){
 for(let i=0;i<7;i++){
 let R=r*(1-.064*i)
 for(let j=0;j<8;j++){
 let a=j*pi/4
 mason(x+R*sin(a),h+R*.42,z+R*cos(a),R*.84,R*.87,.56,cream,a)
 box(0x362218,x+(R+.31)*sin(a),h+.39*R,z+(R+.31)*cos(a),R*.32,R*.57,.16,a)
 }
 roundRoof(x,h+.88*R,z,R*1.54,R*.66,8,celadon,i===6?0:R*.9)
 h+=R*1.48
 }
 spike(x,h,z,1.73)
}
builders[7]=()=>{
 panorama(true,1.35)
 isle(-170,-92,146,137,.19,65)
 hill(-170,-152,157,66,54,157)
 hill(-64,-143,88,63,46,72)
 pagoda(-170,-152,54,4.41)
 for(let i=0;i<2;i++){
 let h=i?19:10,z=-75-i*17,w=i?40:66
 box(i?red2:white,-170,h*.5,z,w,h,19,0,plaster)
 blocked(-170,z,w,19)
 cornice(-170,h,z,w,19)
 for(let j=-5;j<=5;j++)for(let y=h-2.6;y>0;y-=3.26){
 let x=-170+j*w/12
 box(coal,x,y,z+9.6,1.27,1.86,.31)
 mason(x,y+1,z+9.66,1.81,.21,.55,brass)
 }
 if(i)row(-170,z,26,12,5.9,false,h)
 else{
 for(let k of [-1,1])row(-170+k*24,z,12,10,4.2,false,h)
 stairs(-170,z+9.5,6,.2,9.8)
 box(red3,-170,3.5,z+9.72,5.5,7,.41)
 }
 }
 for(let k of [-1,1])row(-170+k*47,-62,34,11,7,true)
 isle(65,-62,87,74,.12,39)
 hill(65,-62,74,64,29,101)
 pagoda(65,-62,29,5.22)
 rotunda(35,-9,.55,5,2,8,gray)
 boat(94,11,.81);weeping(26,-14,11)
 isle(186,146,74,36,.12,23)
 waterHall(186,162,'畅春园')
 for(let k of [-1,1]){
 weeping(186+20*k,171,11)
 lotuses(186+k*17,183,10,105)
 covered(186+k*31,162,34)
 }
 isle(186,250,96,39,.06,25)
 for(let j=0;j<6;j++)isle(15-j*38,173,29,36,.06,12,false)
}

// A compressed bird's-eye reconstruction of the capital and northwest gardens.
// Local diorama positions double as the projected navigation anchors.
const sites=[[206,109,21],[-92,-190,16],[105,-174,16],[-66,-45,12],[-250,-56,29],[122,40,28],[260,279,22],[-385,-157,36]]
builders[8]=()=>{
 const ebony=0x432215,sand=0xc6ae7f,leaf=0x9db380
 box(0x27221c,0,-48,0,10500,9,10500,0,wood)
 for(let [w,d,y,c] of [[1050,787,-29,ebony],[1047,784,-24,brass],[1041,778,-16,ebony],[1035,772,-9,brass],[1031,768,-6,0x826741]]){
 box(c,0,y,0,w,11,d,0,wood)
 }
 box(0xfff3cb,0,-1.25,0,1024,2.5,760,0,turf)
 const pool=(x,z,w,d,y=.36)=>cyl(white,x,y/2,z,w,y,d,0,waterBlue)
 const park=(x,z,w,d,y=.51)=>cyl(white,x,y/2,z,w,y,d,0,turf)
 const strip=(x,z,X,Z,w,y,c,m=plain)=>box(c,(x+X)/2,y/2,(z+Z)/2,Math.hypot(X-x,Z-z)+w*.48,y,w,Math.atan2(z-Z,X-x),m)
 const trail=(pts,w=4,y=.21,c=sand,m=stone)=>pts.slice(1).forEach(([x,z],i)=>strip(...pts[i],x,z,w,y,c,m))
 const canal=(points,w)=>trail(points,w,.39,white,greenLake)
 function hedge(x,z,h=5,y=0){
 cyl(bark,x,y+.27*h,z,.63,h*.54,.63)
 add(rockGeo,any([leaf,0xebffdd,0xe8c889,0xa5c197]),x,y+h*.66,z,h*.78,h*.98,h*.81,random()*pi,random()<.085?springTrees:summerTrees)
 }
 function peak(x,z,w,d,h,trees=15){
 add(rockGeo,0xb7bc8f,x,.03,z,w,h*2,d,0,turf)
 for(let i=0;i<trees;i++){
 let a=i*2.4,t=.6+random()*.36
 hedge(x+cos(a)*t*w*.47,z+sin(a)*t*d*.47,4+random()*6,h*Math.sqrt(1-t*t)*.92)
 }
 }
 function house(x,z,w=18,y=.7,m=roofMat,side=false){
 let d=w*.54,H=w*.31,r=side?pi/2:0
 box(cream,x,y+.62,z,w+1,1.23,d+1,r,stone)
 box(m===gray?0x987965:red2,x,y+H*.49+.83,z,w,H,d,r,wood)
 add(lowRoof(w*1.23,d*1.34,H*.86),white,x,y+H+.81,z,1,1,1,r,m)
 box(m===gray?coal:brass,x,y+H*1.86+.9,z,w*.56,.63,.84,r)
 }
 const yard=(x,z,w,d)=>box(0xdcc49b,x,.34,z,w,.73,d,0,stone)
 function compound(x,z,w,m=roofMat){
 yard(x,z,w,w*.86)
 house(x,z-w*.26,w*.59,.75,m)
 for(let k of [-1,1]){
 house(x+k*w*.36,z,w*.38,.75,m,true)
 hedge(x+k*w*.22,z+w*.25,5,.7)
 }
 house(x,z+w*.35,w*.32,.76,m)
 }
 function rampart(x,z,w,d,h){
 for(let k of [-1,1]){
 box(0x8e6751,x,h*.5,z+k*d*.5,w+2,h,3,0,stone)
 box(0x8e6751,x+k*w*.5,h*.5,z,3,h,d+2,0,stone)
 box(cream,x,h,z+k*d*.5,w+2,.41,3.3,0,stone)
 box(cream,x+k*w*.5,h,z,3.3,.41,d+2,0,stone)
 for(let j of [-1,1])house(x+k*w*.5,z+j*d*.5,11,h)
 }
 }
 const points=[],uv=[],index=[]
 for(let i=0;i<=156;i++)for(let j=0;j<=114;j++){
 let x=(i/156-.5)*1019,z=(j/114-.5)*755,n=points.length/3
 let slope=sin(x*.054+cos(z*.031))*sin(z*.071+x*.025)*.19+sin(x*.077-z*.088)*.09+random()*.1+.54
 let ridge=max(0,1-abs(z+322+sin(x*.064)*15)/67,1-abs(x+463+16*sin(z*.058))/67)
 let h=max(-.8,ridge*slope*(x>0?44:93)-1)
 if(i===0||j===0||i===156||j===114)h=0
 points.push(x,h,z);uv.push(i*.05,j*.05)
 if(i*j)index.push(n-116,n-115,n,n-116,n,n-1)
 if(h>1&&random()<.38)hedge(x,z,4+random()*6,h-1)
 }
 mesh(geometry(points,uv,index),turf)
 for(let j=0;j<445;j++){
 let x=-433+random()*906,z=random()*602-267
 if(x> -45&&x<420&&z> -41)continue
 if(x<190&&z<52)continue
 let w=14+random()*24,d=9+random()*24
 box(any([0xabba71,0xb9ad6f,0xb0b269,0x97a363]),x,.045,z,w,.14,d,0,plaster)
 if(j%9===0)house(x,z,9,.08,gray)
 for(let i=0;i<5;i++)hedge(x+i*3,z+d*.51,3+random()*4)
 }
 // Roads to the western gates and the canal from the Kunming Lake watershed
 trail([[-394,-116],[-245,-32],[-126,-9],[-58,-14],[22,-3],[135,-8],[205,-46],[298,-234]],6)
 trail([[-88,-143],[-142,-69],[-147,51],[-53,119],[12,119]],6)
 trail([[-400,245],[-223,202],[-105,170],[13,170]],6)
 canal([[-434,-122],[-348,-73],[-256,-50],[-209,-9],[-187,56],[-109,112],[-55,160],[125,162],[228,230],[435,245],[508,319]],10)
 canal([[-106,-166],[-30,-126],[106,-99],[220,-111],[261,-55],[325,-23],[412,75],[501,109]],8)
 // City walls, street grid and hutong roofs
 const city=0xc4a878
 box(city,202,.21,107,382,.3,234,0,plaster)
 box(city,202,.21,282,432,.3,110,0,plaster)
 rampart(202,107,382,234,6)
 rampart(202,282,432,110,5)
 for(let x of [11,393]){
 for(let z of [56,170])house(x,z,17,6,gray,true)
 }
 for(let x of [76,206,332]){house(x,224,21,6,gray);house(x,337,17,5,gray)}
 for(let x of [118,278])house(x,-10,17,6,gray)
 for(let i=0;i<26;i++){
 let x=-3+i*16
 for(let j=0;j<29;j++){
 let z=1+j*11.35
 if(z<226&&(x<23||x>385)||abs(z-224)<11||abs(x-206)<12)continue
 if(z<221&&x>86&&x<295||z>232&&x>212&&x<324)continue
 if(j%6===0||i%5===0){
 if(j%2)hedge(x,z,3.84)
 continue
 }
 house(x,z,9+random()*3,.36,gray)
 if(random()<.35)hedge(x+5.6,z+3,3+random()*2)
 }
 }
 strip(206,-10,206,335,9,.52,cream,stone)
 rampart(192,110,196,163,3)
 // Taiye lakes, Jingshan and palace city
 for(let [x,z,w,d] of [[129,66,39,58],[126,105,49,66],[128,158,54,54],[157,19,78,21]])pool(x,z,w,d,.92)
 peak(121,63,27,29,10,7);house(121,73,9,5)
 orb(white,121,15,61,6.1,9,6.1,0,plaster)
 cyl(white,121,21,61,1.88,8,1.88);spike(121,25,61,1.9)
 peak(206,37,68,22,13,12)
 for(let i=-2;i<=2;i++)house(206+13*i,37,8.6,13-abs(i)*2)
 box(white,206,.37,116,88,.86,132,0,greenLake)
 box(0xcba77f,206,.53,116,78,1,122,0,stone)
 rampart(206,116,78,122,3.16)
 for(let i=0;i<8;i++){
 let z=65+i*14
 for(let k of [-1,1]){house(206+k*28,z,12,1.05);hedge(206+k*18,z,4,1.1)}
 }
 for(let [z,w,y] of [[57,12,3],[74,15,1],[88,17,1],[108,15,2],[120,11,2],[132,24,2],[153,18,1],[177,24,3],[192,26,3],[205,13,.5]]){
 house(206,z,w,y)
 }
 for(let k of [-1,1])for(let i=0;i<3;i++)compound(k<0?64:323,39+62*i,34)
 // Temple of Heaven
 for(let i=0;i<90;i++){
 let a=i*2.4,r=28+random()*14
 hedge(265+r*cos(a),280+r*sin(a),3+random()*3)
 }
 for(let j=0;j<3;j++)cyl(white,264,1+j,265,28-3*j,1.3,28-3*j,0,stone)
 for(let i=0;i<3;i++){
 cyl(red2,264,5+i*5,265,16-i*2,5,16-i*2)
 roundRoof(264,7+i*5,265,11-i,5,32,indigo,i===2?0:6)
 }
 cyl(white,264,1.3,303,21,2,21,0,stone)
 // Western Hills and the summer palaces
 for(let i=0;i<7;i++)peak(-364+i*12,-184+i*12,68,63,14+random()*16)
 compound(-384,-130,41)
 for(let i=0;i<6;i++)house(-320,-115,14-i,23+i*4,celadon)
 pool(-247,-27,139,152);peak(-253,-102,137,58,19,24)
 house(-254,-80,29,7)
 for(let i=0;i<3;i++)house(-253,-98,21-3*i,19+i*8)
 park(-269,11,28,24);house(-269,11,13)
 strip(-257,11,-169,11,3,1.5,white,stone)
 for(let i=0;i<17;i++)box(white,-257+i*5.45,2.1,12.6,.74,2.3,.74)
 // Fuhai, islands and garden courts
 for(let [x,z,w,d] of [[-84,-176,192,124],[-50,-43,134,91],[98,-163,135,112]])pool(x,z,w,d)
 for(let [x,z] of [[-84,-177],[-52,-169],[-122,-177],[-39,-55],[-82,-31],[-18,-198],[79,-165],[117,-131]]){
 park(x,z,26,22)
 house(x,z,14,.64,celadon);hedge(x+8,z+4,5)
 }
 strip(-130,-177,-48,-169,2.72,1,cream,stone)
 for(let [x,z,w] of [[-182,-167,36],[-172,-125,37],[-145,-96,36],[-91,-236,49],[-100,-114,31],[-34,-236,27],[19,-121,38],[58,-96,38],[-119,-45,33],[-24,-4,27]])compound(x,z,w,x< -150?gray:roofMat)
 for(let x of [63,113,158]){
 box(white,x,6,-205,36,12,13,0,stone)
 for(let i=-3;i<=3;i++){
 box(navy,x+4*i,7,-198,2,7,1)
 cyl(cream,x+4*i+2,6,-197,.87,12,.87)
 }
 add(lowRoof(38,16,5),white,x,12,-205,1,1,1,0,celadon)
 pool(x,-188,18,10)
 }
 for(let j=0;j<1160;j++){
 let x=random()*678-418,z=random()*278-276
 if(x>12&&z> -45||x< -312&&z< -85)continue
 if([[-84,-176,119,69],[-50,-43,81,62],[98,-163,93,68],[-247,-27,76,89]].some(([a,b,w,h])=>((x-a)/w)**2+((z-b)/h)**2<1))continue
 hedge(x,z,3+random()*6)
 }
}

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

// Each stop holds a camera and a local orbit target.
const stops=[
 ['午门','宫城正南',0,5.35,486,0,.099,0,374,'午门是紫禁城的正门。两翼向南伸出，围合成阙形广场。门楼两侧设有钟鼓，清廷在这里举行颁朔等典礼。'],
 ['内金水桥','外朝 · 金水河',-11,4.9,338,-.095,.042,0,307,'午门之内，内金水河弯成弓形。五座石桥并列跨过河道，中桥正对太和门与午门的中央门洞。'],
 ['太和门','外朝 · 正门',0,3.7,273,0,.106,0,209,'越过金水桥，循御路北行，即到太和门。门前一对铜狮分踞东西。清初皇帝曾在这里御门听政。'],
 ['太和殿','外朝 · 前三殿',0,8.8,102,0,.088,0,0,'太和殿面阔十一间，进深五间，重檐庑殿顶，连同三层汉白玉台基通高约 35 米。登极、皇帝大婚、元旦与万寿节等大典在这里举行。檐角十兽和月台十八座铜鼎，是辨认这座大殿的线索。'],
 ['金銮宝座','太和殿 · 明间',0,10.38,16.64,0,.096,0,0,'明间中央是髹金宝座，殿上悬「建极绥猷」匾。仰视可见彩绘天花和藻井。此处的宝座、屏风、金柱及器物为参考文献所作的简化表现。'],
 ['中和殿','外朝 · 前三殿',-5,10.18,-28,-.13,.196,0,-65,'中和殿平面方正，四面出廊，屋顶中央收于鎏金宝顶。皇帝赴太和殿举行大典之前在这里稍事休息，接受执事官员行礼。'],
 ['保和殿','外朝 · 前三殿',6,10.45,-81,.13,.226,0,-121,'保和殿在三大殿最北端，采用重檐歇山顶。清代在此举行宴会。乾隆五十四年起，殿试也在这里举行。'],
 ['乾清门','内廷 · 正门',0,2.65,-169,0,.085,0,-216,'从保和殿后下台阶，过横街便进入内廷。清代皇帝在乾清门御门听政。门外广场东西两端通往景运门与隆宗门。'],
 ['乾清宫','内廷 · 后三宫',0,4.2,-250,0,.127,0,-310,'乾清宫是内廷正殿。雍正以后，皇帝日常寝居转到养心殿，乾清宫仍用于接见、宴飨等活动。殿内「正大光明」匾与秘密建储制度相关。'],
 ['交泰殿','内廷 · 后三宫',0,4.7,-325,0,.178,0,-354,'交泰殿位于乾清宫与坤宁宫之间，形制近似中和殿。乾隆十三年厘定的二十五宝，收藏在这里。'],
 ['坤宁宫','内廷 · 后三宫',-5,4.74,-364,-.18,.235,0,-389,'坤宁宫在清初按满族习俗改建，西部用于祭祀，东暖阁用作帝后大婚洞房。此处主要展示外观，祭祀空间未按实物复原。'],
 ['御花园','内廷 · 苑囿',-6,2.6,-424,-.16,.066,0,-464,'御花园以钦安殿为中心，亭榭、古柏、花木和山石环绕其间。顺着东西向园路可以寻访千秋亭和万春亭。这里最容易看出四季变化。'],
 ['神武门','宫城正北',0,3.2,-524,0,.333,0,-558,'神武门是紫禁城的北门。它原称玄武门，清代避康熙帝名讳而改名。出门隔护城河可望见景山。'],
 ['西北角楼','宫城 · 筒子河',-446,2.9,-617,-2.21,.087,-366,-557,'宫城四隅各有一座角楼。多重屋檐和交错的屋脊形成复杂轮廓。模型以交叉屋顶表达大体形态，木构细节有所简化。'],
 ['养心殿','内廷 · 西路',-99,2.66,-234,0,.129,-99,-264,'自雍正朝起，养心殿成为皇帝日常居住和理政之处。北面的后殿用于寝居，前殿明间设御座。走进殿门向西，可寻访乾隆的书斋。'],
 ['三希堂','养心殿 · 西暖阁',-109.75,2.87,-261.05,0,.038,-109.75,-264,'乾隆在养心殿西暖阁内辟出三希堂，因珍藏王羲之《快雪时晴帖》、王献之《中秋帖》和王珣《伯远帖》而得名。案上展开的是《伯远帖》局部，下方可从右向左观赏全卷。室内陈设为意象展示。'],
 ['九龙壁','宁寿宫区 · 皇极门',284,2.1,-259,pi,.003,284,-235,'乾隆三十七年（1772 年）改建宁寿宫时营建的琉璃影壁，坐南面北，与皇极门隔路相对。沿壁细看九条彩龙。<br><small>影壁全景纹理由 Netopyr-e 摄影，取自 <a href="https://commons.wikimedia.org/wiki/File:Beijing_Forbidden_city_glazed-tile_nine_dragons_screen(small)(2008-08).jpg" target="_blank" rel="noopener">Wikimedia Commons</a>。纹理经 UV 选区与校直，改编沿用 <a href="https://creativecommons.org/licenses/by-sa/3.0/" target="_blank" rel="noopener">CC BY-SA 3.0</a>。</small>'],
 ['皇极殿','宁寿宫区 · 外朝',284,3.06,-288,0,.127,284,-327,'皇极殿为宁寿宫区的正殿。乾隆时重修这一组宫殿，为将来归政后的生活作准备。嘉庆元年，太上皇乾隆在此举行千叟宴。']

]
stops.push(...added.map(v=>v.slice(1)))
const icon=(s)=>'<svg viewBox="0 0 24 24" aria-hidden="true">'+s+'</svg>',path=d=>icon('<path d="'+d+'"/>')
const dialog=document.querySelector('dialog'),panel=$('panel')
$('map').innerHTML=path('M2 5L8 2L16 5L22 2V19L16 22L8 19L2 22ZM8 2V19M16 5V22')+'京畿总览'
$('help').innerHTML=icon('<circle cx="12" cy="12" r="9.5"/><path d="M9 9a3 3 0 1 1 4.6 2.5Q12 12.5 12 14M12 17v.3"/>')
$('full').innerHTML=path('M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15')
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
$('full').hidden=!document.fullscreenEnabled
$('clean').innerHTML=icon('<path d="M2 12Q12-2 22 12Q12 26 2 12ZM4 3L20 21"/><circle cx="12" cy="12" r="3"/>')
$('restore').innerHTML=icon('<path d="M2 12Q12-2 22 12Q12 26 2 12Z"/><circle cx="12" cy="12" r="3"/>')
$('clean').onclick=$('restore').onclick=()=>{$('ui').hidden=!$('ui').hidden;$('restore').hidden=!$('ui').hidden}
$('flags').innerHTML=path('M5 22V3M5 4C10 0 14 8 20 4V15C14 19 10 11 5 15')
$('flags').onclick=()=>{
 procession.visible=!procession.visible;dirty=true;renderer.shadowMap.needsUpdate=true
 $('flags').setAttribute('aria-pressed',procession.visible)
 $('flags').title=procession.visible?'收起太和殿仪仗旗 · F':'展开太和殿仪仗旗 · F'
}
$('prev').innerHTML=path('M15 4L7 12L15 20')
$('next').innerHTML=path('M9 4L17 12L9 20')
$('close').onclick=()=>dialog.close()
dialog.onclick=e=>{if(e.target!==dialog)return;let r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}
let spot=3,walk=false,zoom=1,yaw=0,pitch=.088,focus=vec(),radius=155,drag=null,human
const coarse=matchMedia('(pointer:coarse)').matches
const keys=new Set()
function labels(){
 let [name,part]=stops[spot]
 $('flags').hidden=area!==0
 $('sites').hidden=area!==8
 $('brand').querySelector('small').textContent=regions[zoneOf(spot)][0]+'　·　咸丰九年'
 $('place').innerHTML='<small>'+(air?(radius>880?'全城 · 鸟瞰':'俯瞰 · '+name):part)+'</small><span>'+(air?regions[zoneOf(spot)][0]:name)+'</span>'
 $('mode').innerHTML=air?path('M13 5a1.5 1.5 0 1 0 0-3a1.5 1.5 0 1 0 0 3M5 13L7 9L12 7L16 12L20 13M12 8L10 14L15 17L16 22M10 14L8 19L4 22')+'地面漫游':path('M2 9L12 3L22 9L12 15ZM3 13L12 19L21 13M4 17L12 22L20 17')+'鸟瞰视角'
 $('mode').title=air?'地面漫游':'鸟瞰视角'
 $('stick').classList.toggle('walk',!air)
 $('hint').textContent=air?(coarse?'拖动旋转　·　双指缩放　·　摇杆平移':'拖动旋转　 ·　 滚轮缩放　 ·　 WASD 平移　 ·　 G 全景'):(coarse?'摇杆移动　·　滑动环顾　·　双指缩放':'WASD 移动　 ·　 拖动环顾　 ·　 滚轮缩放　 ·　 点击景名了解掌故')
 if(area===8){
 $('brand').querySelector('small').textContent='京畿　·　咸丰九年'
 $('place').innerHTML='<small>方位示意 · 非等比例</small><span>京畿沙盘</span>'
 $('mode').innerHTML=path('M13 4L5 12L13 20M5 12H21')+'返回原景'
 $('mode').title='返回原景'
 $('hint').textContent=coarse?'点地名入景　·　双指缩放　·　拖动旋转':'点地名入景　 ·　 拖动旋转　 ·　 滚轮缩放　 ·　 WASD 平移　 ·　 G 复位'
 }
}
function visit(i){
 spot=(i+stops.length)%stops.length;useRegion(zoneOf(spot));shadowKey="";sunUpdate()
 let [,,x,y,z,a,b,X,Z]=stops[spot]
 cam.position.set(x,y,z);yaw=a;pitch=b;air=false;zoom=1;walk=false;dirty=true
 focus.set(X,0,Z);labels()
}
function overhead(all=false){
 if(area===8){whole();return}
 if(!air)human=[cam.position.clone(),yaw,pitch,zoom]
 air=true;zoom=1;pitch=all?-1.395:-.63;yaw=all?-.055:-.49
 radius=all?max(1620,min(1800,825/cam.aspect)):spot===13?123:spot>=8?125:240
 const district=regions[area]
 if(area)radius=all?district[6]*max(1,min(1.45,1/cam.aspect)):[120,260,148,115,280,225,200,235][area]
 focus.set(all?district[4]:stops[spot][7],0,all?district[5]:stops[spot][8])
 dirty=true;labels();$('stick').classList.add('walk')
}
$('mode').onclick=()=>{
 if(area===8){visit(spot);return}
 if(!air)overhead()
 else{air=false;cam.position.copy(human[0]);[,yaw,pitch,zoom]=human;labels();dirty=true}
}
$('prev').onclick=()=>visit(spot-1);$('next').onclick=()=>visit(spot+1)
function show(html,kind=""){
 keys.clear();dialog.className=kind;panel.innerHTML=html
 if(!dialog.open)dialog.showModal()
 dialog.scrollTop=0
}
$('help').onclick=()=>{
 show('<h2>游览指南</h2><p>咸丰九年（1859），圆明三园尚未遭到次年的劫掠与焚毁。点「京畿总览」选择宫苑，再点景名移步。园林水面可以自由泛舟。按 M 打开总览。按 B 展开京畿立体沙盘，点地名进入各区，按 G 复位。</p><p>在正大光明殿、海晏堂和大水法，点击景名，可对照清代画作。</p><p>拖动环顾，滚轮或双指缩放。用 WASD、方向键或摇杆移动，按住 Shift 加速。点击下方景名可读掌故，三希堂和九龙壁另有可拖动的长卷。点击景名两侧箭头换景。</p><p>V 切换鸟瞰，G 俯瞰本区，H 隐藏界面。按 1 至 4 轮转四季，T 切换晨光、正午与暮色，F 收放太和殿前的仪仗旗。</p><p class="caption">以咸丰九年为时代背景，结合清代图绘、故宫博物院资料及部分后世重建形制创作。各区独立建模，距离、方向和地形有所调整。建筑、仪仗、喷泉等取盛时意象，不代表该年每处建筑的实况。天空与石材素材来自 Poly Haven（CC0）。</p><button class="action" id="ceremony"></button>')
 const c=$('ceremony');c.hidden=area!==0
 const update=()=>c.textContent=procession.visible?'收起太和殿仪仗旗':'展开太和殿仪仗旗'
 update();c.onclick=()=>{$('flags').click();update()}
}
$('place').onclick=()=>{
 if(area===8){atlas();return}
 let [n,a,,,,,,,,story]=stops[spot]
 show('<h2>'+n+'</h2><div class="caption">'+a+'　／　咸丰九年</div><p>'+story+'</p><button class="action" id="returnHere">回到此景</button>')
 if(galleries[spot])openPrint(spot)
 if(spot===15||spot===16){
 const img=spot===15?scrollPhoto:wallPhoto
 const title=spot===15?'东晋王珣《伯远帖》卷':'九龙壁全景'
 const note=spot===15?'<a href="https://commons.wikimedia.org/wiki/File:The_Calligraphy_Model_Boyuan_by_Wang_Xun.jpg" target="_blank" rel="noopener">公版影像</a>　':''
 const reel=document.createElement('div');reel.className='reel'
 img.alt=title;img.draggable=false;reel.append(img)
 $('returnHere').before(reel)
 reel.insertAdjacentHTML('beforebegin','<p class="caption">'+title+'　'+note+'左右拖动细看</p>')
 reel.scrollLeft=(reel.scrollWidth-reel.clientWidth)*(spot===15?1:.5)
 reel.onpointerdown=e=>{if(e.pointerType!=='touch')reel.setPointerCapture(e.pointerId)}
 reel.onpointermove=e=>{if(reel.hasPointerCapture(e.pointerId)&&e.pointerType!=='touch')reel.scrollLeft-=e.movementX}
 }
 $('returnHere').onclick=()=>{dialog.close();visit(spot)}
}
const solarIcons=[
 path('M2 18H22M5 21H19M6 15a6 6 0 1 1 12 0M12 6V2M3 14H1M23 14H21M4 6L6 8M20 6L18 8'),
 icon('<circle cx="12" cy="12" r="5"/><path d="M12 1V4M12 20V23M4 4L6 6M18 18L20 20M1 12H4M20 12H23M4 20L6 18M18 6L20 4"/>'),
 path('M2 18H22M5 21H19M6 15a6 6 0 1 1 12 0M12 2V7M9 4L12 7L15 4M3 14H1M23 14H21')
]
function light(){
 sunUpdate();shadowKey=''
 $('sunlight').innerHTML=solarIcons[time]
 $('sunlight').title=['晨光 · 点击切换正午','正午 · 点击切换暮色','暮色 · 点击切换晨光'][time]
}
$('sunlight').onclick=()=>{time=(time+1)%3;light()}
function change(i){
 season=i
 document.querySelectorAll('#seasons button').forEach((b,j)=>{b.classList.toggle('active',i===j);b.setAttribute('aria-pressed',i===j)})
 foliage.color.set([0xffbdc4,0x689533,0xd57619,0xecf6ff][i])
 evergreen.color.set([0x4e7635,0x365831,0x3b582c,0xacbac1][i])
 turf.color.set([0x94a562,0x597339,0x9b7636,0xeaf3fc][i])
 light()
}
;[...'春夏秋冬'].forEach((v,i)=>{
 let b=document.createElement('button');b.textContent=v;b.title=['春 · 杏花','夏 · 浓荫','秋 · 金叶','冬 · 初雪'][i];b.onclick=()=>change(i)
 $('seasons').append(b)
})
window.onkeydown=e=>{
 if(dialog.open||e.repeat)return
 keys.add(e.code)
 if(e.code==='KeyB')whole()
 if(e.code==='KeyM')$('map').click()
 if(e.code==='KeyG')overhead(true)
 if(e.code==='KeyF')$('flags').click()
 if(e.code==='KeyT')$('sunlight').click()
 if(e.code==='KeyH')$('clean').click()
 if(e.code==='KeyV')$('mode').click()
 if('1234'.includes(e.key))change(+e.key-1)
}
window.onkeyup=e=>keys.delete(e.code)
window.onblur=()=>{keys.clear();drag=null}
const pointers=new Map()
function scale(v){dirty=true;if(air)radius=clamp(radius*v,area===8?130:40,1850);else zoom=clamp(zoom/v,.74,2.4);if(air)labels()}
canvas.onwheel=e=>scale(Math.exp(e.deltaY*.001))
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,e);drag=e}
canvas.onpointermove=e=>{
 if(!pointers.has(e.pointerId))return
 if(pointers.size===2){
 let distance=()=>{let [a,b]=pointers.values();return Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)}
 let old=distance();pointers.set(e.pointerId,e);scale(old/Math.max(1,distance()));return
 }
 if(drag){dirty=true;
 yaw+=(e.clientX-drag.clientX)*.005
 pitch=clamp(pitch+(e.clientY-drag.clientY)*.004,air?-1.53:-1.3,air?-.36:1.32)
 }
 drag=e;pointers.set(e.pointerId,e)
}
canvas.onpointerup=canvas.onpointercancel=e=>{pointers.delete(e.pointerId);drag=null}
let joy=[0,0]
const stick=$('stick')
stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);stick.onpointermove(e)}
stick.onpointermove=e=>{
 if(!stick.hasPointerCapture(e.pointerId))return
 let b=stick.getBoundingClientRect(),x=e.clientX-b.left-47,y=e.clientY-b.top-47,r=Math.max(32,Math.hypot(x,y))
 joy=[x/r,y/r];stick.firstChild.style.transform='translate('+joy[0]*32+'px,'+joy[1]*32+'px)'
}
stick.onlostpointercapture=()=>{joy=[0,0];stick.firstChild.style.transform=''}
let ctx,playing=false,timer
const mute=()=>{$('audio').innerHTML=path('M3 9H7L12 5V19L7 15H3Z'+(playing?'M16 8Q20 12 16 16M19 5Q25 12 19 19':'M16 10L21 15M21 10L16 15'));$('audio').title=playing?'关闭音乐':'开启音乐'}
mute()
$('audio').onclick=()=>{
 ctx??=new AudioContext()
 playing=!playing;mute()
 if(!playing){clearInterval(timer);ctx.suspend();return}
 ctx.resume()
 let n=0
 function note(){
 let f=[293.66,329.63,440,493.88,587.33,659.25,880][[0,2,4,3,2,1,0,2,3,5,4,2,1,2,4,6][n++%16]]
 for(let k of [1,2,3,.5]){
 let a=ctx.currentTime,o=ctx.createOscillator(),g=ctx.createGain()
 o.frequency.value=f*k;g.gain.setValueAtTime(0,a);g.gain.linearRampToValueAtTime(k===1?.055:.012,a+.028);g.gain.exponentialRampToValueAtTime(.00001,a+3.6)
 o.connect(g).connect(ctx.destination);o.start();o.stop(a+4)
 }
 }
 note();timer=setInterval(note,860)
}
function height(x,z){
 let level=0
 if(area){
 for(const [X,Z,w,d,y,mode,fn] of grounds){
 let a=abs(x-X)/w,b=abs(z-Z)/d
 if(mode===1?max(a,b)<=1:a*a+b*b<1)level=max(level,fn?fn(x,z):y)
 }
 for(const surface of streams)level=max(level,surface(x,z))
 }
 for(let f of terraces)if(abs(x-f.x)<=f.w/2+.15&&abs(z-f.z)<=f.d/2+.15)level=max(level,f.h)
 for(let r of ramps){
 let progress=(r.side?x-r.x:z-r.z)*r.dir,across=abs(r.side?z-r.z:x-r.x)
 if(across<=r.w*.5&&progress>=0&&progress<=r.run)level=max(level,r.y+r.h*(1-progress/r.run))
 }
 if(!area&&z>285&&z<322)for(let X of bridges){
 let t=(z-riverZ(X)+12)/24
 if(abs(x-X)<(X?2.8:4.5)&&t>=0&&t<=1)level=max(level,1.31*sin(t*pi))
 }
 return level
}
function valid(x,z){
 if(area)return abs(x)<463&&abs(z)<368&&!blocks.some(([a,b,w,d])=>abs(x-a)<w+.16&&abs(z-b)<d+.16)
 if(x< -428&&x>=-493&&z>=-664&&z< -465)return true
 if(z< -621.5&&z>=-655&&x>=-493&&x<410)return true
 if(z< -562&&z>=-630&&abs(x)<7.65)return true
 if(abs(x)>365||z< -565||z>500||(z>391&&abs(x)>43))return false
 if(z>230&&z<360&&abs(x)<110&&abs(z-riverZ(x))<7.45&&!bridges.some(X=>abs(x-X)<(X?2.61:4.31)))return false
 return !blocks.some(([a,b,w,d])=>abs(x-a)<w+.23&&abs(z-b)<d+.23)
}
function move(dt){
 let key=(a,b)=>+(keys.has('Key'+a)||keys.has('Arrow'+b))
 let x=key('D','Right')-key('A','Left')+joy[0],z=key('S','Down')-key('W','Up')+joy[1]
 let speed=dt*(air?radius*.52:(keys.has('ShiftLeft')||keys.has('ShiftRight'))?22:8.4)/max(1,Math.hypot(x,z))
 let p=air?focus:cam.position
 if(x||z){
 dirty=true
 let X=p.x+speed*(cos(yaw)*x+sin(yaw)*z),Z=p.z+speed*(cos(yaw)*z-sin(yaw)*x)
 if(air){p.x=clamp(X,-375,375);p.z=clamp(Z,-565,420)}
 else{
 walk=true
 if(valid(X,p.z)&&abs(height(X,p.z)-height(p.x,p.z))<(area?.96:.51))p.x=X
 if(valid(p.x,Z)&&abs(height(p.x,Z)-height(p.x,p.z))<(area?.96:.51))p.z=Z
 }
 }
 if(walk&&!air){
 const Y=height(p.x,p.z)+1.74
 if(p.y!==Y){p.y=abs(Y-p.y)<.01?Y:T.MathUtils.damp(p.y,Y,6,dt);dirty=true}
 }
}
// The particle overlay stays independent of the cached WebGL view.
const weather=document.createElement('canvas')
weather.style.cssText='pointer-events:none;z-index:0'
document.body.append(weather)
const wx=weather.getContext('2d')
const drift=Array.from({length:450},()=>[random()*2-1,random(),random(),random()*6.28])
let weatherTime=0,shown=false
// Glints follow the same parabolas as the fountain meshes.
const fleck=vec()
function sprayGlints(t,w,h){
 const p=cam.position
 wx.fillStyle='#edfcff'
 for(let [x,y,z,X,Y,Z,rise,width,start] of waterFlights){
 if((p.x-X)**2+(p.z-Z)**2>74**2||p.z<Z+1)continue
 for(let j=0;j<12;j++){
 let k=(start+j*.0823+t*.68)%1,a=k*2*pi+j*2.36,r=.05+.15*k*k
 fleck.set(x+(X-x)*k+cos(a)*r,y+(Y-y)*k+4*rise*k*(1-k),z+(Z-z)*k+sin(a)*r).project(cam)
 if(fleck.z<=0||fleck.z>=1||abs(fleck.x)>1||abs(fleck.y)>1)continue
 wx.globalAlpha=.24+.47*abs(sin(a*2+t))
 const size=clamp((1-fleck.z)*width*h*3,.65,2)
 wx.fillRect((fleck.x+1)*w*.5,(1-fleck.y)*h*.5,size,size*(1+k))
 }
 }
}
function flurries(now){
 if(now-weatherTime<34)return
 weatherTime=now
 const p=cam.position,inGarden=area&&area!==6||p.z< -413&&p.z> -517&&abs(p.x)<77
 let show=!air&&(season===3||(season!==1&&inGarden))&&!dialog.open
 if(terraces.some(f=>abs(p.x-f.x)<f.w*.41&&abs(p.z-f.z)<f.d*.36))show=false
 if((abs(p.z-374)<14||abs(p.z+558)<13)&&abs(p.x)<57)show=false
 const glint=area===2&&!air&&!dialog.open&&p.z>0&&p.z<87&&p.x> -55&&p.x<175
 if(!show&&!glint&&!shown)return
 shown=show||glint
 if(weather.width!==innerWidth||weather.height!==innerHeight){
 weather.width=innerWidth;weather.height=innerHeight
 }
 const w=innerWidth,h=innerHeight
 wx.clearRect(0,0,w,h)
 if(glint)sprayGlints(now*.001,w,h)
 if(!show)return
 const snow=season===3,t=now*.001,count=snow?350:96
 for(let i=0;i<count;i++){
 const [u,v,f,a]=drift[i],b=a+t*(1+f),k=.25+.75*f
 const X=(((.5+u*.6-yaw*.17+t*.011+sin(b)*.025)%1.2+1.2)%1.2-.1)*w,Y=(((v+t*(snow?.108:.17)*k+pitch*.38)%1.12+1.12)%1.12-.06)*h
 const r=(snow?2.36:4.7)*k
 wx.globalAlpha=k*(snow?.83:.94)
 wx.fillStyle=snow?'#fffefa':season===0?(i%2?'#ffd5de':'#fff2ea'):(i%2?'#e89f35':'#c4591c')
 wx.beginPath();wx.ellipse(X,Y,r,snow?r*.9:r*(.16+.38*abs(sin(b))),b,0,pi*2);wx.fill()
 }
}


let previous=performance.now(),refine=false
function render(now){
 let dt=min(.32,(now-previous)*.001);previous=now
 if(!dialog.open)while(dt>0){move(min(.016,dt));dt-=.016}
 const motion=!!(drag||joy[0]||joy[1]||[...keys].some(k=>/^(Key[WASD]|Arrow)/.test(k)))
 if(dirty||refine&&!motion){
 if(air){
 let r=radius
 cam.position.set(r*sin(yaw)*cos(pitch),-r*sin(pitch),r*cos(yaw)*cos(pitch)).add(focus)
 }
 if(walk&&!air){
 let nearest=Infinity,which=spot
 for(let i=0;i<stops.length;i++){
 if(zoneOf(i)!==area)continue
 const [,,,,,, ,X,Z]=stops[i]
 const D=i===4?((abs(cam.position.x)<28&&abs(cam.position.z)<18)?-1:Infinity):Math.hypot(X-cam.position.x,Z-cam.position.z)
 if(D<nearest){nearest=D;which=i}
 }
 if(which!==spot&&nearest<63){spot=which;labels()}
 }
 cam.rotation.set(pitch,yaw,0,'YXZ')
 const wide=walk&&!air?62:area&&!air?49:[5,6,9,10,12,14,15].includes(spot)&&!air?63:spot===17&&!air?56:47
 cam.fov=min(90,wide/min(1,(cam.aspect/1.33)**.75));cam.zoom=zoom
 $('dial').setAttribute('transform','rotate('+yaw*180/pi+')')
 draw(motion)
 if(area===8)locateSites()
 refine=motion
 }
 flurries(now)
 requestAnimationFrame(render)
}



const anchors=[[506,365],[301,93],[457,107],[349,199],[184,170],[417,276],[555,492],[84,94]]
function paintedAtlas(){
 let s= `<svg viewBox="0 0 700 600" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
 <defs>
 <pattern id="lots" width="23" height="14" patternUnits="userSpaceOnUse">
 <path fill="#bea473" d="M1 2h10v4H1zM13 2h8v4h-8zM2 8h18v3H2z" opacity=".45"/></pattern>
 <linearGradient id="mt" x1="0" x2=".2" y1="0" y2="1"><stop stop-color="#617f72"/><stop offset="1" stop-color="#c5c295" stop-opacity=".1"/></linearGradient>
 <g id="fir" stroke="#5b674b" stroke-width=".9"><path d="M0 1V-18M0-4L-7-8M0-8L6-11"/><path fill="#79825b" d="M-11-7q3-6 6-5l3-5 2-7 4 10q5-1 6 5L1-10l2 4z"/></g>
 <g id="hall" stroke="#745438" stroke-linejoin="round" stroke-width=".9">
 <path d="M-27 0h54l-3-4h-48z" fill="#f4e6c0"/><path fill="#953b29" d="M-20-5v-13h40v13z"/>
 <path d="M-16-5v-10m8 10v-10m8 10v-10m8 10v-10m8 10v-10" stroke="#ecc181" stroke-width="2"/>
 <path d="M-30-19Q-17-16-11-28H11Q17-16 30-19L23-14H-23Z" fill="#c68634"/>
 <path d="M-13-29h26M-23-17h46M-10-26l-5 8m10-8-2 8m7-8v8m5-8 2 8m3-8 5 8" stroke="#ffdf8d"/></g>
 <g id="lake"><path fill="#8fb3a8" stroke="#71978e" d="M-63 8Q-86-19-42-21T9-26Q56-54 66-12T29 14Q-8 7-26 14T-63 8Z"/>
 <path stroke="#ecdfb8" d="M-58 2h22m6 6h9m-23-26h12M21 5h22m-30-32h14m24 20h10"/></g>
 </defs>`
 const use=(id,x,y,r=1)=>s+='<use href="#'+id+'" transform="translate('+x+' '+y+') scale('+r+')"/>'
 function mountain(x,y,w,h){
 s+='<g transform="translate('+x+' '+y+') scale('+w/100+' '+h/100+')" fill="url(#mt)" stroke="#5f7867" stroke-width=".8"><path d="M-78 0Q-39-14-20-71L-12-76Q-3-103 7-97L17-81L24-77Q31-47 45-36L67 0"/><path fill="none" d="M6-90L1-63L-8-55L-12-34L-37-10M11-78L18-59L13-46L24-31M-4-70L-12-55L-22-44"/></g>'
 }
 for(let j=0;j<2;j++)for(let i=0;i<20;i++)mountain(i*38,32+j*17+13*sin(i),66,62+31*cos(i*2.2))
 for(let i=0;i<13;i++)mountain(23+43*sin(i*7),70+i*29,79+33*cos(i),87)
 for(let i=0;i<130;i++)use('fir',(i*67)%683,57+(i*97)%474,.32+.19*sin(i))
 const river='M-5 129Q45 139 66 166T182 175Q214 179 211 217T257 250Q325 256 340 309T430 334Q464 360 444 406T527 456L700 581'
 for(let [c,w] of [['#809e94',9],['#a8c5b8',6]])s+='<path d="'+river+'" fill="none" stroke="'+c+'" stroke-width="'+w+'"/>'
 s+='<path d="M89 89Q200 69 309 92L457 106L349 199L178 176M349 199Q402 182 495 249V531" fill="none" stroke="#9c7548" stroke-width="2" stroke-dasharray="5 5"/>'
 for(let [x,y,w,h] of [[334,244,313,202],[304,447,373,102],[430,289,133,131],[480,311,50,97]]){
 s+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="#e1cca0" stroke="#856c50" stroke-width="5"/><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="url(#lots)" stroke="#faebc8"/>'
 for(let i of [.15,.5,.85])use('hall',x+w*i,y+h+4,.48)
 }
 s+='<path d="M353 249H635M342 365H647M392 245V444M591 245V444M494 245V548M304 484H672" fill="none" stroke="#f1e2bb" stroke-width="5"/><path d="M413 287Q431 267 449 306T456 360Q425 381 438 331Z" fill="#8fada2"/>'
 for(let i of [1,2,3,4])use('lake',...anchors[i],i===4?1.13:.87)
 for(let [i,[x,y]] of anchors.entries()){
 for(let j of [-1,1]){
 use('fir',x+j*37,y+1,.89);use('fir',x+j*48,y+3,.6)
 if([0,1,3,4].includes(i))use('hall',x+j*30,y+1,.56)
 }
 if(i===6||i===7||i===4){
 for(let j=0;j<(i===7?5:3);j++)use('hall',x,y-j*(i===7?9:13),.97-j*.126)
 }else if(i===5){
 s+='<path fill="#fcf4d6" stroke="#86674b" d="M399 275h36l-4-8h-5q8-12-5-18l-2-16h-4l-2 16q-13 6-5 18h-5z"/>'
 }else if(i===2){
 s+='<path fill="#f7e6bd" stroke="#876541" d="M427 106V80H447L457 70L467 80H487V106Z"/>'
 for(let j=-3;j<=3;j++)s+='<path d="M'+(j*8+455)+' 102v-13q2-5 4 0v13z" fill="#6a796b"/>'
 }else use('hall',x,y,1.11)
 }
 return s+`<g fill="#4f432f" font-family="Kai" text-anchor="middle"><text x="638" y="84" font-size="20">北</text>
 <path d="M638 91l10 34-10-8-10 8z"/><text x="636" y="350" font-size="17" writing-mode="tb">内城</text>
 <text x="375" y="521" font-size="18">外 城</text>
 <text x="156" y="452" font-size="49" letter-spacing="5">京畿总览</text>
 <text x="155" y="490" font-size="20" letter-spacing="3">咸丰九年</text>
 <path d="M44 466H263M41 469H265" stroke="#8e6843" stroke-width=".8"/>
 </g></svg>`
}
function atlas(){
 let pins=anchors.map(([x,y],i)=>'<button class="pin" id="region'+i+'" style="left:'+x/7+'%;top:'+y/6+'%">'+regions[i][0]+'</button>').join('')
 show('<div class="scrollMap">'+paintedAtlas()+pins+'<span>方位示意　·　非等比例</span><button id="whole">立体沙盘　↗</button></div><div id="guide"></div>','atlas')
 $('whole').onclick=()=>{dialog.close();whole()}
 function select(id){
 const [name,subtitle,desc,start]=regions[id]
 regions.forEach((_,i)=>$('region'+i).setAttribute('aria-pressed',i===id))
 const list=placesOf(id)
 $('guide').innerHTML='<div class="caption">京华胜景　／　八区四十二景</div><h2>'+name+'</h2><div class="tag">'+subtitle+'</div><p>'+desc+'</p><div class="choices"><button id="enter">入景漫游</button><button id="above">全区鸟瞰</button></div><div class="caption">点选景名移步</div><div class="stops">'+list.map((i,k)=>'<button id="go'+i+'" class="'+(spot===i?'current':'')+'"><em>'+String(k+1).padStart(2,'0')+'</em>'+stops[i][0]+(galleries[i]?'<b>古画</b>':'')+'</button>').join('')+'</div>'
 function go(i){dialog.close();visit(i)}
 $('enter').onclick=()=>go(start)
 $('above').onclick=()=>{go(start);overhead(true)}
 list.forEach(i=>$('go'+i).onclick=()=>go(i))
 }
 regions.forEach((_,i)=>$('region'+i).onclick=()=>select(i))
 select(zoneOf(spot))
}
$('map').onclick=$('brand').onclick=atlas
dialog.addEventListener('close',()=>{if(dialog.open)return;dialog.className='';panel.replaceChildren()})
function openPrint(i){
 let [file,title,credit]=galleries[i]
 $('returnHere').insertAdjacentHTML('beforebegin','<figure><button id="enlarge" title="点击放大或收起"><img id="painting" alt="'+title+'"></button><figcaption class="caption">'+title+'　·　点击画面缩放<br><a target="_blank" rel="noopener" href="https://commons.wikimedia.org/wiki/File:'+file+'">'+credit+'</a>'+(i===21?'　<a target="_blank" rel="noopener" href="https://creativecommons.org/licenses/by-sa/3.0/">授权条款</a>':'')+'</figcaption></figure>')
 $('painting').src=asset(file)
 $('enlarge').onclick=()=>{if(dialog.classList.toggle('expanded'))$('painting').scrollIntoView({block:'center'})}
}
const floatingLabels=document.createElement('div')
floatingLabels.id='sites'
floatingLabels.hidden=true
$('ui').append(floatingLabels)
for(let [i,r] of regions.entries()){
 const b=document.createElement('button');b.id="site"+i
 b.textContent=r[0]
 b.onclick=()=>visit(r[3])
 floatingLabels.append(b)
}
function locateSites(){
 const seen=[],small=innerWidth<650
 for(let [i,p] of sites.entries()){
 const q=vec(p[0],p[2],p[1]).project(cam),b=floatingLabels.children[i]
 const x=innerWidth*(q.x+1)*.5,y=innerHeight*(1-q.y)*.5
 b.hidden=true
 if(q.z>1||q.z<0||x<0||x>innerWidth||y<0||y>innerHeight)continue
 const half=small?regions[i][0].length*7+9:regions[i][0].length*12+16
 const X=clamp(x,half+6,innerWidth-half-6)
 for(let shift=0;shift<6;shift++){
 let Y=y-shift*(small?35:45)
 if(Y<55||seen.some(([u,v,r])=>abs(X-u)<half+r+4&&abs(Y-v)<(small?31:41)))continue
 b.hidden=false
 b.style.left=X+'px';b.style.top=Y+'px'
 b.style.setProperty('--pinX',(x-X)+'px')
 b.style.setProperty('--post',(y-Y+14)+'px')
 seen.push([X,Y,half]);break
 }
 }
}
function whole(){
 useRegion(8);sunUpdate();shadowKey=''
 air=true;walk=false;zoom=1;pitch=-1.08;yaw=cam.aspect<.72?-1.01:-.16
 radius=cam.aspect<.72?1130:924*clamp(1.32/cam.aspect,1,1.48)
 focus.set(0,0,cam.aspect<.72?0:43)
 dirty=true;labels()
}

change(0);visit(18)
phase('宫门已启',100)
requestAnimationFrame(render)
await frameWait()
$('loader').style.opacity='0';setTimeout(()=>$('loader').hidden=true,480)

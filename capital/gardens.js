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

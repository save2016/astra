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

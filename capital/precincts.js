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

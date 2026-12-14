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

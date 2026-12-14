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

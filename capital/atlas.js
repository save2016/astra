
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

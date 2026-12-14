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


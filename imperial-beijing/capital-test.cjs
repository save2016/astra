const {chromium}=require('playwright')
const fs=require('node:fs')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:860,height:545},hasTouch:true})
 const errors=[]
 page.on('pageerror',e=>errors.push(String(e)))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
 await page.route('**/city.js',route=>route.fulfill({contentType:'text/javascript',body:fs.readFileSync('capital/city.js','utf8')+
 '\nwindow.sim={move,visit,stops,cam,valid,height,keys,overhead,get state(){return {area,air,zoom,spot,season,time,yaw,pitch,flags:procession.visible}}}'}))
 await page.goto('http://127.0.0.1:3000')
 await page.locator('#loader').waitFor({state:'hidden',timeout:90000})
 const report=await page.evaluate(()=>{
 const {visit,stops,cam,valid,height,keys,move}=window.sim
 const result={invalid:[],segments:[],stuck:[]}
 const walk=(key,m)=>{keys.add('Key'+key);for(let i=0;i<m*10;i++)move(.1/8.4);keys.clear()}
 for(let i=0;i<stops.length;i++){
 visit(i);let p=cam.position
 if(!valid(p.x,p.z))result.invalid.push(stops[i][0])
 if(i>=18){
 let q=p.clone();walk("W",2)
 if(Math.hypot(p.x-q.x,p.z-q.z)<1.2)result.stuck.push(stops[i][0])
 }
 }
 visit(0)
 for(const dest of [339,267,158,65,17]){
 walk('W',Math.round(cam.position.z)-dest)
 result.segments.push([cam.position.z,cam.position.y])
 }
 visit(12);walk('W',113);result.north=cam.position.z
 walk('A',441);result.west=cam.position.x
 visit(3)
 return result
 })
 console.log('route',report)
 assert.equal(report.invalid.length,0);assert.equal(report.stuck.length,0)
 for(let i=0;i<5;i++)assert(Math.abs(report.segments[i][0]-[339,267,158,65,17][i])<.22)
 assert(Math.abs(report.segments[4][1]-9.87)<.1)
 assert(report.north< -633&&report.west< -437)
 await page.keyboard.press('v');assert((await page.evaluate(()=>sim.state)).air)
 await page.keyboard.press('v')
 await page.evaluate(()=>{
 document.getElementById('flags').click()
 document.getElementById('sunlight').click()
 document.getElementById('seasons').children[3].click()
 document.getElementById('clean').click()
 document.getElementById('restore').click()
 })
 let s=await page.evaluate(()=>sim.state)
 assert(!s.flags&&!s.air&&s.season===3&&s.time===1)
 await page.setViewportSize({width:390,height:844})
 await page.waitForTimeout(360)
 await page.screenshot({path:'/tmp/mobile.jpg',quality:90,timeout:60000})
 await page.evaluate(()=>document.getElementById('map').click())
 assert.equal(await page.locator('.stops button').count(),18)
 await page.locator('.stops button').nth(15).click({timeout:60000})
 await page.locator('#place').click({timeout:60000})
 assert(await page.locator('.reel img').evaluate(o=>o.naturalWidth>1000))
 await page.screenshot({path:'/tmp/reel.jpg',quality:90,timeout:60000})
 await page.locator('#close').click()
 await page.locator('#map').click()
 assert.equal(await page.locator('.pin').count(),8)
 for(let i=0;i<8;i++){
 await page.locator('#region'+i).click()
 assert.equal(await page.locator('.stops button').count(),[18,6,4,2,3,3,3,3][i])
 }
 await page.locator('#region2').click()
 await page.locator('#go25').click()
 await page.locator('#place').click()
 await page.locator('#painting').evaluate(o=>o.decode())
 await page.locator('#enlarge').click()
 assert(await page.locator('dialog').evaluate(o=>o.classList.contains('expanded')))
 await page.keyboard.press('Escape')
 await page.keyboard.press('m')
 await page.locator('#region1').click()
 await page.locator('#above').click()
 s=await page.evaluate(()=>sim.state)
 assert(s.air&&s.spot===18&&s.season===3)
 await page.keyboard.press('b')
 s=await page.evaluate(()=>sim.state)
 assert(s.area===8&&s.air)
 await page.locator('#site1').click()
 s=await page.evaluate(()=>sim.state)
 assert(s.area===1&&s.spot===18&&!s.air)
 console.log('errors',errors)
 assert.equal(errors.length,0)
 }finally{await browser.close()}
})()

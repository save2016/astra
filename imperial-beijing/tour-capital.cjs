const {chromium}=require('playwright')
;(async()=>{
 let b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
 try{
 const p=await b.newPage({viewport:{width:1280,height:800}})
 p.on('pageerror',e=>console.log('ERROR',e))
 p.on('console',m=>console.log(m.text().slice(0,1100)))
 p.on('response',r=>{if(!r.ok())console.log(r.status(),r.url())})
 const t=Date.now()
 if(process.argv[2]==='offline'){await p.context().setOffline(true);await p.setContent(require('fs').readFileSync('ImperialBeijing.html','utf8'))}
 else await p.goto('http://127.0.0.1:3000/')
 await p.locator('#loader').waitFor({state:'hidden',timeout:80000})
 console.log('load',Date.now()-t)
 async function shot(n){
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
 await p.screenshot({path:'/tmp/bj'+n+'.jpg',quality:94,timeout:60000});console.log(n,Date.now()-t)
 }
 await shot('main')
 for(let arg of process.argv.slice(2)){
 if(arg==='offline')continue
 if(arg==='phone')await p.setViewportSize({width:390,height:844})
 else if(arg.startsWith('key'))await p.keyboard.press(arg.slice(3))
 else if(/^\d+$/.test(arg))await p.evaluate(i=>{document.getElementById('map').click();const id=[0,18,24,28,30,33,36,39].findLastIndex(k=>k<=i);document.getElementById('region'+id).click();document.getElementById('go'+i).click()},+arg)
 else await p.locator('#'+arg).click()
 await shot(arg)
 }
 }finally{await b.close()}
})()

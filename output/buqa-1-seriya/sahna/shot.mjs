import puppeteer from 'puppeteer-core';import path from 'path';
const [shot,p='6',rs='0.5',out='s'+shot+'.png']=process.argv.slice(2);
const b=await puppeteer.launch({headless:true,executablePath:'/usr/bin/google-chrome',protocolTimeout:900000,args:['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const g=await b.newPage();await g.setViewport({width:1080,height:1920});g.on('pageerror',e=>console.log('ERR',e.message));g.on('console',m=>console.log(m.text().slice(0,400)));
const t=Date.now();await g.goto('file://'+path.resolve('k.html')+`?shot=${shot}&p=${p}&rs=${rs}`,{timeout:0});await g.waitForFunction(()=>document.title==='ready',{timeout:800000});
const t1=Date.now();if(process.env.TIMEIT){await g.evaluate(()=>go());console.log('one frame',(Date.now()-t1)/1000)}
await g.screenshot({path:out});console.log(shot,(t1-t)/1000,'s');await b.close();

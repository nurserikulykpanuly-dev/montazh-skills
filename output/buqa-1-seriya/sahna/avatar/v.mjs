import puppeteer from 'puppeteer-core';import path from 'path';import fs from 'fs';
// node o.mjs times t1,t2,..  |  node o.mjs seq <part> <parts>
const b=await puppeteer.launch({headless:true,executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--allow-file-access-from-files']});const g=await b.newPage();await g.setViewport({width:1080,height:1920});g.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});
await g.goto('file://'+path.resolve('v.html'));await g.waitForFunction(()=>document.title==='ready');const T=await g.evaluate(()=>TL.total),m=process.argv[2];
if(m==='times'){fs.mkdirSync('tv',{recursive:true});for(const t of process.argv[3].split(',')){await g.evaluate(t=>draw(t),+t);await g.screenshot({path:`tv/${t}.png`,omitBackground:true,optimizeForSpeed:true})}}
else{const p=+process.argv[3],P=+process.argv[4],N=Math.round(T*25);fs.mkdirSync('qv',{recursive:true});const F0=+(process.argv[5]||0),F1=+(process.argv[6]||N);for(let i=F0+p;i<F1;i+=P){await g.evaluate(t=>draw(t),i/25+1e-4);await g.screenshot({path:`qv/${String(i).padStart(5,'0')}.png`,omitBackground:true,optimizeForSpeed:true})}console.log('part',p,'of',N)}
await b.close();

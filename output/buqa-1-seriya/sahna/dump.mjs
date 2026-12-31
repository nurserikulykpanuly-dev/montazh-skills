import puppeteer from 'puppeteer-core';import path from 'path';import fs from 'fs';const sh=process.argv[2];
const b=await puppeteer.launch({headless:true,executablePath:'/usr/bin/google-chrome',protocolTimeout:300000,args:['--no-sandbox','--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const g=await b.newPage();g.on('pageerror',e=>console.log('ERR',e.message));await g.goto('file://'+path.resolve('k.html')+`?shot=${sh}&ex=1&real=1&nu=1&rs=.1${process.argv[4]||''}`);await g.waitForFunction(()=>document.title==='ready',{timeout:100000});
fs.writeFileSync('../mh/'+(process.argv[3]||'scene'+sh)+'.json',await g.evaluate(()=>JSON.stringify(dump())));await b.close();

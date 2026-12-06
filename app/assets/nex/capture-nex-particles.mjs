import { mkdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
const dir='app/assets/nex/frames'; mkdirSync(dir,{recursive:true});
const chrome='C:/Program Files/Google/Chrome/Application/chrome.exe';
const browser=await puppeteer.launch({headless:'new',executablePath:chrome,args:['--no-sandbox','--disable-setuid-sandbox']});
const page=await browser.newPage(); await page.setViewport({width:768,height:1376,deviceScaleFactor:1});
await page.goto('file:///'+process.cwd().replaceAll('\\','/')+'/app/assets/nex/nex-particles.html', { waitUntil: 'load' });
await page.waitForFunction(()=>document.querySelector('img')?.complete || true, {timeout:30000});
await page.evaluate(async()=>{ if(!window.frameReady){ await new Promise(r=>setTimeout(r,1000)); } });
await page.evaluate(()=>{ if(!window.frameReady && typeof sample==='function') sample(); });
await page.waitForFunction(()=>window.frameReady,{timeout:30000});
for(let i=0;i<120;i++){await page.evaluate(t=>{window.frameReady=false;window.renderAt(t)},i/30);await page.screenshot({path:join(dir,`q${String(i).padStart(4,'0')}.png`)});}
await browser.close();

import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
const dir='app/assets/nex/i001-frames'; mkdirSync(dir,{recursive:true});
const browser=await puppeteer.launch({headless:'new',executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox','--disable-setuid-sandbox']});
const page=await browser.newPage(); await page.setViewport({width:1080,height:1350,deviceScaleFactor:1});
await page.goto('file:///'+process.cwd().replaceAll('\\','/')+'/app/assets/nex/nex-i001-particles.html',{waitUntil:'load'});
await page.evaluate(async()=>{await new Promise(r=>setTimeout(r,1000));if(!window.frameReady&&typeof sample==='function')sample()});
await page.waitForFunction(()=>window.frameReady,{timeout:30000});
for(let i=0;i<120;i++){await page.evaluate(t=>{window.frameReady=false;window.renderAt(t)},i/30);await page.screenshot({path:join(dir,`q${String(i).padStart(4,'0')}.png`)});}
await browser.close();

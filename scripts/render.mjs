// usage: node scripts/render.mjs <videoDir> [thumb | stills t1 t2 ...] | full [startFrame endFrame keep]  (ranges let you render in parallel chunks)   (needs puppeteer-core, Google Chrome, ffmpeg)
import puppeteer from 'puppeteer-core';import {readFileSync,writeFileSync,mkdirSync,rmSync} from 'fs';import {resolve} from 'path';
const SCALE=+(process.env.RENDER_SCALE||1);const dir=process.argv[2],mode=process.argv[3];const rd=f=>readFileSync(f,'utf8');
const html=rd('engine/page.html').replace('__CW__',String(Math.round(720*SCALE))).replace('__CH__',String(Math.round(1280*SCALE))).replace('__TL__',()=>rd(dir+'/timeline.json')).replace('__ENGINE__',()=>rd('engine/engine.js')).replace('__LIB__',()=>rd('engine/library.js')).replace('__SCENES__',()=>rd(dir+'/scenes.js'));
mkdirSync(dir+'/build',{recursive:true});writeFileSync(dir+'/build/page.html',html);
const fps=24,TL=JSON.parse(rd(dir+'/timeline.json'));const times=mode==='stills'?process.argv.slice(4).map(Number):null;
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-gpu','--force-device-scale-factor='+SCALE],headless:true});
const p=await b.newPage();await p.setViewport({width:720,height:1280,deviceScaleFactor:SCALE});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+resolve(dir)+'/build/page.html');await new Promise(r=>setTimeout(r,500));
if(mode==='thumb'){await p.evaluate(()=>{window.NOCAP=true});await p.evaluate(t=>renderAt(t),2.4);await p.screenshot({path:dir+'/thumb.png'});await b.close();process.exit(0)}   // thumbnail: hook frame with no caption bar (a caption bar mid-sentence looks broken as a still)
const fr=dir+'/build/frames';const A=process.argv[4]!==undefined&&mode==='full'?+process.argv[4]:0,B2=process.argv[5]!==undefined?+process.argv[5]:null;if(!(A>0)&&process.argv[6]!=='keep'){rmSync(fr,{recursive:true,force:true})}mkdirSync(fr,{recursive:true});
if(times){for(const t of times){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:`${fr}/s${t}.png`})}}
else{const n=B2??Math.round(TL.end*fps);for(let f=A;f<n;f++){await p.evaluate(t=>renderAt(t),f/fps);await p.screenshot({path:`${fr}/f${String(f).padStart(4,'0')}.png`})}}
await b.close();

// usage: node scripts/check.mjs <videoDir>  -> prints JSON {warn:[...], captionOverflow:[...], frozen:[...]}
import puppeteer from 'puppeteer-core';import {readFileSync} from 'fs';import crypto from 'crypto';
const dir=process.argv[2];const TL=JSON.parse(readFileSync(dir+'/timeline.json','utf8'));
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-gpu'],headless:true});
const p=await b.newPage();await p.setViewport({width:720,height:1280});await p.goto('file://'+process.cwd()+'/'+dir+'/build/page.html');await new Promise(r=>setTimeout(r,500));
const out={warn:[],captionOverflow:[],frozen:[],scenes:TL.lines.length};
const h=async t=>{await p.evaluate(t=>renderAt(t),t);return crypto.createHash('md5').update(await p.screenshot()).digest('hex')};
for(let i=0;i<TL.lines.length;i++){const s=TL.starts[i],d=TL.durs[i];const a=await h(s+.3),c=await h(s+d*.6),e=await h(s+d*.9);if(a==c&&c==e)out.frozen.push(i)}
out.warn=await p.evaluate(()=>[...new Set(window.WARN||[])]);
out.captionOverflow=await p.evaluate(()=>{const bad=[];TL.lines.forEach((l,i)=>{const ws=l.split(' ');const ch=[];let c=[],len=0;ws.forEach((w,k)=>{if(len+w.length>17&&c.length){ch.push(c);c=[];len=0}c.push(k);len+=w.length+1;if(/[.,?:]$/.test(w)&&c.length>=2){ch.push(c);c=[];len=0}});if(c.length)ch.push(c);X.font="900 48px 'Noto Sans',sans-serif";for(const cc of ch){const tw=X.measureText(cc.map(k=>ws[k].toUpperCase()).join(' ')).width+56;if(tw>690)bad.push([i,Math.round(tw)])}});return bad});
console.log(JSON.stringify(out));await b.close();

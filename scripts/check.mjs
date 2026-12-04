// usage: node scripts/check.mjs <videoDir>  -> prints JSON {warn:[...], captionOverflow:[...], frozen:[...]}
import puppeteer from 'puppeteer-core';import {readFileSync} from 'fs';import crypto from 'crypto';
const dir=process.argv[2];const TL=JSON.parse(readFileSync(dir+'/timeline.json','utf8'));
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-gpu'],headless:true});
const p=await b.newPage();await p.setViewport({width:720,height:1280});await p.goto('file://'+process.cwd()+'/'+dir+'/build/page.html');await new Promise(r=>setTimeout(r,500));
const out={warn:[],captionOverflow:[],frozen:[],scenes:TL.lines.length};
const h=async t=>{await p.evaluate(t=>renderAt(t),t);return crypto.createHash('md5').update(await p.screenshot()).digest('hex')};
for(let i=0;i<TL.lines.length;i++){const s=TL.starts[i],d=TL.durs[i];const a=await h(s+.3),c=await h(s+d*.6),e=await h(s+d*.9);if(a==c&&c==e)out.frozen.push(i)}
out.warn=await p.evaluate(()=>[...new Set(window.WARN||[])]);
out.captionOverflow=await p.evaluate(()=>{const bad=[];TL.lines.forEach((l,i)=>{const ws=l.split(' ');const ch=[];let c=[],len=0;ws.forEach((w,k)=>{if(len+w.length>17&&c.length){ch.push(c);c=[];len=0}c.push(k);len+=w.length+1;if(/[.,?:]$/.test(w)&&c.length>=2){ch.push(c);c=[];len=0}});if(c.length)ch.push(c);const mergeShort=(ch,ws)=>{for(let i=ch.length-1;i>0;i--){if(ch[i].length==1){const len=a=>a.map(k=>ws[k]).join(' ').length;if(len(ch[i-1].concat(ch[i]))<=19){ch[i-1]=ch[i-1].concat(ch[i]);ch.splice(i,1)}}}return ch};mergeShort(ch,ws);const fixEnd=(ch,ws)=>{const BAD=/^(a|an|the|in|of|to|and|would|you|for|with|at|on|by|or|but|is|are|was|were|your|our|my|his|her|their|its|that|than|as|from|into|about)$/i;for(let i=0;i<ch.length-1;i++){while(ch[i].length>1){const w=ws[ch[i][ch[i].length-1]];if(/[.,?:!]$/.test(w)||!BAD.test(w))break;if([w].concat(ch[i+1].map(k=>ws[k])).join(' ').length>20)break;ch[i+1].unshift(ch[i].pop())}}return ch};fixEnd(ch,ws);X.font="900 48px 'Noto Sans',sans-serif";for(const cc of ch){const tw=X.measureText(cc.map(k=>ws[k].toUpperCase()).join(' ')).width+56;if(tw>690)bad.push([i,Math.round(tw)])}});return bad});
out.overlap=[];out.firstEmpty=false;
const boxes=async t=>{await p.evaluate(t=>renderAt(t),t);return p.evaluate(()=>window.TXB.map(b=>({s:b.s,x0:b.al=='center'?b.x-b.w/2:b.al=='right'?b.x-b.w:b.x,x1:b.al=='center'?b.x+b.w/2:b.al=='right'?b.x:b.x+b.w,y0:b.y-b.h/2,y1:b.y+b.h/2})))};
out.firstEmpty=(await boxes(0)).filter(b=>b.s.trim().length>=3).length==0;
for(let i=0;i<TL.lines.length;i++){const B=await boxes(TL.starts[i]+TL.durs[i]*.85);for(let a=0;a<B.length;a++)for(let c=a+1;c<B.length;c++){const A=B[a],D=B[c];const iw=Math.min(A.x1,D.x1)-Math.max(A.x0,D.x0),ih=Math.min(A.y1,D.y1)-Math.max(A.y0,D.y0);if(iw>4&&ih>4){const sm=Math.min((A.x1-A.x0)*(A.y1-A.y0),(D.x1-D.x0)*(D.y1-D.y0));if(iw*ih>.2*sm)out.overlap.push([i,A.s.slice(0,12),D.s.slice(0,12)])}}}
console.log(JSON.stringify(out));await b.close();

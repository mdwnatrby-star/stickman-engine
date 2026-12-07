// stickman-engine core: figure, props, captions, render loop

const cv=document.getElementById('c'),X=cv.getContext('2d');const W=720,H=1280;
const INK='#1B1B1F',BG='#F4EFE6',RED='#E5484D',BLUE='#2F6FED',GREEN='#2FA66A',YEL='#FFC83D',GREY='#8A8A93';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
const eio=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},eoc=x=>1-Math.pow(1-cl(x),3);
const eob=x=>{x=cl(x);const c1=1.9,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const D=a=>a*Math.PI/180;
const sceneStart=TL.starts.map((s,i)=>i==0?0:s-0.15);const END=TL.end;
function envAt(t){const k=t*TL.envfps,i=Math.floor(k);if(i<0||i>=TL.env.length-1)return 0;return lerp(TL.env[i],TL.env[i+1],k-i)}
function speaking(t){for(let i=0;i<TL.starts.length;i++)if(t>=TL.starts[i]&&t<=TL.starts[i]+TL.durs[i]+.05)return true;return false}
// ---------- figure ----------
const POSE0={lean:0,tilt:0,bob:0,la:[15,10],ra:[15,10],ll:[6,0],rl:[6,0],brow:0,prof:0,face:1};
function mixp(a,b,k){const o={};for(const q in a){o[q]=Array.isArray(a[q])?a[q].map((v,i)=>lerp(v,b[q][i],k)):(typeof a[q]=='number'?lerp(a[q],b[q],k):a[q])}return o}
function P(o){return Object.assign({},JSON.parse(JSON.stringify(POSE0)),o)}
function seq(u,keys){ // keys [[t,pose]...]
 if(u<=keys[0][0])return keys[0][1];for(let i=0;i<keys.length-1;i++){const[a,pa]=keys[i],[b,pb]=keys[i+1];if(u<=b)return mixp(pa,pb,eio((u-a)/(b-a)))}return keys[keys.length-1][1]}
function limb(x,y,a1,a2,l1,l2,sgn){const d1=[sgn*Math.sin(D(a1)),Math.cos(D(a1))],j=[x+d1[0]*l1,y+d1[1]*l1];const t=a1+a2,d2=[sgn*Math.sin(D(t)),Math.cos(D(t))];return[j,[j[0]+d2[0]*l2,j[1]+d2[1]*l2]]}
function line(pts,w,col){X.strokeStyle=col;X.lineWidth=w;X.lineCap='round';X.lineJoin='round';X.beginPath();X.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++)X.lineTo(pts[i][0],pts[i][1]);X.stroke()}
function figure(x,y,s,p0,o={}){
 const col=o.col||INK,mouth=o.mouth||0,t=o.t||0;
 const p=JSON.parse(JSON.stringify(p0));const EXs=EXPR[o.expr]||{};if(EXs.brow!==undefined)p.brow=EXs.brow;if(EXs.smile)o.smile=1;const frown=EXs.frown,omouth=EXs.o,lk0=EXs.look,smirk=EXs.smirk;if(lk0&&!o.look)o.look=lk0;
 const sd=o.seed||0,ga=(o.gest||0)*(mouth>0.03||o.talk?1:.25);
 p.bob+=Math.sin(t*2.1+sd)*3;p.lean+=Math.sin(t*1.1+sd)*1.2;
 if(ga>0){p.la[0]+=ga*(Math.sin(t*2.7+sd)*14+Math.sin(t*4.3)*7);p.ra[0]+=ga*(Math.cos(t*2.3+sd)*14+Math.sin(t*3.7)*7);p.la[1]+=ga*Math.sin(t*3.1+1)*16;p.ra[1]+=ga*Math.cos(t*2.9)*16;p.tilt+=ga*Math.sin(t*1.7+sd)*3+mouth*3}
 const TWc=(typeof STY!=='undefined'&&STY.twist)||{};const FSc=TWc.fs||1,HSc=TWc.hs||1,LWc=TWc.lw||11;
 X.save();X.translate(x,y);X.scale(s*(p.face||1)*FSc,s*FSc);
 // shadow
 X.fillStyle='rgba(0,0,0,.12)';X.beginPath();X.ellipse(0,0,70,12,0,0,7);X.fill();
 const hip=[0,-170+p.bob],ln=D(p.lean),sh=[hip[0]+Math.sin(ln)*130,hip[1]-Math.cos(ln)*130];
 const pr=p.prof;const sL=pr?1:-1,sR=1;
 const J={};
 const ll=limb(hip[0],hip[1],p.ll[0],p.ll[1],85,85,sL),rl=limb(hip[0],hip[1],p.rl[0],p.rl[1],85,85,sR);
 const la=limb(sh[0],sh[1],p.la[0],p.la[1],70,65,sL),ra=limb(sh[0],sh[1],p.ra[0],p.ra[1],70,65,sR);
 const W_=LWc;
 if(o.hoodie){X.fillStyle=col;X.beginPath();X.moveTo(sh[0]-46,sh[1]+4);X.lineTo(sh[0]+46,sh[1]+4);X.lineTo(hip[0]+40,hip[1]+30);X.lineTo(hip[0]-40,hip[1]+30);X.closePath();X.fill()}
 line([hip,ll[0],ll[1]],W_,col);line([hip,rl[0],rl[1]],W_,col);
 line([hip,sh],W_,col);
 line([sh,la[0],la[1]],W_,col);line([sh,ra[0],ra[1]],W_,col);X.fillStyle=col;for(const h of [la[1],ra[1]]){X.beginPath();X.arc(h[0],h[1],9,0,7);X.fill()}
 if(o.shirt){X.fillStyle=o.shirt;X.beginPath();X.moveTo(sh[0]-26,sh[1]-2);X.lineTo(sh[0]+26,sh[1]-2);X.lineTo(hip[0]+20,hip[1]-6);X.lineTo(hip[0]-20,hip[1]-6);X.closePath();X.fill();line([hip,sh],W_,col)}
 // feet
 line([ll[1],[ll[1][0]+(pr?18:-16),ll[1][1]]],W_,col);line([rl[1],[rl[1][0]+(pr?18:16),rl[1][1]]],W_,col);
 const hd=[sh[0]+Math.sin(ln+D(p.tilt))*58,sh[1]-Math.cos(ln+D(p.tilt))*58];
 X.save();X.translate(hd[0],hd[1]);X.rotate(D(p.tilt)+ln*.5);X.scale(HSc,HSc);
 X.fillStyle=o.hoodie?col:'#FFF';X.lineWidth=W_;X.strokeStyle=col;X.beginPath();X.arc(0,0,44,0,7);X.fill();X.stroke();
 if(o.hair){X.fillStyle=o.hair;X.beginPath();X.arc(0,-6,46,Math.PI*1.08,Math.PI*1.95);X.lineTo(0,-30);X.closePath();X.fill()}
 if(o.cap){X.fillStyle=o.cap;X.beginPath();X.arc(0,-8,47,Math.PI,Math.PI*2);X.fill();X.fillRect(-4,-14,60,10)}
 if(o.glasses){X.strokeStyle=INK;X.lineWidth=4;X.beginPath();X.arc(-17,-4,12,0,7);X.arc(17,-4,12,0,7);X.moveTo(-5,-4);X.lineTo(5,-4);X.stroke()}
 const blink=o.shut||(Math.sin(t*2.3)>.985||((t*0.9)%3.1>3.03));
 const ecol=o.hoodie?YEL:INK;const ex=p.prof?[6,26]:[-17,17];
 X.fillStyle=ecol;const lk=o.look||[0,0],wide=(p.brow>.5||EXs.wide)?2:0;
 for(const e of ex){X.beginPath();if(blink)X.fillRect(e-6,-4,12,3);else{if(wide){X.fillStyle='#fff';X.strokeStyle=INK;X.lineWidth=4;X.arc(e,-4,11,0,7);X.fill();X.stroke();X.beginPath();X.fillStyle=ecol;X.arc(e+lk[0]*4,-4+lk[1]*4,4.5,0,7)}else X.arc(e+lk[0]*3,-4+lk[1]*3,o.eyeR||(o.hoodie?5:6),0,7);X.fill()}}
 // brows: brow>0 worry, <0 angry
 X.strokeStyle=o.hoodie?YEL:INK;X.lineWidth=5;X.lineCap='round';
 if(Math.abs(p.brow)>.05||o.hoodie){const b=o.hoodie?-.8:p.brow;for(let k=0;k<2;k++){const e=ex[k],sg=(ex.length==2&&k==0)?-1:1;X.beginPath();X.moveTo(e-9*sg*-1*-1,-18-(b>0?0:0));X.moveTo(e-9,-20+(sg*b*-5));X.lineTo(e+9,-20-(sg*b*-5));X.stroke()}}
 // mouth
 const my=18,mx=p.prof?16:0;X.fillStyle=o.hoodie?'#000':INK;
 if(frown){X.strokeStyle=INK;X.lineWidth=5;X.beginPath();X.arc(mx,my+14,15,Math.PI+.25,Math.PI*2-.25);X.stroke()}
 else if(smirk){X.strokeStyle=INK;X.lineWidth=5;X.beginPath();X.moveTo(mx-12,my+2);X.quadraticCurveTo(mx+4,my+8,mx+16,my-4);X.stroke()}
 else if(omouth&&mouth<.05){X.beginPath();X.ellipse(mx,my+2,9,12,0,0,7);X.fill()}
 else if(o.smile&&mouth<.12){X.strokeStyle=o.hoodie?'#fff':INK;X.lineWidth=5;X.beginPath();X.arc(mx,my-8,16,.15,Math.PI-.15);X.stroke()}
 else if(mouth>.04){X.beginPath();X.ellipse(mx,my,10+mouth*5,3+mouth*14,0,0,7);X.fill()}
 else {X.fillRect(mx-9,my,18,4)}
 if(o.sweat){X.fillStyle='#6CC4FF';for(let k=0;k<3;k++){const ph=((t*1.2+k/3)%1);X.beginPath();X.ellipse(48+k*6,-30+ph*60,5,8,0,0,7);X.globalAlpha=1-ph;X.fill();X.globalAlpha=1}}
 X.restore();
 X.restore();
 const tr=(p_)=>[x+p_[0]*s*(p.face||1),y+p_[1]*s];
 return{hL:tr(la[1]),hR:tr(ra[1]),head:tr(hd),sh:tr(sh)}}
// ---------- props ----------
function rr(x,y,w,h,r){X.beginPath();X.roundRect(x,y,w,h,r)}
window.TXB=[];function txt(s,x,y,size,col=INK,al='center',wt='800'){X.font=`${wt} ${size}px 'Noto Sans','DejaVu Sans',sans-serif`;{const w=X.measureText(s).width,m=X.getTransform();const sc=Math.hypot(m.a,m.b);window.TXB.push({s,x:m.a*x+m.c*y+m.e,y:m.b*x+m.d*y+m.f,w:w*sc,h:size*sc*.8,al})}X.fillStyle=col;X.textAlign=al;X.textBaseline='middle';X.fillText(s,x,y)}
function phone(x,y,w,h,rot=0,sc=1){X.save();X.translate(x,y);X.rotate(D(rot));X.scale(sc,sc);
 X.fillStyle='rgba(0,0,0,.14)';rr(-w/2+8,-h/2+14,w,h,34);X.fill();
 X.fillStyle=INK;rr(-w/2,-h/2,w,h,34);X.fill();X.fillStyle='#fff';rr(-w/2+10,-h/2+10,w-20,h-20,26);X.fill();
 X.fillStyle=INK;rr(-34,-h/2+16,68,14,7);X.fill();X.save();rr(-w/2+10,-h/2+10,w-20,h-20,26);X.clip();return{w,h,end(){X.restore();X.restore()}}}
function chunkWords(ws){
 // phrase-aware captions: best split of the line into chunks of <= 20 chars (dynamic programming over all splits).
 // Reward ending a chunk at punctuation, penalise ending on a word that needs the next one (articles, prepositions, conjunctions, auxiliaries, "no/more/own"...), penalise 1-word chunks and very short chunks.
 const WEAK=/^(a|an|the|in|of|to|and|would|could|should|will|can|you|for|with|at|on|by|or|but|is|are|was|were|be|been|has|have|had|your|our|my|his|her|their|its|that|than|as|from|into|about|no|not|more|most|own|this|these|those|which|who|when|while|if|so|then|every|each|some|any|over|under|after|before|during|between|through|per|up|out|off|how|what|why|where|until|upon|since|toward|towards|against|without|within|across|along|among|because|although|though|whether|both|either|such|very|just|also|only|even|still)$/i;
 const n=ws.length,L=(a,b)=>ws.slice(a,b).join(' ').length,best=Array(n+1).fill(1e9),from=Array(n+1).fill(0);best[0]=0;
 for(let j=1;j<=n;j++)for(let i=Math.max(0,j-5);i<j;i++){const len=L(i,j);if(len>20&&j-i>1)continue;const last=ws[j-1];let cost=(20-Math.min(len,20))**2/12+(j-i==1?9:0);
  if(/[.,?:!;]$/.test(last))cost-=7;else if(WEAK.test(last.replace(/[^a-z']/gi,'')))cost+=60;
  if(j<n&&/^(and|but|which|that|because|while|so|then|when)$/i.test(ws[j])&&!/[.,?:!;]$/.test(last))cost-=2;   // a conjunction may start the next chunk
  if(best[i]+cost<best[j]){best[j]=best[i]+cost;from[j]=i}}
 const ch=[];for(let j=n;j>0;j=from[j]){const a=[];for(let k=from[j];k<j;k++)a.push(k);ch.unshift(a)}return ch}
function typed(s,u,t0,cps=28){return s.slice(0,Math.max(0,Math.floor((u-t0)*cps)))}
function wrap(s,n){const ws=s.split(' '),o=[];let c='';for(const w of ws){if((c+' '+w).trim().length>n){o.push(c);c=w}else c=(c+' '+w).trim()}if(c)o.push(c);return o}
function popS(u,t0,d=.45){return u<t0?0:eob((u-t0)/d)}
function badge(n,x,y,u,t0){const s=popS(u,t0);if(s<=0)return;X.save();X.translate(x,y);X.scale(s,s);X.fillStyle=RED;X.beginPath();X.arc(0,0,44,0,7);X.fill();txt(n,0,3,58,'#fff');X.restore()}
function tag(s,x,y,u,t0,col=INK,tc='#fff',size=40){const k=popS(u,t0);if(k<=0)return;X.save();X.translate(x,y);X.scale(k,k);X.font=`800 ${size}px 'Noto Sans',sans-serif`;const w=X.measureText(s).width+44;X.fillStyle=col;rr(-w/2,-size*.75,w,size*1.5,size*.45);X.fill();txt(s,0,2,size,tc);X.restore()}
function clock(x,y,r,secs,col=INK,shake=0,t=0){X.save();X.translate(x+Math.sin(t*60)*shake,y+Math.cos(t*47)*shake);X.fillStyle='#fff';X.strokeStyle=col;X.lineWidth=12;X.beginPath();X.arc(0,0,r,0,7);X.fill();X.stroke();
 for(let i=0;i<12;i++){const a=i*Math.PI/6;line([[Math.sin(a)*r*.82,-Math.cos(a)*r*.82],[Math.sin(a)*r*.92,-Math.cos(a)*r*.92]],6,col)}
 const a=secs/60*2*Math.PI;line([[0,0],[Math.sin(a)*r*.7,-Math.cos(a)*r*.7]],8,RED);line([[0,0],[Math.sin(a/12)*r*.45,-Math.cos(a/12)*r*.45]],10,col);X.fillStyle=col;X.beginPath();X.arc(0,0,8,0,7);X.fill();X.restore()}
function laptop(x,y,sc,sub){X.save();X.translate(x,y);X.scale(sc,sc);X.fillStyle=INK;rr(-130,-170,260,170,12);X.fill();X.fillStyle='#0F2A1F';rr(-118,-158,236,146,6);X.fill();if(sub)sub();X.fillStyle='#3a3a42';rr(-160,0,320,16,8);X.fill();X.restore()}
function hooded(x,y,sc,t,pose){return figure(x,y,sc,pose||P({prof:0,lean:-4,la:[40,70],ra:[40,70],brow:0}),{col:'#222228',hoodie:true,smile:true,t})}
function arrowDots(a,b,t,col){const n=8;for(let i=0;i<n;i++){const k=((i/n)+t*.6)%1;X.fillStyle=col;X.globalAlpha=Math.sin(k*Math.PI);X.beginPath();X.arc(lerp(a[0],b[0],k),lerp(a[1],b[1],k)+Math.sin(k*6+t*3)*6,8,0,7);X.fill();X.globalAlpha=1}}
const SAM={shirt:BLUE,cap:'#E5484D'};
const mug=(p,u)=>{X.save();X.translate(p[0],p[1]);X.fillStyle='#fff';X.strokeStyle=INK;X.lineWidth=7;rr(-17,-36,34,40,8);X.fill();X.stroke();X.beginPath();X.arc(18,-16,10,-1.4,1.4);X.stroke();X.restore()};
// ---------- background ----------
function bg(i,t){if(typeof HOOK_BG!=='undefined'&&HOOK_BG&&i==0)return;X.fillStyle=BGC[i];X.fillRect(0,0,W,H);const TWb=((typeof STY!=='undefined'&&STY.twist)||{}).bg||0;X.fillStyle='rgba(0,0,0,.06)';X.strokeStyle='rgba(0,0,0,.06)';X.lineWidth=2;
 if(TWb==0){for(let y=40;y<H;y+=48)for(let x=24;x<W;x+=48){X.beginPath();X.arc(x,y,2,0,7);X.fill()}}
 else if(TWb==1){for(let y=0;y<H;y+=64){X.beginPath();X.moveTo(0,y);X.lineTo(W,y);X.stroke()}for(let x=0;x<W;x+=64){X.beginPath();X.moveTo(x,0);X.lineTo(x,H);X.stroke()}}
 else if(TWb==2){X.lineWidth=14;X.strokeStyle='rgba(0,0,0,.035)';for(let k=-H;k<W+H;k+=70){X.beginPath();X.moveTo(k,0);X.lineTo(k+H*.6,H);X.stroke()}}
 else if(TWb==3){}
 else if(TWb==4){for(let r=120;r<1100;r+=110){X.beginPath();X.arc(360,samFloor*.55,r,0,7);X.stroke()}}
 else{for(let y=60;y<H;y+=96)for(let x=((y/96)%2?48:0)+0;x<W;x+=96){X.beginPath();X.arc(x,y,9,0,7);X.fill()}}
 // floor
 X.fillStyle='rgba(0,0,0,.07)';X.fillRect(0,samFloor,W,H-samFloor);X.fillStyle=INK;X.fillRect(0,samFloor-2,W,5)}
// captions
function words(i){return TL.lines[i].split(' ')}
function caption(t){if(window.NOCAP)return;let i=-1;for(let k=0;k<TL.starts.length;k++)if(t>=TL.starts[k]-.05)i=k;if(i<0)return;if(t>TL.starts[i]+TL.durs[i]+.4&&i==TL.starts.length-1)return;   // between lines the last chunk stays up, so a pause never shows an empty caption bar

 const ws=words(i);const tim=TL.wt[i].map(x=>TL.starts[i]+x);
 let cur=0;for(let k=0;k<ws.length;k++)if(t>=tim[k])cur=k;
 // chunks of ~3-4 words / <= 22 chars
 const ch=chunkWords(ws);
 const cc=ch.find(a=>a.includes(cur))||ch[0];
 const size=48;X.font=`900 ${size}px 'Noto Sans',sans-serif`;
 const parts=cc.map(k=>ws[k].toUpperCase());const widths=parts.map(p=>X.measureText(p+' ').width);const tw=widths.reduce((a,b)=>a+b,0)-X.measureText(' ').width;
 const y=1085;X.fillStyle='rgba(27,27,31,.94)';X.strokeStyle='rgba(255,255,255,.55)';X.lineWidth=3;rr(360-tw/2-28,y-46,tw+56,92,28);X.fill();X.stroke();
 let x=360-tw/2;cc.forEach((k,j)=>{X.textAlign='left';X.textBaseline='middle';X.fillStyle=k==cur?YEL:'#fff';X.font=`900 ${size}px 'Noto Sans',sans-serif`;X.fillText(parts[j],x,y+3);x+=widths[j]});}
const PXS=cv.width/720;window.renderAt=function(t){X.setTransform(PXS,0,0,PXS,0,0);window.TXB.length=0;
 let i=0;for(let k=0;k<sceneStart.length;k++)if(t>=sceneStart[k])i=k;
 const s0=sceneStart[i],s1=i+1<sceneStart.length?sceneStart[i+1]:END;const u=t-s0-0,d=s1-s0;
 bg(i,t);X.save();
 const zz=ZM[i],k_=eio((t-s0)/d),z=lerp(zz[0],zz[1],k_);X.translate(zz[2],zz[3]);X.scale(z,z);X.translate(-zz[2],-zz[3]);
 SC[i](u,t,d);X.restore();
 // transition pop-in flash
 const fi=cl(1-(t-s0)/.12);if(fi>0&&i>0){X.fillStyle=`rgba(244,239,230,${fi*.4})`;X.fillRect(0,0,W,H)}
 const fo=cl((t-(END-.5))/.5);
 caption(t);
 // progress bar
 X.fillStyle='rgba(0,0,0,.12)';X.fillRect(0,0,W,8);X.fillStyle=RED;X.fillRect(0,0,W*t/END,8);
 if(fo>0){X.fillStyle=`rgba(244,239,230,${fo})`;X.fillRect(0,0,W,H)}
};

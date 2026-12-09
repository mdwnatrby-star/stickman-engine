// Scene executor. NO fixed scene types: every scene is a free drawing spec written by the scene cell (scripts/scene_cell.py) and the look (palette, camera, figure colours) by the look cell (scripts/look_cell.py).
// This file only holds generic primitives (rect, circle, ellipse, line, poly, path, text, figure) with position, scale, rotation, alpha, timing and motion.
const samFloor=900;const mouthAt=t=>speaking(t)?envAt(t):0;
const WARN=[];window.WARN=WARN;
function fit(s,maxW,size,wt='800',mn=30){X.font=`${wt} ${size}px 'Noto Sans',sans-serif`;while(X.measureText(s).width>maxW&&size>mn)size-=4,X.font=`${wt} ${size}px 'Noto Sans',sans-serif`;if(X.measureText(s).width>maxW)WARN.push('text too wide: '+s);return size}
const STY=SPEC.style||{};STY.shirt=STY.shirt||BLUE;STY.cap=STY.cap||'#E5484D';
const WHO={shirt:STY.shirt,cap:STY.cap};
const TPL={};
const FNUM=(v,d,lo,hi)=>{v=Number(v);if(!isFinite(v))v=d;return Math.min(hi,Math.max(lo,v))};
const FCOL=(c,d)=>(typeof c==='string'&&/^(#[0-9a-fA-F]{3,8}|rgba?\([\d\s.,%]+\)|[a-zA-Z]{3,20})$/.test(c))?c:d;
const FPOSE=(p)=>{try{if(typeof p==='string'&&POSES[p])return pose(p);if(p&&typeof p==='object'){const o={};for(const k of['la','ra','ll','rl'])if(Array.isArray(p[k])&&p[k].length==2)o[k]=[FNUM(p[k][0],12,-360,360),FNUM(p[k][1],14,-180,180)];for(const k of['lean','tilt','bob'])if(p[k]!==undefined)o[k]=FNUM(p[k],0,-30,30);return pose('idle',o)}}catch(e){}return pose('idle')};
function freeEl(e,u,t,d,i){
 const k=e.k;const f=d>0?u/d:0;const t0=FNUM(e.t0,0,0,.95);if(f<t0)return;
 const aT=(f-t0)*d;const how=e.in||'pop';let sc=FNUM(e.s,1,.05,6),al=FNUM(e.a,1,0,1);
 if(how==='pop')sc*=Math.max(.01,popS(aT,0,.4));else if(how==='fade')al*=Math.min(1,aT/.4);else if(how==='grow')sc*=Math.min(1,.2+aT/.8);
 let x=FNUM(e.x,360,-200,920),y=FNUM(e.y,640,-200,1480);
 if(e.move&&Array.isArray(e.move.to)){const a=FNUM(e.move.f0,t0,0,1),b=FNUM(e.move.f1,1,0,1);const q=b>a?Math.min(1,Math.max(0,(f-a)/(b-a))):1;const qq=eio(q);x=lerp(x,FNUM(e.move.to[0],x,-200,920),qq);y=lerp(y,FNUM(e.move.to[1],y,-200,1480),qq)}
 if(e.bob){y+=Math.sin(u*FNUM(e.bob.speed,2.5,.2,8))*FNUM(e.bob.amp,8,0,60)}
 if(e.sway){x+=Math.sin(u*FNUM(e.sway.speed,2,.2,8))*FNUM(e.sway.amp,8,0,60)}
 let rot=FNUM(e.rot,0,-720,720)+(e.spin?u*FNUM(e.spin,30,-360,360):0);if(e.wiggle)rot+=Math.sin(u*FNUM(e.wiggle.speed,4,.2,12))*FNUM(e.wiggle.amp,8,0,45);
 if(e.pulse)sc*=1+Math.sin(u*FNUM(e.pulse.speed,3,.2,10))*FNUM(e.pulse.amp,.06,0,.4);
 const fill=FCOL(e.fill,null),stroke=FCOL(e.stroke,null),sw=FNUM(e.sw,6,0,40);
 X.save();X.globalAlpha=al;X.translate(x,y);X.rotate(D(rot));X.scale(sc,sc);X.lineCap='round';X.lineJoin='round';
 const paint=()=>{if(fill){X.fillStyle=fill;X.fill()}if(stroke&&sw>0){X.strokeStyle=stroke;X.lineWidth=sw;X.stroke()}};
 if(k==='figure'){X.restore();X.save();X.globalAlpha=al;const p=e.keys&&Array.isArray(e.keys)?act(aT,e.keys.slice(0,6).map(q=>[FNUM(q[0],0,0,20),FPOSE(q[1])])):FPOSE(e.pose);
  figure(x,y,sc*(e.flip?1:1),p,{shirt:FCOL(e.shirt,WHO.shirt),cap:e.nocap?null:FCOL(e.cap,WHO.cap),t,mouth:e.talk?mouthAt(t):0,expr:EXPR[e.expr]?e.expr:'neutral',gest:e.talk?.5:0,face:e.flip?-1:1,sweat:!!e.sweat});X.restore();return}
 if(k==='rect'){const w=FNUM(e.w,100,1,1400),h=FNUM(e.h,100,1,1500);rr(-w/2,-h/2,w,h,FNUM(e.r,0,0,400));paint()}
 else if(k==='circle'){X.beginPath();X.arc(0,0,FNUM(e.r,50,1,700),0,7);paint()}
 else if(k==='ellipse'){X.beginPath();X.ellipse(0,0,FNUM(e.w,100,1,1400)/2,FNUM(e.h,60,1,1500)/2,0,0,7);paint()}
 else if(k==='line'||k==='poly'){const P=Array.isArray(e.pts)?e.pts.slice(0,60).filter(q=>Array.isArray(q)&&q.length==2).map(q=>[FNUM(q[0],0,-1000,1000),FNUM(q[1],0,-1000,1000)]):[];if(P.length>=2){X.beginPath();X.moveTo(P[0][0],P[0][1]);for(let j=1;j<P.length;j++)X.lineTo(P[j][0],P[j][1]);if(k==='poly')X.closePath();paint()}}
 else if(k==='path'){try{const p2=new Path2D(String(e.d||'').slice(0,1500));if(fill){X.fillStyle=fill;X.fill(p2)}if(stroke&&sw>0){X.strokeStyle=stroke;X.lineWidth=sw;X.stroke(p2)}}catch(err){WARN.push('bad path')}}
 else if(k==='text'){const str=String(e.text||'').slice(0,40),sz=FNUM(e.size,48,14,200);const fz=fit(str,FNUM(e.maxw,640,60,700),sz);txt(str,0,0,fz,fill||INK,e.align==='left'?'left':e.align==='right'?'right':'center')}
 X.restore()}
Object.assign(TPL,{free(s,i){const els=Array.isArray(s.els)?s.els.slice(0,45):[];return (u,t,d)=>{
  const bg=s.bg;if(bg&&typeof bg==='object'&&bg.top){const g=X.createLinearGradient(0,0,0,H);g.addColorStop(0,FCOL(bg.top,'#EAF0FB'));g.addColorStop(1,FCOL(bg.bottom,'#F4EFE6'));X.fillStyle=g}else X.fillStyle=FCOL(bg,'#F4EFE6');X.fillRect(0,0,W,H);
  if(s.ground){X.fillStyle=FCOL(s.ground,'rgba(0,0,0,.10)');X.fillRect(0,samFloor,W,H-samFloor)}
  els.forEach((e,j)=>{try{freeEl(e,u,t,d,j)}catch(err){WARN.push('el '+j+' '+String(err).slice(0,40))}})}}});
const SC=SPEC.scenes.map((s,i)=>TPL.free(s,i));
const BGC=SPEC.scenes.map((s,i)=>(typeof STY.bg==='string'&&/^#[0-9a-fA-F]{3,8}$/.test(STY.bg))?STY.bg:'#F4EFE6');
const CAMS=[[1,1.05,360,600],[1.07,1,360,600],[1,1.08,110,600],[1,1.08,610,600],[1.06,1,360,500],[1.12,1,360,520],[1,1,360,640]];
const ZM=SPEC.scenes.map((s,i)=>CAMS[Math.max(0,Math.min(6,(Number(STY.cam)||0)|0))]);

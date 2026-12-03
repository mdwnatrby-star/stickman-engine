const SPEC={"title": "Emu War", "style": {"shirt": "#6c2cd2", "shirt2": "#b1a333", "cap": "#94d826", "accent": "#962b6d", "pal": 0}, "scenes": [{"type": "hook", "icon": "warning", "words": ["EMU", "WAR"]}, {"type": "story", "icon": "apple", "emotion": "worried", "tag": "THE PROBLEM"}, {"type": "stat", "value": "2", "unit": "", "label": "military culling attempts", "icon": "cross", "emotion": "surprised"}, {"type": "timeline", "labels": ["AFTER WWI", "1929", "LATE 1932"], "idx": 0, "icon": "cart", "tag": "THE SETUP"}, {"type": "timeline", "labels": ["AFTER WWI", "1929", "LATE 1932"], "idx": 1, "icon": "money", "tag": "PRESSURE BUILDS"}, {"type": "timeline", "labels": ["AFTER WWI", "1929", "LATE 1932"], "idx": 2, "icon": "warning", "tag": "ARMY DEPLOYED"}, {"type": "compare", "left": "Easy targets", "right": "Hard to kill", "licon": "cross", "ricon": "shield", "emotion": "surprised"}, {"type": "story", "icon": "screen", "emotion": "thinking", "tag": "THE TURN"}, {"type": "cta", "tag": "YOUR VERDICT", "word": "War or wildlife?"}]};
// Scene templates: turn a SPEC (script structure written by scripts/gen.py) into scene functions. No per-video drawing code.
// SPEC.scenes[i] = {type:'hook'|'story'|'title'|'step'|'cta', icon, emotion, tag, words[], num, word, n}
const samFloor=900;const mouthAt=t=>speaking(t)?envAt(t):0;
const WARN=[];window.WARN=WARN;
const EMO={worried:['shock','worried'],sad:['slump','sad'],happy:['presentR','happy'],angry:['crossed','angry'],surprised:['shock','surprised'],thinking:['thinking','thinking'],relieved:['thumbsup','relieved'],smug:['crossed','smug'],neutral:['idle','neutral']};
const ICONS=['lock','key','phone','money','clock','heart','warning','check','cross','shield','mail','cart','bulb','bed','water','apple','star','moon','screen'];
function icon(n,x,y,s,u,col=INK){X.save();X.translate(x,y);X.scale(s,s);X.lineWidth=14;X.lineCap='round';X.lineJoin='round';X.strokeStyle=col;X.fillStyle=col;
 const circ=(r,f)=>{X.beginPath();X.arc(0,0,r,0,7);f?X.fill():X.stroke()};
 switch(n){
 case 'lock':X.beginPath();X.arc(0,-40,42,Math.PI,0);X.stroke();rr(-66,-40,132,110,18);X.fill();X.fillStyle='#fff';X.beginPath();X.arc(0,10,13,0,7);X.fill();X.fillRect(-6,10,12,34);break;
 case 'key':key(-60,0,1.3,col);break;
 case 'phone':rr(-52,-95,104,190,18);X.fill();X.fillStyle='#fff';rr(-42,-78,84,150,8);X.fill();X.fillStyle=col;X.beginPath();X.arc(0,82,6,0,7);X.fill();break;
 case 'money':circ(80,1);txt('$',0,4,110,'#fff');break;
 case 'clock':clock(0,0,80,u*30,col,0,u);break;
 case 'heart':X.beginPath();X.moveTo(0,70);X.bezierCurveTo(-110,0,-70,-90,0,-35);X.bezierCurveTo(70,-90,110,0,0,70);X.fill();break;
 case 'warning':X.beginPath();X.moveTo(0,-85);X.lineTo(90,70);X.lineTo(-90,70);X.closePath();X.fillStyle=YEL;X.fill();X.stroke();txt('!',0,18,100,col);break;
 case 'check':circ(80,1);X.strokeStyle='#fff';X.beginPath();X.moveTo(-38,2);X.lineTo(-10,32);X.lineTo(42,-28);X.stroke();break;
 case 'cross':circ(80,1);X.strokeStyle='#fff';X.beginPath();X.moveTo(-34,-34);X.lineTo(34,34);X.moveTo(34,-34);X.lineTo(-34,34);X.stroke();break;
 case 'shield':X.beginPath();X.moveTo(0,-90);X.lineTo(78,-60);X.quadraticCurveTo(78,50,0,95);X.quadraticCurveTo(-78,50,-78,-60);X.closePath();X.fill();X.strokeStyle='#fff';X.beginPath();X.moveTo(-30,5);X.lineTo(-6,32);X.lineTo(36,-22);X.stroke();break;
 case 'mail':X.fillStyle='#fff';rr(-90,-60,180,120,14);X.fill();X.stroke();X.beginPath();X.moveTo(-90,-52);X.lineTo(0,18);X.lineTo(90,-52);X.stroke();break;
 case 'cart':X.beginPath();X.moveTo(-100,-70);X.lineTo(-70,-70);X.lineTo(-40,30);X.lineTo(70,30);X.lineTo(90,-40);X.lineTo(-62,-40);X.stroke();X.beginPath();X.arc(-30,66,13,0,7);X.arc(55,66,13,0,7);X.fill();break;
 case 'bulb':X.beginPath();X.arc(0,-25,60,0,7);X.fillStyle=YEL;X.fill();X.stroke();X.fillStyle=col;rr(-28,38,56,30,8);X.fill();rr(-20,72,40,14,6);X.fill();break;
 case 'bed':X.fillStyle=col;rr(-110,10,220,24,8);X.fill();X.fillRect(-110,-40,16,90);X.fillRect(94,10,16,50);X.fillStyle='#fff';rr(-90,-12,70,28,12);X.fill();X.fillStyle='#6C8CD5';rr(-20,-8,110,26,10);X.fill();break;
 case 'water':X.beginPath();X.moveTo(0,-90);X.bezierCurveTo(70,-10,80,30,0,80);X.bezierCurveTo(-80,30,-70,-10,0,-90);X.fillStyle='#3FA9F5';X.fill();break;
 case 'apple':X.fillStyle='#E5484D';X.beginPath();X.arc(-28,10,52,0,7);X.arc(28,10,52,0,7);X.fill();X.strokeStyle='#5a3b1f';X.beginPath();X.moveTo(0,-30);X.lineTo(8,-70);X.stroke();X.fillStyle='#2FA66A';X.beginPath();X.ellipse(32,-60,26,12,-.5,0,7);X.fill();break;
 case 'moon':X.fillStyle='#F6E7A6';circ(80,1);X.fillStyle='#17203a';X.beginPath();X.arc(36,-22,70,0,7);X.fill();break;
 case 'screen':X.fillStyle=col;rr(-100,-70,200,130,14);X.fill();X.fillStyle='#9FD3FF';rr(-88,-58,176,106,8);X.fill();X.fillStyle=col;rr(-30,60,60,22,6);X.fill();rr(-60,80,120,12,6);X.fill();break;
 default:X.beginPath();for(let i=0;i<10;i++){const r=i%2?40:90,a=i/10*Math.PI*2-Math.PI/2;X.lineTo(Math.cos(a)*r,Math.sin(a)*r)}X.closePath();X.fillStyle=YEL;X.fill();X.stroke()}
 X.restore()}
// tag that always fits the 720px frame
function ftag(s,x,y,u,t0,col,tc,size){X.font=`800 ${size}px 'Noto Sans',sans-serif`;let w=X.measureText(s).width+44;while(w>660&&size>26){size-=2;X.font=`800 ${size}px 'Noto Sans',sans-serif`;w=X.measureText(s).width+44}if(w>660)WARN.push('tag too wide: '+s);const xx=Math.min(Math.max(x,w/2+10),W-w/2-10);tag(s,xx,y,u,t0,col,tc,size)}
function fit(s,maxW,size,wt='800'){X.font=`${wt} ${size}px 'Noto Sans',sans-serif`;while(X.measureText(s).width>maxW&&size>30)size-=4,X.font=`${wt} ${size}px 'Noto Sans',sans-serif`;if(X.measureText(s).width>maxW)WARN.push('text too wide: '+s);return size}
const STY=SPEC.style||{shirt:BLUE,cap:'#E5484D',accent:GREEN,pal:0,shirt2:'#2FA66A'};
const WHO={shirt:STY.shirt,cap:STY.cap};const WHO2={shirt:STY.shirt2,cap:null};
function wrapT(s,n){const w=s.split(' '),o=[];let c='';w.forEach(x=>{if((c+' '+x).trim().length>n&&c){o.push(c);c=x}else c=(c+' '+x).trim()});if(c)o.push(c);return o}
const hero=(x,y,sc,p,t,o={})=>figure(x,y,sc,p,{...WHO,t,mouth:mouthAt(t),...o});
const TPL={
 hook(s,i){return (u,t,d)=>{X.fillStyle=YEL;X.fillRect(0,0,W,H);X.strokeStyle='rgba(0,0,0,.07)';X.lineWidth=18;for(let k=0;k<9;k++){X.beginPath();X.arc(360,420,120+k*70+((u*40)%70),0,7);X.stroke()}
  const k=popS(u,.05,.4);if(k>0){X.save();X.translate(360,300+Math.sin(u*3)*6);X.rotate(D(Math.sin(u*2.4)*6));X.scale(1.6*k,1.6*k);icon(s.icon,0,0,1,u);X.restore()}
  s.words.forEach((w,j)=>{const q=popS(u,.1+j*.4,.3);if(q>0){const sz=fit(w,640,j==s.words.length-1?100:120);X.save();X.translate(360+Math.sin(u*60)*Math.max(0,1-(u-.1-j*.4)*4)*8,620+j*135);X.scale(q,q);txt(w,0,0,sz,j==s.words.length-1?RED:'#15151c');X.restore()}});
  }},
 story(s,i){const L=i%2==0;return (u,t,d)=>{const e=EMO[s.emotion]||EMO.neutral;
  if(s.tag)ftag(s.tag,360,150,u,.3,INK,'#fff',46);
  const px=L?200:520,ix=L?520:200;
  const q=popS(u,.6,.5);if(q>0){icon(s.icon,ix,560+Math.sin(u*2)*8,1.5*q,u)}
  hero(px,samFloor,1.05,act(u,[[0,'idle'],[1.2,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.5,sweat:s.emotion=='worried'});}},
 title(s,i){return (u,t,d)=>{const k=popS(u,.1);X.save();X.translate(360,300);X.scale(k,k);txt(s.num,0,-60,220,STY.accent);txt(s.word,0,100,fit(s.word,640,100),INK);X.restore();
  hero(360,samFloor,1.0,act(u,[[0,'idle'],[.5,'cheer'],[2,'cheer']]),t,{expr:'happy',gest:.4});}},
 step(s,i){return (u,t,d)=>{const e=EMO[s.emotion]||EMO.happy;badge(String(s.n),100,150,u,.1);ftag(s.tag,430,150,u,.4,STY.accent,'#fff',48);
  const q=popS(u,.9,.5);if(q>0){X.save();X.translate(520,560);X.rotate(D(Math.sin(u*2)*3));icon(s.icon,0,0,1.6*q,u);X.restore()}
  hero(190,samFloor,1.0,act(u,[[0,'idle'],[1,'presentR'],[3,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.5});}},
 cta(s,i){return (u,t,d)=>{X.fillStyle='#17203a';X.fillRect(0,0,W,H);X.fillStyle='#fff';for(let k=0;k<30;k++){X.globalAlpha=.4+.4*Math.sin(u*2+k);X.beginPath();X.arc((k*97)%720,(k*53)%700,2.5,0,7);X.fill()}X.globalAlpha=1;
  X.fillStyle='#232d4d';X.fillRect(0,samFloor,W,H-samFloor);
  ftag(s.tag,360,230,u,.4,RED,'#fff',44);
  if(u>d-2.2){const k=popS(u,d-2.5,.5);X.save();X.translate(360,380);X.scale(k,k);txt(s.word,0,0,fit(s.word,640,84),'#fff');X.restore()}
  hero(360,samFloor,1.0,act(u,[[0,'idle'],[.6,'thumbsup'],[d,'thumbsup']]),t,{expr:'happy',gest:.4});}}};
Object.assign(TPL,{
 compare(s,i){return (u,t,d)=>{const e=EMO[s.emotion]||EMO.thinking;
  const q1=popS(u,.3,.4),q2=popS(u,Math.max(1.6,d*.42),.4);
  [[q1,20,'#F8D7D7','MYTH',s.left,s.licon,'cross',RED],[q2,370,'#D7F0DD','FACT',s.right,s.ricon,'check',GREEN]].forEach(([q,x,bgc,lab,txtS,ic,mark,col])=>{if(q<=0)return;X.save();X.translate(x+165,420);X.scale(q,q);X.fillStyle=bgc;rr(-165,-250,330,520,28);X.fill();txt(lab,0,-205,44,col);icon(ic,0,-60,1.0,u);
   wrapT(txtS,13).slice(0,3).forEach((l,k)=>{const sz=fit(l,300,42);txt(l,0,70+k*52,sz,INK)});icon(mark,110,-200,.45,u);X.restore()});
  hero(360,samFloor,.85,act(u,[[0,'idle'],[1,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.5});}},
 stat(s,i){return (u,t,d)=>{X.fillStyle='#17304f';X.fillRect(0,0,W,H);X.fillStyle='rgba(255,255,255,.06)';for(let k=0;k<8;k++)X.fillRect(0,100+k*110,W,3);
  const q=popS(u,.2,.4);const num=/^[\d.]+$/.test(s.value);const v=num?(parseFloat(s.value)*eio(cl((u-.4)/1.6))).toFixed(s.value.includes('.')?1:0):s.value;
  if(q>0){icon(s.icon,360,230+Math.sin(u*2)*6,1.1*q,u,'#fff');X.save();X.translate(360,520);X.scale(q,q);txt(v+(s.unit||''),0,0,fit(v+(s.unit||''),640,200),YEL);X.restore();
   wrapT(s.label,22).slice(0,2).forEach((l,k)=>txt(l,360,640+k*60,fit(l,660,52),'#fff'))}
  const e=EMO[s.emotion]||EMO.surprised;hero(360,samFloor+30,.5,act(u,[[0,'idle'],[1.5,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.4});}},
 timeline(s,i){return (u,t,d)=>{const n=s.labels.length;ftag(s.tag,360,130,u,.2,INK,'#fff',44);
  const xs=s.labels.map((_,k)=>n==1?360:100+k*(520/(n-1)));X.strokeStyle=INK;X.lineWidth=10;X.beginPath();X.moveTo(xs[0],400);X.lineTo(xs[n-1],400);X.stroke();
  xs.forEach((x,k)=>{const on=k<=s.idx;const q=k==s.idx?popS(u,.3,.4):1;X.save();X.translate(x,400);X.scale(on?q:1,on?q:1);X.fillStyle=on?STY.accent:'#fff';X.strokeStyle=INK;X.lineWidth=8;X.beginPath();X.arc(0,0,30,0,7);X.fill();X.stroke();txt(String(k+1),0,2,36,on?'#fff':INK);X.restore();
   if(on){const l=wrapT(s.labels[k],11).slice(0,2);l.forEach((w,j)=>txt(w,Math.min(Math.max(x,70),650),462+j*38,fit(w,150,30),INK))}});
  const q=popS(u,.5,.5);if(q>0)icon(s.icon,360,250,1.0*q,u);
  hero(360,samFloor,.95,act(u,[[0,'idle'],[1,'presentR'],[d,'presentR']]),t,{expr:'happy',gest:.5});}},
 duo(s,i){return (u,t,d)=>{if(s.tag)ftag(s.tag,360,140,u,.3,INK,'#fff',44);const a=s.speaker!='b';
  const e=EMO[s.emotion]||EMO.neutral,r=EMO[s.react]||EMO.worried;
  const q=popS(u,.6,.5);if(q>0)icon(s.icon,360,420,1.2*q,u);
  hero(150,samFloor,.95,act(u,[[0,'idle'],[1,a?e[0]:r[0]],[d,a?e[0]:r[0]]]),t,{expr:a?e[1]:r[1],gest:a?.5:0,mouth:a?mouthAt(t):0});
  figure(570,samFloor,.95,act(u,[[0,'idle'],[1,a?r[0]:e[0]],[d,a?r[0]:e[0]]]),{...WHO2,t,mouth:a?0:mouthAt(t),expr:a?r[1]:e[1],gest:a?0:.5,face:-1});}}
});
const SC=SPEC.scenes.map((s,i)=>TPL[s.type](s,i));
const PAL=[['#F4EFE6','#FBEDE4','#EAF6EC','#EAF0FB','#F8E4E4','#EEF4EC'],['#E8F1F8','#EEF0FB','#F3EAF8','#E6F6F2','#F9F1E3','#EAF2E4'],['#FFF3E0','#FDE9E4','#EDE7F6','#E0F2F1','#FFF8E1','#E3F2FD']][STY.pal%3];
const BGC=SPEC.scenes.map((s,i)=>s.type=='cta'?'#17203a':s.type=='stat'?'#17304f':PAL[i%6]);
const HOOK_BG=true;
const ZM=SPEC.scenes.map(()=>[1,1.05,360,600]);

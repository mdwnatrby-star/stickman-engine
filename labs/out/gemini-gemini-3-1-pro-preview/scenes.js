const SPEC={"title": "lab", "style": {"title": "lab", "shirt": "#2F6FE4", "cap": "#E5484D", "accent": "#2FA66A", "pal": 0, "shirt2": "#2FA66A"}, "scenes": [{"type": "free", "bg": "#F4EFE6", "els": [{"k": "text", "x": 360, "y": 500, "text": "NO SCENE", "size": 60, "fill": "#C0392B"}]}, {"type": "free", "bg": "#F4EFE6", "els": [{"k": "text", "x": 360, "y": 500, "text": "NO SCENE", "size": 60, "fill": "#C0392B"}]}, {"type": "free", "bg": "#F4EFE6", "els": [{"k": "text", "x": 360, "y": 500, "text": "NO SCENE", "size": 60, "fill": "#C0392B"}]}]};
// Scene templates: turn a SPEC (script structure written by scripts/gen.py) into scene functions. No per-video drawing code.
// SPEC.scenes[i] = {type:'hook'|'story'|'title'|'step'|'cta', icon, emotion, tag, words[], num, word, n}
const samFloor=900;const mouthAt=t=>speaking(t)?envAt(t):0;
const WARN=[];window.WARN=WARN;
const EMO={worried:['shock','worried'],sad:['slump','sad'],happy:['presentR','happy'],angry:['crossed','angry'],surprised:['shock','surprised'],thinking:['thinking','thinking'],relieved:['thumbsup','relieved'],smug:['crossed','smug'],neutral:['idle','neutral']};
const ICONS=['brain','eye','lock','key','phone','money','clock','heart','warning','check','cross','shield','mail','cart','bulb','bed','water','apple','star','moon','screen','globe','flag','bird','tree','fire','book','crown','ship','rocket','atom','sun','cloud','house','car','plane','people','magnifier','map','hourglass','bolt','mountain','paw','fish','flower','tank'];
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
 case 'globe':circ(80,0);X.beginPath();X.ellipse(0,0,36,80,0,0,7);X.stroke();X.beginPath();X.moveTo(-80,0);X.lineTo(80,0);X.moveTo(-68,-40);X.lineTo(68,-40);X.moveTo(-68,40);X.lineTo(68,40);X.stroke();break;
 case 'flag':X.beginPath();X.moveTo(-60,90);X.lineTo(-60,-85);X.stroke();X.fillStyle=RED;X.beginPath();X.moveTo(-60,-85);X.lineTo(80,-60);X.lineTo(-60,-20);X.closePath();X.fill();break;
 case 'bird':X.beginPath();X.ellipse(0,10,60,42,0,0,7);X.fill();X.beginPath();X.arc(55,-30,26,0,7);X.fill();X.fillStyle=YEL;X.beginPath();X.moveTo(78,-34);X.lineTo(115,-24);X.lineTo(78,-18);X.fill();X.fillStyle=col;X.beginPath();X.moveTo(-55,5);X.lineTo(-110,-30);X.lineTo(-60,25);X.fill();X.beginPath();X.moveTo(-10,50);X.lineTo(-10,95);X.moveTo(25,50);X.lineTo(25,95);X.stroke();break;
 case 'tree':X.fillStyle='#6b4a3a';X.fillRect(-14,10,28,80);X.fillStyle='#2FA66A';X.beginPath();X.arc(0,-30,66,0,7);X.arc(-40,10,46,0,7);X.arc(40,10,46,0,7);X.fill();break;
 case 'fire':X.fillStyle='#FF6B2C';X.beginPath();X.moveTo(0,-95);X.bezierCurveTo(70,-20,85,30,40,70);X.bezierCurveTo(10,95,-60,85,-60,30);X.bezierCurveTo(-60,-5,-20,-30,0,-95);X.fill();X.fillStyle=YEL;X.beginPath();X.moveTo(0,-20);X.bezierCurveTo(35,20,35,55,5,70);X.bezierCurveTo(-30,60,-30,20,0,-20);X.fill();break;
 case 'book':X.fillStyle='#3D5A99';rr(-85,-65,170,130,10);X.fill();X.fillStyle='#fff';rr(-70,-52,65,104,6);X.fill();rr(5,-52,65,104,6);X.fill();break;
 case 'crown':X.fillStyle=YEL;X.beginPath();X.moveTo(-85,50);X.lineTo(-95,-50);X.lineTo(-40,0);X.lineTo(0,-70);X.lineTo(40,0);X.lineTo(95,-50);X.lineTo(85,50);X.closePath();X.fill();X.stroke();break;
 case 'ship':X.fillStyle=col;X.beginPath();X.moveTo(-100,20);X.lineTo(100,20);X.lineTo(70,70);X.lineTo(-70,70);X.closePath();X.fill();X.fillRect(-4,-80,8,100);X.fillStyle='#fff';X.beginPath();X.moveTo(8,-75);X.lineTo(70,10);X.lineTo(8,10);X.closePath();X.fill();X.stroke();break;
 case 'rocket':X.fillStyle='#E4E4EA';X.beginPath();X.moveTo(0,-100);X.bezierCurveTo(50,-50,50,30,30,70);X.lineTo(-30,70);X.bezierCurveTo(-50,30,-50,-50,0,-100);X.fill();X.stroke();X.fillStyle=RED;X.beginPath();X.moveTo(30,40);X.lineTo(70,85);X.lineTo(30,70);X.fill();X.beginPath();X.moveTo(-30,40);X.lineTo(-70,85);X.lineTo(-30,70);X.fill();X.fillStyle='#3FA9F5';X.beginPath();X.arc(0,-20,16,0,7);X.fill();break;
 case 'atom':X.lineWidth=8;for(let k=0;k<3;k++){X.save();X.rotate(k*Math.PI/3);X.beginPath();X.ellipse(0,0,90,32,0,0,7);X.stroke();X.restore()}circ(14,1);break;
 case 'sun':X.fillStyle=YEL;circ(46,1);for(let k=0;k<10;k++){const a=k/10*Math.PI*2;X.beginPath();X.moveTo(Math.cos(a)*65,Math.sin(a)*65);X.lineTo(Math.cos(a)*92,Math.sin(a)*92);X.strokeStyle=YEL;X.stroke()}break;
 case 'cloud':X.fillStyle='#CFE3F5';X.beginPath();X.arc(-40,10,40,0,7);X.arc(5,-15,52,0,7);X.arc(50,15,38,0,7);X.fill();X.fillRect(-40,10,90,38);break;
 case 'house':X.fillStyle='#E8B77A';X.fillRect(-70,-10,140,90);X.fillStyle=RED;X.beginPath();X.moveTo(-90,-10);X.lineTo(0,-85);X.lineTo(90,-10);X.fill();X.fillStyle='#6b4a3a';X.fillRect(-18,30,36,50);break;
 case 'car':X.fillStyle=RED;rr(-100,-5,200,55,16);X.fill();X.beginPath();X.moveTo(-60,-5);X.lineTo(-35,-50);X.lineTo(45,-50);X.lineTo(75,-5);X.fill();X.fillStyle=col;X.beginPath();X.arc(-55,55,22,0,7);X.arc(55,55,22,0,7);X.fill();break;
 case 'plane':X.fillStyle=col;X.beginPath();X.ellipse(0,0,100,20,0,0,7);X.fill();X.beginPath();X.moveTo(-10,0);X.lineTo(-45,-80);X.lineTo(-20,-80);X.lineTo(30,0);X.fill();X.beginPath();X.moveTo(-10,0);X.lineTo(-45,80);X.lineTo(-20,80);X.lineTo(30,0);X.fill();X.beginPath();X.moveTo(-90,0);X.lineTo(-110,-35);X.lineTo(-80,0);X.fill();break;
 case 'people':for(const [dx,sc] of [[-55,.8],[55,.8],[0,1]]){X.save();X.translate(dx,0);X.scale(sc,sc);X.beginPath();X.arc(0,-45,22,0,7);X.fill();X.beginPath();X.moveTo(-34,70);X.quadraticCurveTo(-34,0,0,0);X.quadraticCurveTo(34,0,34,70);X.closePath();X.fill();X.restore()}break;
 case 'magnifier':X.beginPath();X.arc(-18,-18,52,0,7);X.stroke();X.beginPath();X.moveTo(20,20);X.lineTo(80,80);X.lineWidth=22;X.stroke();break;
 case 'map':X.fillStyle='#F2E3B8';X.beginPath();X.moveTo(-95,-60);X.lineTo(-32,-45);X.lineTo(32,-60);X.lineTo(95,-45);X.lineTo(95,60);X.lineTo(32,45);X.lineTo(-32,60);X.lineTo(-95,45);X.closePath();X.fill();X.stroke();X.fillStyle=RED;X.beginPath();X.arc(20,-5,14,0,7);X.fill();break;
 case 'hourglass':X.fillStyle=YEL;X.beginPath();X.moveTo(-55,-85);X.lineTo(55,-85);X.lineTo(8,0);X.lineTo(55,85);X.lineTo(-55,85);X.lineTo(-8,0);X.closePath();X.fill();X.stroke();break;
 case 'bolt':X.fillStyle=YEL;X.beginPath();X.moveTo(20,-95);X.lineTo(-50,10);X.lineTo(-5,10);X.lineTo(-25,95);X.lineTo(55,-18);X.lineTo(8,-18);X.closePath();X.fill();X.stroke();break;
 case 'mountain':X.fillStyle='#8896A8';X.beginPath();X.moveTo(-110,80);X.lineTo(-30,-70);X.lineTo(30,20);X.lineTo(60,-30);X.lineTo(110,80);X.closePath();X.fill();X.fillStyle='#fff';X.beginPath();X.moveTo(-30,-70);X.lineTo(-52,-30);X.lineTo(-30,-42);X.lineTo(-10,-30);X.closePath();X.fill();break;
 case 'paw':X.beginPath();X.ellipse(0,35,48,38,0,0,7);X.fill();for(const [dx,dy] of [[-58,-18],[-20,-52],[20,-52],[58,-18]]){X.beginPath();X.ellipse(dx,dy,16,22,0,0,7);X.fill()}break;
 case 'fish':X.fillStyle='#3FA9F5';X.beginPath();X.ellipse(-10,0,70,42,0,0,7);X.fill();X.beginPath();X.moveTo(55,0);X.lineTo(105,-40);X.lineTo(105,40);X.fill();X.fillStyle='#fff';X.beginPath();X.arc(-45,-8,9,0,7);X.fill();break;
 case 'flower':X.fillStyle='#FF7BAC';for(let k=0;k<6;k++){const a=k/6*Math.PI*2;X.beginPath();X.arc(Math.cos(a)*42,-20+Math.sin(a)*42,28,0,7);X.fill()}X.fillStyle=YEL;X.beginPath();X.arc(0,-20,24,0,7);X.fill();X.strokeStyle='#2FA66A';X.beginPath();X.moveTo(0,10);X.lineTo(0,90);X.stroke();break;
 case 'tank':X.fillStyle='#6B7A5A';rr(-90,10,180,50,25);X.fill();rr(-50,-30,100,45,12);X.fill();X.fillRect(40,-18,70,12);X.fillStyle=col;X.beginPath();for(let k=0;k<4;k++){X.arc(-60+k*40,36,10,0,7);X.closePath()}X.fill();break;
 case 'star':X.beginPath();for(let i=0;i<10;i++){const r=i%2?40:90,a=i/10*Math.PI*2-Math.PI/2;X.lineTo(Math.cos(a)*r,Math.sin(a)*r)}X.closePath();X.fillStyle=YEL;X.fill();X.stroke();break;
 case 'brain':X.fillStyle='#F4A6B8';[[-34,-12,52],[34,-12,52],[0,30,46]].forEach(([a,b,r])=>{X.beginPath();X.arc(a,b,r,0,7);X.fill();X.stroke()});X.beginPath();X.moveTo(0,-60);X.lineTo(0,40);X.stroke();break;
 case 'eye':X.beginPath();X.moveTo(-100,0);X.quadraticCurveTo(0,-110,100,0);X.quadraticCurveTo(0,110,-100,0);X.fillStyle='#fff';X.fill();X.stroke();X.beginPath();X.arc(0,0,34,0,7);X.fillStyle=col;X.fill();break;
 default:break}
 X.restore()}
// tag that always fits the 720px frame
function ftag(s,x,y,u,t0,col,tc,size){X.font=`800 ${size}px 'Noto Sans',sans-serif`;let w=X.measureText(s).width+44;while(w>660&&size>26){size-=2;X.font=`800 ${size}px 'Noto Sans',sans-serif`;w=X.measureText(s).width+44}if(w>660)WARN.push('tag too wide: '+s);const xx=Math.min(Math.max(x,w/2+10),W-w/2-10);tag(s,xx,y,u,t0,col,tc,size)}
function keycard(s,x,y,sc,u){if(!s)return;X.save();X.translate(x,y);X.scale(sc,sc);X.fillStyle='#fff';rr(-170,-110,340,220,28);X.fill();X.strokeStyle=INK;X.lineWidth=8;X.stroke();const L=wrapT(String(s).toUpperCase(),11).slice(0,3);L.forEach((l,k)=>{const z=fit(l,300,60,'800',22);txt(l,0,(k-(L.length-1)/2)*66+18,z,INK)});X.restore()}
function ico(s,x,y,sc,u,col){if(!s.icon||s.icon==='none')return keycard(s.key,x,y,sc*.7,u);icon(s.icon,x,y,sc,u,col)}
function fit(s,maxW,size,wt='800',mn=30){X.font=`${wt} ${size}px 'Noto Sans',sans-serif`;while(X.measureText(s).width>maxW&&size>mn)size-=4,X.font=`${wt} ${size}px 'Noto Sans',sans-serif`;if(X.measureText(s).width>maxW)WARN.push('text too wide: '+s);return size}
const STY=SPEC.style||{shirt:BLUE,cap:'#E5484D',accent:GREEN,pal:0,shirt2:'#2FA66A'};
const WHO={shirt:STY.shirt,cap:STY.cap};const WHO2={shirt:STY.shirt2,cap:null};
function wrapT(s,n){const w=s.split(' '),o=[];let c='';w.forEach(x=>{if((c+' '+x).trim().length>n&&c){o.push(c);c=x}else c=(c+' '+x).trim()});if(c)o.push(c);return o}
const hero=(x,y,sc,p,t,o={})=>figure(x,y,sc,p,{...WHO,t,mouth:mouthAt(t),...o});
const TPL={
 hook(s,i){return (u,t,d)=>{X.fillStyle=YEL;X.fillRect(0,0,W,H);X.strokeStyle='rgba(0,0,0,.07)';X.lineWidth=18;for(let k=0;k<9;k++){X.beginPath();X.arc(360,640,120+k*70+((u*40)%70),0,7);X.stroke()}
  s.words.forEach((w,j)=>{const q=Math.max(.7,popS(u,.05+j*.25,.3));if(q>0){const sz=fit(w,640,j==s.words.length-1?100:120);X.save();X.translate(360+Math.sin(u*60)*Math.max(0,1-(u-.1-j*.4)*4)*8,190+j*135);X.scale(q,q);txt(w,0,0,sz,j==s.words.length-1?RED:'#15151c');X.restore()}});
  const k=Math.max(.6,popS(u,.05,.4));if(k>0&&s.icon&&s.icon!=='none'){X.save();X.translate(540,560+Math.sin(u*3)*6);X.rotate(D(Math.sin(u*2.4)*6));X.scale(1.2*k,1.2*k);icon(s.icon,0,0,1,u);X.restore()}
  hero(s.icon&&s.icon!=='none'?230:360,samFloor,1.05,act(u,[[0,'idle'],[.6,'shock'],[d,'shock']]),t,{expr:'surprised',gest:.5});
  }},
 story(s,i){const L=i%2==0;return (u,t,d)=>{const e=EMO[s.emotion]||EMO.neutral;
  if(s.tag)ftag(s.tag,360,150,u,.3,INK,'#fff',46);
  const px=L?200:520,ix=L?520:200;
  const q=popS(u,.6,.5);if(q>0){ico(s,ix,560+Math.sin(u*2)*8,1.5*q,u)}
  hero(px,samFloor,1.05,act(u,[[0,'idle'],[1.2,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.5,sweat:s.emotion=='worried'});}},
 title(s,i){return (u,t,d)=>{const k=popS(u,.1);X.save();X.translate(360,300);X.scale(k,k);txt(s.num,0,-60,220,STY.accent);txt(s.word,0,100,fit(s.word,640,100),INK);X.restore();
  hero(360,samFloor,1.0,act(u,[[0,'idle'],[.5,'cheer'],[2,'cheer']]),t,{expr:'happy',gest:.4});}},
 step(s,i){return (u,t,d)=>{const e=EMO[s.emotion]||EMO.happy;badge(String(s.n),100,150,u,.1);ftag(s.tag,430,150,u,.4,STY.accent,'#fff',48);
  const q=popS(u,.9,.5);if(q>0){X.save();X.translate(520,560);X.rotate(D(Math.sin(u*2)*3));ico(s,0,0,1.6*q,u);X.restore()}
  hero(190,samFloor,1.0,act(u,[[0,'idle'],[1,'presentR'],[3,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.5});}},
 cta(s,i){return (u,t,d)=>{X.fillStyle='#17203a';X.fillRect(0,0,W,H);X.fillStyle='#fff';for(let k=0;k<30;k++){X.globalAlpha=.4+.4*Math.sin(u*2+k);X.beginPath();X.arc((k*97)%720,(k*53)%700,2.5,0,7);X.fill()}X.globalAlpha=1;
  X.fillStyle='#232d4d';X.fillRect(0,samFloor,W,H-samFloor);
  const wl=s.word.length>13?wrapT(s.word,13).slice(0,2):[s.word];ftag(s.tag,360,wl.length>1?185:230,u,.4,RED,'#fff',44);
  {const p0=Math.min(d-2.5,d*.3);const k=popS(u,p0,.5);X.save();X.translate(360,320);X.scale(k,k);wl.forEach((l,j)=>txt(l,0,wl.length>1?j*80-40:0,fit(l,640,wl.length>1?72:84),'#fff'));X.restore()}
  hero(360,samFloor,1.15,act(u,[[0,'idle'],[.6,'thumbsup'],[d,'thumbsup']]),t,{expr:'happy',gest:.4});}}};
Object.assign(TPL,{
 compare(s,i){return (u,t,d)=>{const e=EMO[s.emotion]||EMO.thinking;
  const q1=popS(u,.3,.4),q2=popS(u,Math.min(1.1,d*.3),.4);
  [[q1,20,'#F8D7D7','MYTH',s.left,s.licon,'cross',RED],[q2,370,'#D7F0DD','FACT',s.right,s.ricon,'check',GREEN]].forEach(([q,x,bgc,lab,txtS,ic,mark,col])=>{if(q<=0)return;X.save();X.translate(x+165,340);X.scale(q,q);X.fillStyle=bgc;rr(-165,-225,330,450,28);X.fill();txt(lab,0,-182,44,col);icon(ic,0,-50,.9,u);
   wrapT(txtS,13).slice(0,3).forEach((l,k)=>{const sz=fit(l,300,42);txt(l,0,52+k*50,sz,INK)});icon(mark,110,-182,.45,u);X.restore()});
  hero(360,samFloor,.74,act(u,[[0,'idle'],[1,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.5});}},
 stat(s,i){return (u,t,d)=>{X.fillStyle='#17304f';X.fillRect(0,0,W,H);X.fillStyle='rgba(255,255,255,.06)';for(let k=0;k<8;k++)X.fillRect(0,100+k*110,W,3);
  const q=popS(u,.2,.4);const num=/^[\d.]+$/.test(s.value);const v=num?(parseFloat(s.value)*(.6+.4*eio(cl((u-.4)/1.6)))).toFixed(s.value.includes('.')?1:0):s.value;
  if(q>0){ico(s,360,140+Math.sin(u*2)*6,.8*q,u,YEL);X.save();X.translate(360,330);X.scale(q,q);{const vs=(/^[\d.,]+$/.test(v)&&!v.includes(',')&&Math.abs(parseFloat(v))>=1000&&!(/^\d{4}$/.test(v)&&+v<=2100&&!s.unit)?Number(v).toLocaleString('en-US'):v)+(s.unit||'');txt(vs,0,0,fit(vs,640,200),YEL)};X.restore();
   wrapT(s.label,22).slice(0,2).forEach((l,k)=>txt(l,360,445+k*58,fit(l,660,50),'#fff'))}
  const e=EMO[s.emotion]||EMO.surprised;hero(360,samFloor,1.0,act(u,[[0,'idle'],[1.5,e[0]],[d,e[0]]]),t,{expr:e[1],gest:.4});}},
 timeline(s,i){return (u,t,d)=>{const n=s.labels.length;ftag(s.tag,360,130,u,.2,INK,'#fff',44);
  const xs=s.labels.map((_,k)=>n==1?360:100+k*(520/(n-1)));X.strokeStyle=INK;X.lineWidth=10;X.beginPath();X.moveTo(xs[0],400);X.lineTo(xs[n-1],400);X.stroke();
  xs.forEach((x,k)=>{const on=k<=s.idx;const q=k==s.idx?popS(u,.3,.4):1;X.save();X.translate(x,400);X.scale(on?q:1,on?q:1);X.fillStyle=on?STY.accent:'#fff';X.strokeStyle=INK;X.lineWidth=8;X.beginPath();X.arc(0,0,30,0,7);X.fill();X.stroke();txt(String(k+1),0,2,36,on?'#fff':INK);X.restore();
   if(k==s.idx){const l=wrapT(s.labels[k],10).slice(0,2);l.forEach((w,j)=>txt(w,Math.min(Math.max(x,130),590),470+j*40,fit(w,250,34,'800',18),INK))}});
  const q=popS(u,.5,.5);if(q>0)ico(s,360,250,1.0*q,u);
  hero(360,samFloor,.95,act(u,[[0,'idle'],[1,'presentR'],[d,'presentR']]),t,{expr:'happy',gest:.5});}},
 duo(s,i){return (u,t,d)=>{if(s.tag)ftag(s.tag,360,140,u,.3,INK,'#fff',44);const a=s.speaker!='b';
  const e=EMO[s.emotion]||EMO.neutral,r=EMO[s.react]||EMO.worried;
  const q=popS(u,.6,.5);if(q>0)ico(s,360,420,1.2*q,u);
  hero(150,samFloor,.95,act(u,[[0,'idle'],[1,a?e[0]:r[0]],[d,a?e[0]:r[0]]]),t,{expr:a?e[1]:r[1],gest:a?.5:0,mouth:a?mouthAt(t):0});
  figure(570,samFloor,.95,act(u,[[0,'idle'],[1,a?r[0]:e[0]],[d,a?r[0]:e[0]]]),{...WHO2,t,mouth:a?0:mouthAt(t),expr:a?r[1]:e[1],gest:a?0:.5,face:-1});}}
});

// ---- FREE SCENE: the scene cell (an LLM) draws each line itself; the engine only executes the spec. No fixed layout. ----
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
const SC=SPEC.scenes.map((s,i)=>TPL[s.type](s,i));
const PAL=[['#F4EFE6','#FBEDE4','#EAF6EC','#EAF0FB','#F8E4E4','#EEF4EC'],['#E8F1F8','#EEF0FB','#F3EAF8','#E6F6F2','#F9F1E3','#EAF2E4'],['#FFF3E0','#FDE9E4','#EDE7F6','#E0F2F1','#FFF8E1','#E3F2FD']][STY.pal%3];
const BGC=SPEC.scenes.map((s,i)=>s.type=='cta'?'#17203a':s.type=='stat'?'#17304f':PAL[i%6]);
const HOOK_BG=true;
const TWm=STY.twist?STY.twist.cam:0;   // camera move for this video, drawn from the seed: [zoom from, zoom to, pivot x, pivot y]
const ZM=SPEC.scenes.map((s,i)=>[[1,1.05,360,600],[1.07,1,360,600],[1,1.08,110,600],[1,1.08,610,600],i%2?[1.06,1,360,500]:[1,1.06,360,700],[1.12,1,360,520]][TWm]);

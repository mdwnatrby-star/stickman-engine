const HOOK_BG=true;
// ---------- scenes ----------
const mouthAt=t=>speaking(t)?envAt(t):0;
const samFloor=900;
const SC=[
/*0 hook*/(u,t,d)=>{
 X.fillStyle='#15151c';X.fillRect(0,-50,W,H+100);
 X.fillStyle='rgba(255,255,255,.05)';for(let y=40;y<H;y+=48)for(let x=24;x<W;x+=48){X.beginPath();X.arc(x,y,2,0,7);X.fill()}
 // alert triangle pulse + SMS slam in first 2s
 const k0=popS(u,.05,.35),pl=1+Math.sin(u*10)*.04;
 X.save();X.translate(360,330);X.scale(k0*pl,k0*pl);X.fillStyle=RED;X.beginPath();X.moveTo(0,-170);X.lineTo(170,120);X.lineTo(-170,120);X.closePath();X.fill();txt('!',0,20,190,'#fff');X.restore();
 const sh=u<.5?Math.sin(u*90)*(1-u*2)*14:0;
 if(u>.35){const k=eob((u-.35)/.4);X.save();X.translate(360+sh,640-(1-k)*500);X.rotate(D(-3));X.fillStyle='#fff';rr(-290,-80,580,170,26);X.fill();X.fillStyle=BLUE;rr(-290,-80,580,52,26);X.fill();X.fillRect(-290,-50,580,22);txt('YourBank',-260,-54,28,'#fff','left');txt('ACCOUNT LOCKED. Verify now.',0,36,34,INK);X.restore()}
 if(u>.9){const k=popS(u,.9,.3);X.save();X.translate(360,820);X.scale(k,k);txt('ONE TEXT.',0,0,110,'#fff');X.restore()}
 if(u>1.9){const k=popS(u,1.9,.3);X.save();X.translate(360+Math.sin(u*70)*Math.max(0,1-(u-1.9)*3)*14,830);X.scale(k,k);X.fillStyle='#15151c';X.fillRect(-340,-90,680,180);txt('$4,000',0,0,170,RED);X.restore()}
 if(u>1.9&&u<2.2){X.fillStyle=`rgba(255,255,255,${(2.2-u)*2.5})`;X.fillRect(0,0,W,H)}
 if(u>2.9){const c=Math.min(11,Math.floor((u-2.9)*7.5));tag('00:'+String(c).padStart(2,'0'),360,980,u,2.9,RED,'#fff',60)}
},
/*1 meet Sam*/(u,t,d)=>{
 // table
 X.fillStyle='#C9A77A';rr(430,700,260,22,6);X.fill();X.fillRect(450,722,16,180);X.fillRect(654,722,16,180);
 // phone on table with buzz
 const bz=u>2.4?Math.sin(u*80)*5*Math.max(0,1-((u-2.4)%1.2)*1.6):0;
 X.save();X.translate(560+bz,692);X.fillStyle=INK;rr(-44,-14,88,16,6);X.fill();X.restore();
 X.fillStyle='#E9EDF5';X.save();X.translate(560+bz,680);rr(-40,-70,80,64,10);X.fill();X.restore();
 if(u>2.4){const k=popS(u,2.4);X.save();X.translate(560,560);X.scale(k,k);X.fillStyle=RED;X.beginPath();X.arc(0,0,40,0,7);X.fill();txt('!',0,3,60,'#fff');X.restore();
  for(let i=0;i<3;i++){X.strokeStyle=RED;X.lineWidth=5;X.globalAlpha=.7;X.beginPath();X.arc(560,690,70+i*22+Math.sin(u*14)*4,-2.2,-.9);X.stroke();X.globalAlpha=1}}
 const wk=u<1.5;const x=wk?lerp(-80,250,eoc(u/1.5)):250;const ph=u*9;
 let pose;
 if(wk){pose=P({prof:1,face:1,lean:4,la:[Math.sin(ph)*30,10],ra:[-Math.sin(ph)*30,10],ll:[-Math.sin(ph)*28,0],rl:[Math.sin(ph)*28,0],bob:Math.abs(Math.cos(ph))*-5})}
 else{const sip=u>1.9&&u<2.4?1:0;pose=seq(u,[[1.5,P({prof:1,ra:[40,60]})],[1.9,P({prof:1,ra:[50,140],tilt:-6})],[2.3,P({prof:1,ra:[50,140],tilt:-6})],[2.5,P({prof:1,ra:[30,40],brow:.6,tilt:8})],[3.2,P({prof:1,ra:[30,40],brow:.6,tilt:8})]])}
 const j=figure(x,samFloor,1,pose,{...SAM,t:u+t*0,mouth:mouthAt(t)});
 mug(j.hR,u)
},
/*2 sms*/(u,t,d)=>{
 const ph=phone(400,520,420,700,0);
 X.fillStyle=BLUE;X.fillRect(-210,-350,420,110);X.restore?0:0;
 ph.end();
 X.save();X.translate(400,520);X.beginPath();
 // contents drawn manually (phone() already left transform; redraw header)
 X.restore();
 X.save();X.translate(400,520);X.save();rr(-200,-340,400,680,26);X.clip();
 X.fillStyle=BLUE;X.fillRect(-210,-340,420,100);txt('YourBank',0,-275,40,'#fff');
 const m=popS(u,.3);X.save();X.translate(-190,-210);X.scale(m,m);X.fillStyle='#E9EDF5';rr(0,0,330,300,24);X.fill();
 const msg='ALERT: Your account is LOCKED. Verify now or lose access in 1 hour.';const tt=typed(msg,u,.6,17);
 const ls=wrap(tt,19);ls.forEach((l,i)=>txt(l,16,36+i*36,28,INK,'left','700'));
 if(u>4.7){const k=cl((u-4.7)/.4);X.globalAlpha=k;txt('yourbank-verify.co/secure',16,36+5*36+4,25,BLUE,'left','800');X.fillStyle=BLUE;X.fillRect(16,36+5*36+20,300*k,3);X.globalAlpha=1}
 X.restore();X.restore();X.restore();
 if(u>1.2&&u<5)tag('',0,0,u,99);
 const j=figure(150,samFloor,.8,seq(u,[[0,P({lean:3,la:[10,20],ra:[10,20],brow:.5})],[4,P({lean:6,la:[10,20],ra:[10,20],brow:.9})]]),{...SAM,t,mouth:0,sweat:u>3.5});
},
/*3 panic, tap*/(u,t,d)=>{
 const secs=Math.max(0,59.9-u*5);const m=Math.floor(secs/1),ss=Math.floor((secs%1)*100);
 clock(360,230,95,secs,INK,u<1.6?3:0,t);
 tag('59:'+String(Math.max(0,Math.floor(59-u*3))).padStart(2,'0'),360,380,u,.2,RED,'#fff',48);
 const sh=u<1.4;
 const pose=sh?seq(u,[[0,P({lean:-4,la:[130,40],ra:[130,40],brow:1,tilt:-6})],[1.2,P({lean:-4,la:[150,60],ra:[150,60],brow:1,tilt:6})]]):seq(u,[[1.4,P({la:[150,60],ra:[150,60],brow:1})],[1.9,P({lean:6,la:[40,90],ra:[40,100],brow:.6})],[2.4,P({lean:8,la:[40,90],ra:[70,95],brow:.6})],[2.7,P({lean:8,la:[40,90],ra:[50,100],brow:.6})]]);
 const j=figure(360,samFloor+20,1.1,pose,{...SAM,t,mouth:mouthAt(t),gest:.5,sweat:true});
 if(u>1.6){const k=popS(u,1.6,.3);X.save();X.translate(j.hL[0]-5,j.hL[1]-10);X.scale(k,k);X.fillStyle=INK;rr(-34,-64,68,104,10);X.fill();X.fillStyle='#E9EDF5';rr(-28,-58,56,92,6);X.fill();X.fillStyle=BLUE;X.fillRect(-20,-14,40,8);X.restore()}
 if(u>2.4){const r=((u-2.4)*2)%1;X.strokeStyle=RED;X.lineWidth=6;X.globalAlpha=1-r;X.beginPath();X.arc(j.hR[0],j.hR[1],10+r*60,0,7);X.stroke();X.globalAlpha=1;tag('TAP',j.hR[0]+110,j.hR[1]-90,u,2.4,RED,'#fff',44)}
},
/*4 fake page*/(u,t,d)=>{
 const ph=phone(280,520,420,700,0);ph.end();
 X.save();X.translate(280,520);X.save();rr(-200,-340,400,680,26);X.clip();
 X.fillStyle='#fff';X.fillRect(-210,-340,420,680);X.fillStyle=BLUE;X.beginPath();X.arc(0,-230,50,0,7);X.fill();txt('Y',0,-228,56,'#fff');
 txt('YourBank',0,-150,40,INK);
 X.fillStyle='#eef0f5';rr(-160,-90,320,64,12);X.fill();txt('••••••••'.slice(0,Math.floor(cl((u-.8)*4,0,8))),-140,-58,36,INK,'left');
 X.fillStyle='#eef0f5';rr(-160,0,320,64,12);X.fill();txt(typed('482913',u,3.2,4).replace(/(...)(?=.)/,'$1 '),-140,32,38,INK,'left');
 X.fillStyle=BLUE;rr(-160,100,320,70,14);X.fill();txt('Sign in',0,136,34,'#fff');
 X.restore();X.restore();
 const k=popS(u,.1);hooded(590,samFloor+40,.9,t,P({lean:-6,la:[50,80],ra:[50,80]}));
 laptop(560,samFloor-90,.62,()=>{txt('CODE:',-60,-100,22,'#6f6',  'left');txt(u>3.6?'482 913':'...',-8,-100,30,'#6f6','left')});
 if(u>3.0)arrowDots([430,500],[540,700],u,RED);
 if(u>1.2)arrowDots([430,430],[540,690],u+.3,YEL);
 tag('looks real',280,170,u,.4,INK,'#fff',40);
},
/*5 hacked*/(u,t,d)=>{
 figure(190,samFloor,1.05,seq(u,[[0,P({lean:4,la:[20,30],ra:[20,30],brow:1})],[2,P({lean:10,la:[8,20],ra:[8,20],brow:1,tilt:12})]]),{...SAM,t,mouth:mouthAt(t),gest:.5,sweat:true});
 hooded(600,samFloor+40,.95,t,P({lean:-6,la:[45,85],ra:[45,85]}));
 laptop(520,samFloor-100,.8,()=>{txt('ACCESS GRANTED',0,-130,22,'#6f6');const b=Math.max(0,4000*(1-eio((u-.8)/1.6)));txt('$'+Math.round(b).toLocaleString('en-US'),0,-80,48,b>0?'#fff':'#f66')});
 for(let i=0;i<6;i++){const k=((u*0.7+i/6)%1);if(u>.8){X.save();X.globalAlpha=Math.sin(k*Math.PI);txt('$',lerp(500,560,k)+Math.sin(i)*30,lerp(700,380,k),48+i*3,GREEN);X.restore()}}
 tag('stranger inside',360,200,u,.3,RED,'#fff',46);
},
/*6 title*/(u,t,d)=>{
 const k=popS(u,.1);X.save();X.translate(360,260);X.scale(k,k);txt('3',0,-70,230,RED);txt('RED FLAGS',0,90,92,INK);X.restore();
 for(let i=0;i<3;i++){const g=eoc((u-1.0-i*.45)/.5);const px=170+i*190,top=860-g*190;line([[px,860],[px,top]],10,INK);X.fillStyle=RED;X.beginPath();const w=Math.sin(u*5+i)*8;X.moveTo(px+4,top);X.lineTo(px+110,top+30+w);X.lineTo(px+4,top+64);X.closePath();X.fill()}
 figure(645,samFloor+30,.7,seq(u,[[0,P({la:[10,20],ra:[10,20]})],[2,P({la:[10,20],ra:[255,5],brow:0})]]),{...SAM,t,mouth:mouthAt(t),gest:.3,look:[-1,0]});
},
/*7 flag1*/(u,t,d)=>{
 badge('1',110,150,u,.1);tag('PANIC',360,150,u,.4,RED,'#fff',52);
 clock(220,520,150,u*40,INK,u>1?4:0,t);
 tag('1 HOUR!',220,730,u,1.2,INK,'#fff',46);
 figure(540,samFloor,1.0,seq(u,[[0,P({la:[60,50],ra:[60,50],brow:1,tilt:-6})],[2,P({la:[120,50],ra:[120,50],brow:1,tilt:8})]]),{...SAM,t,mouth:mouthAt(t),gest:.5,sweat:true});
 if(u>2.6)tag('real banks never do this',360,1000-130,u,2.6,'#fff',RED,36)
},
/*8 flag2*/(u,t,d)=>{
 badge('2',110,150,u,.1);tag('THE LINK',380,150,u,.4,RED,'#fff',52);
 const bar=(y,s,col,ok,u0)=>{const k=popS(u,u0);if(k<=0)return;X.save();X.translate(360,y);X.scale(k,k);X.fillStyle='#fff';X.strokeStyle=col;X.lineWidth=8;rr(-300,-50,600,100,50);X.fill();X.stroke();X.fillStyle=col;X.beginPath();X.arc(-245,0,26,0,7);X.fill();line(ok?[[-257,0],[-248,10],[-232,-8]]:[[-255,-9],[-235,9]],6,'#fff');if(!ok)line([[-235,-9],[-255,9]],6,'#fff');txt(s,-195,2,40,INK,'left','700');X.restore()};
 bar(420,'yourbank.com',GREEN,true,.8);txt('real',360,340,34,GREEN);
 bar(740,'yourbank-verify.co',RED,false,2.2);txt('fake',360,660,34,RED);
 if(u>3.4){const k=eoc((u-3.4)/.4);X.save();X.globalAlpha=k*(.75+.25*Math.sin(u*8));X.font="700 40px 'Noto Sans'";const w1=X.measureText('yourbank').width,w2=X.measureText('-verify').width,w3=X.measureText('.co').width;X.fillStyle='rgba(229,72,77,.28)';X.strokeStyle=RED;X.lineWidth=5;rr(165+w1-4,700,w2+8,80,14);X.fill();X.stroke();rr(165+w1+w2-4,700,w3+8,80,14);X.fill();X.stroke();X.restore()}
 if(u>3.0){const x=lerp(250,520,eio((u-3.0)/1.4));X.save();X.translate(x,830);X.strokeStyle=INK;X.lineWidth=10;X.beginPath();X.arc(0,0,44,0,7);X.stroke();line([[32,32],[80,80]],14,INK);X.restore()}
 figure(150,1030,.0001,P({}),{});
},
/*9 flag3*/(u,t,d)=>{
 badge('3',110,150,u,.1);tag('YOUR CODE',390,150,u,.4,RED,'#fff',52);
 const ph=phone(440,560,360,600,0);ph.end();
 X.save();X.translate(440,560);X.save();rr(-170,-290,340,580,24);X.clip();X.fillStyle='#fff';X.fillRect(-180,-300,360,600);
 X.fillStyle=BLUE;X.fillRect(-180,-300,360,90);txt('Security code',0,-255,32,'#fff');
 txt('482 913',0,-70,76,INK);txt('Do not share',0,20,30,GREY,'center','700');X.restore();X.restore();
 if(u>1.2){const k=popS(u,1.2);X.save();X.translate(630,250);X.scale(k,k);X.fillStyle=RED;X.beginPath();X.arc(0,0,48,0,7);X.fill();line([[-26,-26],[26,26]],14,'#fff');line([[26,-26],[-26,26]],14,'#fff');X.restore();tag('NEVER SHARE IT',440,900,u,1.5,RED,'#fff',44)}
 figure(150,samFloor,.95,seq(u,[[0,P({la:[10,20],ra:[10,20],brow:-.6})],[1.4,P({la:[10,20],ra:[160,10],brow:-.8,tilt:-4})],[2,P({la:[10,20],ra:[160,10],brow:-.8,tilt:4})],[2.6,P({la:[10,20],ra:[160,10],brow:-.8,tilt:-4})]]),{...SAM,t,mouth:mouthAt(t),gest:.5});
},
/*10 stop*/(u,t,d)=>{
 const k=popS(u,.3);X.save();X.translate(500,400);X.scale(k,k);X.rotate(D(8));X.fillStyle=RED;X.beginPath();for(let i=0;i<8;i++){const a=D(22.5+i*45);X.lineTo(Math.cos(a)*150,Math.sin(a)*150)}X.closePath();X.fill();X.strokeStyle='#fff';X.lineWidth=8;X.stroke();txt('STOP',0,6,84,'#fff');X.restore();
 figure(220,samFloor,1.2,seq(u,[[0,P({la:[10,20],ra:[10,20]})],[.6,P({la:[10,20],ra:[165,5],brow:-.5})]]),{...SAM,t,mouth:mouthAt(t),gest:.5});
 if(u>1.5){const k2=popS(u,1.5);X.save();X.translate(500,780);X.scale(k2,k2);X.font="700 38px 'Noto Sans'";txt("Don't tap.",0,0,64,INK);X.restore()}
 if(u>2.4){const k2=popS(u,2.4);X.save();X.translate(500,870);X.scale(k2,k2);txt('Close it.',0,0,64,INK);X.restore()}
},
/*11 app or call*/(u,t,d)=>{
 const k1=popS(u,.3);X.save();X.translate(190,520);X.scale(k1,k1);const p1=phone(0,0,300,520,0);X.fillStyle=BLUE;X.fillRect(-150,-260,300,520);
 X.fillStyle='#fff';X.beginPath();X.arc(0,-60,56,0,7);X.fill();X.fillStyle=BLUE;txt('Y',0,-58,66,BLUE);txt('Your',0,60,38,'#fff');txt('bank app',0,106,38,'#fff');
 p1.end();X.restore();
 if(u>.9){const g=popS(u,.9);X.save();X.translate(190,820);X.scale(g,g);X.fillStyle=GREEN;X.beginPath();X.moveTo(0,-50);X.lineTo(44,-30);X.lineTo(36,22);X.lineTo(0,48);X.lineTo(-36,22);X.lineTo(-44,-30);X.closePath();X.fill();line([[-18,0],[-4,16],[20,-14]],9,'#fff');X.restore();tag('open the app',190,170,u,.9,INK,'#fff',36)}
 if(u>1.9){const k2=popS(u,1.9);X.save();X.translate(530,520);X.scale(k2,k2);const p2=phone(0,0,300,520,0);X.fillStyle=GREEN;X.fillRect(-150,-260,300,520);
  X.fillStyle='#fff';X.beginPath();X.arc(0,-40,70,0,7);X.fill();X.save();X.translate(0,-30);X.rotate(D(-38));X.strokeStyle=GREEN;X.lineWidth=22;X.lineCap='round';X.beginPath();X.arc(0,8,38,Math.PI*1.12,Math.PI*1.88);X.stroke();X.fillStyle=GREEN;for(const sx of [-1,1]){X.beginPath();X.arc(sx*36,28,17,0,7);X.fill()}X.restore();
  txt('Calling...',0,90,40,'#fff');
  X.fillStyle='#fff';X.save();X.rotate(D(-4));rr(-110,130,220,100,12);X.fill();X.fillStyle=YEL;rr(-96,150,50,36,5);X.fill();txt('••• ••••',20,172,28,INK);X.restore();p2.end();X.restore();
  tag('call the number',530,150,u,2.2,INK,'#fff',36);tag('on your card',530,205,u,2.4,INK,'#fff',36)}
},
/*12 real or scam*/(u,t,d)=>{
 const card=(y,col,a,b,ic,u0)=>{const k=popS(u,u0);if(k<=0)return;X.save();X.translate(360,y);X.scale(k,k);X.fillStyle='#fff';X.strokeStyle=col;X.lineWidth=10;rr(-310,-150,620,300,36);X.fill();X.stroke();
  X.fillStyle=col;X.beginPath();X.arc(-210,0,76,0,7);X.fill();
  if(ic=='ok'){line([[-250,0],[-222,32],[-168,-30]],18,'#fff')}else{line([[-240,-30],[-180,30]],18,'#fff');line([[-180,-30],[-240,30]],18,'#fff')}
  txt(a,60,-48,38,GREY,'center','700');txt(b,60,24,50,col);X.restore()};
 card(380,GREEN,'Real problem?',"It's in your app.",'ok',.5);
 card(740,RED,'Nothing there?',"It's a scam.",'x',2.3);
},
/*13 cta*/(u,t,d)=>{
 const sam=figure(180,samFloor,1.0,seq(u,[[0,P({la:[10,20],ra:[10,20]})],[.8,P({la:[10,20],ra:[60,90],lean:4})],[1.6,P({la:[10,20],ra:[60,90],lean:4})]]),{...SAM,t,mouth:mouthAt(t),gest:.5});
 const ali=figure(540,samFloor,1.0,seq(u,[[0,P({face:-1,brow:.3})],[3,P({face:-1,brow:.3})],[3.4,P({face:-1,brow:0})]]),{shirt:GREEN,hair:INK,glasses:true,t:t+1,mouth:0,smile:u>3.2});
 // message flies
 if(u>1.1){const k=eio((u-1.1)/1.6);const x=lerp(sam.hR[0]+20,ali.hL[0]-20,k),y=lerp(sam.hR[1],ali.hL[1],k)-Math.sin(k*Math.PI)*160;if(k<1){X.save();X.translate(x,y);X.fillStyle=BLUE;rr(-52,-30,104,60,16);X.fill();txt('Scam!',0,2,28,'#fff');X.restore()}}
 if(u>2.7){const g=popS(u,2.7);X.save();X.translate(540,560);X.scale(g,g);X.fillStyle=GREEN;X.beginPath();X.moveTo(0,-60);X.lineTo(54,-36);X.lineTo(44,26);X.lineTo(0,58);X.lineTo(-44,26);X.lineTo(-54,-36);X.closePath();X.fill();line([[-22,0],[-5,18],[24,-16]],10,'#fff');X.restore()}
 tag('SEND IT TO ONE PERSON',360,230,u,.3,RED,'#fff',44);
 if(u>d-1.9){const k=popS(u,d-2.2,.5);X.save();X.translate(360,400);X.scale(k,k);txt('Stay sharp.',0,0,90,INK);X.restore()}
}
];

const ZM=[[1,1.04,360,600],[1,1.05,360,600],[1,1.1,400,450],[1.0,1.35,360,520],[1,1.08,400,520],[1.0,1.06,360,600],[1,1.04,360,600],[1,1.12,360,500],[1,1.06,360,500],[1,1.06,360,500],[1,1.18,300,500],[1,1.05,360,500],[1,1.05,360,600],[1,1.08,360,700]];
const BGC=['#F4EFE6','#F4EFE6','#EAF0FB','#F6EBE4','#EAF0FB','#F8E4E4','#F4EFE6','#FBEDE4','#EEF4EC','#EAF0FB','#F8E4E4','#EAF0FB','#EEF4EC','#F4EFE6'];
const samFloor_=samFloor;

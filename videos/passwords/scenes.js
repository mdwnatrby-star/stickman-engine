const HOOK_BG=true;const samFloor=900;
const mouthAt=t=>speaking(t)?envAt(t):0;
const DN=['Email','Shop','Bank','Social'],DX=[100,260,420,580];
const drow=(u,opens,y=900,h=210,w=124,show=true)=>DN.forEach((n,i)=>{const o=opens?opens[i]:0;door(DX[i],y,w,h,n,DOOR_COL[n],u,o)});
const sam=(x,y,sc,p,t,o={})=>figure(x,y,sc,p,{...SAM,t,mouth:mouthAt(t),...o});
const SC=[
/*0 hook*/(u,t,d)=>{
 X.fillStyle=YEL;X.fillRect(0,0,W,H);X.strokeStyle='rgba(0,0,0,.07)';X.lineWidth=18;for(let i=0;i<9;i++){X.beginPath();X.arc(360,420,120+i*70+((u*40)%70),0,7);X.stroke()}
 const k=popS(u,.05,.4);X.save();X.translate(360,330);X.rotate(D(-18+Math.sin(u*3)*4));X.scale(1.7*k,1.7*k);key(-60,0,1,INK);X.restore();
 [['SAME',.1,'#15151c',130],['PASSWORD',.45,'#15151c',112],['EVERYWHERE?',1.3,RED,92]].forEach(([w,t0,c,sz],i)=>{const q=popS(u,t0,.3);if(q>0){X.save();X.translate(360+Math.sin(u*60)*Math.max(0,1-(u-t0)*4)*8,640+i*130);X.scale(q,q);txt(w,0,0,sz,c);X.restore()}});
 DN.forEach((n,i)=>{const q=popS(u,3.2+i*.35,.35);if(q>0){X.save();X.translate(DX[i]+0,940);X.scale(q,q);X.fillStyle=DOOR_COL[n];rr(-52,-60,104,120,14);X.fill();txt(n,0,-28,24,'#fff');line([[-20,18],[-6,32],[22,0]],9,'#fff');X.restore()}});
},
/*1 meet Sam*/(u,t,d)=>{
 DN.forEach((n,i)=>{const q=popS(u,WT(1,['email','shopping','bank','social'][i])-.1,.35);if(q>0){X.save();X.translate(DX[i],560);X.scale(q,q);door(0,0,124,170,n,DOOR_COL[n],u,0);X.fillStyle=YEL;X.beginPath();X.arc(0,-60,16,0,7);X.fill();X.restore()}});
 const p=act(u,[[0,'idle'],[1,'presentR'],[2.6,'presentR'],[3.2,'shrug'],[7,'shrug']]);
 const j=sam(360,samFloor,1.05,p,t,{gest:.5,expr:u<3?'happy':'happy'});
 key(j.hR[0]-4,j.hR[1]-4,.55,'#E0A800',-30);
},
/*2 hacked*/(u,t,d)=>{
 const h=WT(2,'hacked'),sh=WT(2,'shopping'),th=WT(2,'thief');
 door(130,samFloor,150,260,'ShopMart',DOOR_COL.Shop,u,0);
 const tk=popS(u,sh,.4);
 if(tk>0){X.save();X.translate(190,560);X.scale(tk,tk);X.fillStyle=RED;X.beginPath();for(let i=0;i<16;i++){const r=i%2?60:110,a=i/16*Math.PI*2;X.lineTo(Math.cos(a)*r,Math.sin(a)*r)}X.closePath();X.fill();txt('HACKED',0,0,34,'#fff');X.restore()}
 const tx=lerp(760,520,eoc((u-th+.5)/.7));
 const j=thief(tx,samFloor,.95,u<th?walk(t,10):act(u-th,[[0,P({prof:0,ra:[60,80],la:[50,80]})],[1,pose('present')]]),{t,expr:'sly'});
 if(u>th+.6){const k=eio((u-th-.6)/.9);key(lerp(150,j.hR[0],k),lerp(560,j.hR[1]-10,k)-Math.sin(k*Math.PI)*120,.5,'#E0A800',-30)}
 sam(360,samFloor,1.0,act(u,[[0,'idle'],[2,'shock'],[4,'shock']]),t,{expr:'worried',sweat:u>2});
},
/*3 email opens*/(u,t,d)=>{
 const w=WT(3,'works'),tr=WT(3,'tries'),op=eoc((u-w)/.5);
 drow(u,[op,0,0,0]);
 const tx=lerp(600,DX[0]+100,eio((u-.2)/Math.max(.5,tr-.2)));
 thief(tx,samFloor,.8,u<tr?walk(t,10):act(u-tr,[[0,pose('present')],[1,pose('point_left')]]),{t,expr:'sly'});
 if(op>.3){tag('OPEN!',DX[0],560,u,w+.2,RED,'#fff',44)}
 sam(655,samFloor+20,.5,pose('shock'),t,{expr:'worried',sweat:true});
},
/*4 all open*/(u,t,d)=>{
 const b=WT(4,'bank'),s=WT(4,'social'),e=WT(4,'every');
 drow(u,[1,0,eoc((u-b)/.5),eoc((u-s)/.5)]);
 [[2,b],[3,s]].forEach(([i,tt])=>{if(u>tt)tag('OPEN',DX[i],420,u,tt+.3,RED,'#fff',34)});
 const tx=lerp(DX[0]+110,DX[3]-90,eio((u-.2)/(s-.2)));
 thief(tx,samFloor,.8,walk(t,u<s?8:0),{t,expr:'sly'});
 if(u>e){tag('ALL DOORS OPEN',360,330,u,e,RED,'#fff',52)}
 sam(655,samFloor+20,.5,pose('facepalm'),t,{expr:'sad',sweat:true});
},
/*5 title*/(u,t,d)=>{
 const k=popS(u,.1);X.save();X.translate(360,300);X.scale(k,k);txt('3',0,-60,220,GREEN);txt('STEPS',0,100,100,INK);X.restore();
 sam(360,samFloor,1.0,act(u,[[0,'idle'],[.5,'cheer'],[2,'cheer']]),t,{expr:'happy',gest:.4});
},
/*6 step 1*/(u,t,d)=>{
 badge('1',100,150,u,.1);tag('UNIQUE EACH',420,150,u,.4,GREEN,'#fff',50);
 const ev=WT(6,'every');
 const j=sam(360,samFloor,1.0,act(u,[[0,'idle'],[1.2,'presentR'],[3,'thumbsup'],[5,'thumbsup']]),t,{gest:.5,expr:'happy'});
 DN.forEach((n,i)=>{const q=popS(u,ev+i*.25,.35);door(DX[i],560,124,170,n,DOOR_COL[n],u,0);
  if(q>0){const k=eio((u-ev-i*.25)/.6);key(lerp(j.hR[0],DX[i]-55,k),lerp(j.hR[1],480,k)-Math.sin(k*3.14)*60,.5,DOOR_COL[n],i*8-10)}})
},
/*7 manager*/(u,t,d)=>{
 badge('2',100,150,u,.1);tag('PASSWORD MANAGER',420,150,u,.4,GREEN,'#fff',44);
 const fifty=WT(7,'fifty'),pm=WT(7,'manager'),one=WT(7,'one');
 sam(190,samFloor,.95,act(u,[[0,'idle'],[fifty,'thinking'],[pm,'present'],[one,'point_up'],[8,'point_up']]),t,{gest:.3,expr:u<pm?'thinking':'happy'});
 if(u>fifty-.3&&u<pm+.5){for(let i=0;i<20;i++){const q=popS(u,fifty-.3+i*.05,.3);if(q>0){X.save();X.translate(110+(i%5)*56,330+Math.floor(i/5)*50);X.scale(q,q);txt('••••',0,0,26,GREY);X.restore()}}}
 const v=popS(u,pm,.5);if(v>0){X.save();X.translate(510,640);X.scale(v,v);X.fillStyle='#3a3f4a';rr(-130,-150,260,300,24);X.fill();X.fillStyle='#4b5160';rr(-110,-130,220,260,16);X.fill();X.strokeStyle=YEL;X.lineWidth=14;X.beginPath();X.arc(0,-30,40,0,7);X.stroke();X.fillStyle=YEL;rr(-34,-20,68,56,10);X.fill();txt('vault',0,100,36,'#fff');X.restore();
  for(let i=0;i<8;i++){const k=((u-pm-.5-i*.25)/.7);if(k>0&&k<1){key(lerp(300,470,k),lerp(300+i*30,620,k),.35,Object.values(DOOR_COL)[i%4],i*20)}}}
 if(u>one){const q=popS(u,one,.4);X.save();X.translate(510,420);X.scale(q,q);txt('1',0,0,140,RED);X.restore();tag('master passphrase',510,860,u,one+.3,INK,'#fff',32)}
},
/*8 passphrase*/(u,t,d)=>{
 const fw=WT(8,'four'),sh=WT(8,'short'),ln=WT(8,'length');
 const field=(y,text,col,fill,u0,size)=>{const q=popS(u,u0,.3);if(q<=0)return;X.save();X.translate(360,y);X.scale(q,q);X.fillStyle='#fff';X.strokeStyle=INK;X.lineWidth=6;rr(-310,-60,620,120,30);X.fill();X.stroke();txt(typed(text,u,u0+.2,22),0,-6,size,INK);X.fillStyle='#E4E4EA';rr(-270,28,540,16,8);X.fill();X.fillStyle=col;rr(-270,28,540*fill,16,8);X.fill();X.restore()};
 const f1=cl((u-fw-1.0)/1.6);field(300,'maple rocket lemon drift',GREEN,eio(f1),fw,40);txt('strong',360,205,34,GREEN);
 const f2=cl((u-sh-.2)/.8);field(640,'P@ss1!',RED,.18*eio(f2),sh,52);txt('weak',360,545,34,RED);
 if(u>ln){tag('LENGTH WINS',430,800,u,ln,INK,YEL,52)}
 sam(110,samFloor+60,.6,act(u,[[0,'idle'],[3,'thinking'],[ln,'thumbsup']]),t,{expr:u>ln?'smug':'neutral',gest:.3});
},
/*9 2FA*/(u,t,d)=>{
 badge('3',100,150,u,.1);tag('TWO-STEP',420,150,u,.4,GREEN,'#fff',50);
 const ph=WT(9,'phone'),gt=WT(9,'gets');
 door(150,samFloor,150,300,'Email',DOOR_COL.Email,u,0);
 // second lock = phone code
 const q=popS(u,.7,.4);if(q>0){X.save();X.translate(150,740);X.scale(q,q);X.fillStyle=INK;rr(-50,-70,100,140,16);X.fill();X.fillStyle='#fff';rr(-42,-62,84,124,10);X.fill();txt('493',0,-20,36,INK);txt('027',0,22,36,INK);X.restore()}
 const tx=lerp(700,330,eoc((u-gt+.4)/.9));
 const th=thief(tx,samFloor,.95,u<gt+.5?walk(t,10):pose('point_left'),{t,expr:u>gt+1.5?'angry':'sly'});
 if(u>gt+1.2){const k=popS(u,gt+1.2,.35);X.save();X.translate(235,470);X.scale(k,k);X.fillStyle=RED;X.beginPath();X.arc(0,0,56,0,7);X.fill();line([[-26,-26],[26,26]],14,'#fff');line([[26,-26],[-26,26]],14,'#fff');X.restore()}
 if(u>ph){tag('needs your phone',150,430,u,ph,INK,'#fff',34)}
 sam(620,samFloor+10,.7,pose('thumbsup'),t,{expr:'smug',gest:.3});
},
/*10 checklist*/(u,t,d)=>{
 const em=WT(10,'email'),bk=WT(10,'bank'),ab=WT(10,'about');
 const row=(y,label,u0,col)=>{const q=popS(u,u0,.35);if(q<=0)return;X.save();X.translate(360,y);X.scale(q,q);X.fillStyle='#fff';X.strokeStyle=col;X.lineWidth=8;rr(-290,-70,580,140,30);X.fill();X.stroke();X.fillStyle=col;X.beginPath();X.arc(-210,0,46,0,7);X.fill();line([[-232,0],[-214,20],[-184,-18]],14,'#fff');txt(label,40,2,56,INK);X.restore()};
 row(330,'Email',em-.2,DOOR_COL.Email);row(520,'Bank',bk-.2,DOOR_COL.Bank);
 if(u>ab-.2){const q=popS(u,ab-.2,.4);X.save();X.translate(360,760);X.scale(q,q);clock(0,0,80,(u-ab)*30,INK,0,t);X.restore();tag('10 minutes',360,900,u,ab+.2,GREEN,'#fff',50)}
},
/*11 sleep + cta*/(u,t,d)=>{
 X.fillStyle='#17203a';X.fillRect(0,0,W,H);X.fillStyle='#fff';for(let i=0;i<30;i++){X.globalAlpha=.4+.4*Math.sin(u*2+i);X.beginPath();X.arc((i*97)%720,(i*53)%700,2.5,0,7);X.fill()}X.globalAlpha=1;
 X.fillStyle='#F6E7A6';X.beginPath();X.arc(560,200,70,0,7);X.fill();X.fillStyle='#17203a';X.beginPath();X.arc(590,180,64,0,7);X.fill();
 X.fillStyle='#232d4d';X.fillRect(0,samFloor,W,H-samFloor);
 X.fillStyle='#6b4a3a';rr(170,845,520,40,10);X.fill();X.fillStyle='#8b6a5a';rr(180,820,500,30,10);X.fill();X.fillStyle='#fff';rr(180,780,120,50,24);X.fill();
 X.fillStyle='#3d5a99';rr(300,800,380,36,14);X.fill();
 X.save();X.translate(620,812);X.rotate(D(-90));{const q=sam(0,0,.88,pose('relaxed'),t,{expr:'relieved',shut:true,gest:0,mouth:0});}X.restore();
 zzz(250,700,u);
 tag('SEND IT TO SOMEONE',360,230,u,.4,RED,'#fff',44);
 if(u>d-2){const k=popS(u,d-2.3,.5);X.save();X.translate(360,360);X.scale(k,k);txt('Stay safe.',0,0,84,'#fff');X.restore()}
}
];
const ZM=[[1,1.04,360,600],[1,1.04,360,600],[1,1.06,360,600],[1,1.06,360,600],[1,1.06,360,600],[1,1.08,360,600],[1,1.05,360,600],[1,1.06,360,600],[1,1.05,360,600],[1,1.05,360,600],[1,1.05,360,600],[1,1.06,360,600]];
const BGC=['#FFC83D','#F4EFE6','#FBEDE4','#F8E4E4','#F8E4E4','#EAF6EC','#EAF6EC','#EAF0FB','#EEF4EC','#EAF0FB','#EEF4EC','#17203a'];

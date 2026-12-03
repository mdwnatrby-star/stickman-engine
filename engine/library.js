// Reusable library: expressions, named poses, gestures, helpers. Angles in degrees, measured from straight down.
// Arm/leg = [upper angle, bend]. Front view: positive swings outward. prof:1 = profile view (walk cycles).
const EXPR={
 neutral:{},
 happy:{smile:1,brow:0},
 sad:{frown:1,brow:.8},
 worried:{brow:1,wide:1},
 angry:{brow:-.9},
 surprised:{brow:.9,wide:1,o:1},
 smug:{smirk:1,brow:-.3},
 thinking:{brow:.3,look:[1,-1]},
 relieved:{smile:1,brow:.4},
 sly:{smirk:1,brow:-.7,look:[-1,0]},
};
const POSES={
 idle:P({la:[12,14],ra:[12,14]}),
 relaxed:P({la:[8,10],ra:[8,10],lean:-1}),
 point_left:P({la:[12,14],ra:[255,5]}),
 point_up:P({la:[12,14],ra:[175,6]}),
 shrug:P({la:[40,95],ra:[40,95],tilt:6}),
 present:P({la:[55,60],ra:[55,60]}),        // open hands, "here it is"
 presentR:P({la:[12,14],ra:[70,50]}),
 stop:P({la:[12,14],ra:[165,5]}),
 shock:P({la:[130,40],ra:[130,40],lean:-4}),
 facepalm:P({la:[12,14],ra:[150,155],tilt:8,lean:3}),
 thinking:P({la:[12,14],ra:[40,150],tilt:-8}),
 cheer:P({la:[165,10],ra:[165,10],bob:-6}),
 thumbsup:P({la:[12,14],ra:[70,95],lean:2}),
 handsHips:P({la:[45,120],ra:[45,120]}),
 crossed:P({la:[28,150],ra:[28,150],lean:-1}),
 slump:P({la:[6,8],ra:[6,8],lean:9,tilt:14}),
 phone:P({la:[10,20],ra:[40,110],lean:4,tilt:-4}),
 lookdown:P({la:[12,14],ra:[12,14],tilt:12,lean:3}),
};
// pose by name, with optional overrides
function pose(n,o){return Object.assign(JSON.parse(JSON.stringify(POSES[n])),o||{})}
// act(u,[[t,'pose'|poseObj],...]) -> eased pose timeline
function act(u,keys){return seq(u,keys.map(([t,p])=>[t,typeof p=='string'?pose(p):p]))}
// gesture amount helper for figure option gest (0..1): scenes pass gest and talk automatically from mouth level
// walk(t,speed) profile walk cycle
function walk(t,sp=9){const ph=t*sp;return P({prof:1,lean:4,la:[Math.sin(ph)*30,10],ra:[-Math.sin(ph)*30,10],ll:[-Math.sin(ph)*28,0],rl:[Math.sin(ph)*28,0],bob:Math.abs(Math.cos(ph))*-5})}
// reaction particles
function exclaim(x,y,u,t0,ch='!',col=RED,size=70){const k=popS(u,t0);if(k<=0)return;X.save();X.translate(x,y-Math.sin(u*6)*3);X.scale(k,k);txt(ch,0,0,size,col);X.restore()}
function speedLines(cx,cy,u,col='rgba(0,0,0,.25)',n=14,r0=170,r1=300){X.save();X.strokeStyle=col;X.lineWidth=5;X.lineCap='round';for(let i=0;i<n;i++){const a=i/n*Math.PI*2+u*.4,k=.5+.5*Math.sin(u*9+i*2);X.beginPath();X.moveTo(cx+Math.cos(a)*(r0+k*20),cy+Math.sin(a)*(r0+k*20));X.lineTo(cx+Math.cos(a)*(r1-k*30),cy+Math.sin(a)*(r1-k*30));X.stroke()}X.restore()}
function zzz(x,y,u){for(let i=0;i<3;i++){const k=((u*.5+i/3)%1);X.save();X.globalAlpha=Math.sin(k*Math.PI);txt('Z',x+k*50+i*8,y-k*120,40+i*14,GREY);X.restore()}}
function key(x,y,sc,col,rot=0){X.save();X.translate(x,y);X.rotate(D(rot));X.scale(sc,sc);X.strokeStyle=col;X.fillStyle=col;X.lineWidth=14;X.lineCap='round';X.beginPath();X.arc(0,0,26,0,7);X.stroke();line([[26,0],[120,0]],14,col);line([[96,0],[96,22]],12,col);line([[116,0],[116,18]],12,col);X.restore()}
function door(x,y,w,h,label,col,u,open){X.save();X.translate(x,y);X.fillStyle=col;rr(-w/2,-h,w,h,14);X.fill();X.fillStyle='rgba(0,0,0,.18)';rr(-w/2+10,-h+10,w-20,h-10,10);X.fill();
 if(open>0){X.fillStyle='#15151c';rr(-w/2,-h,w,h,14);X.fill();X.fillStyle=col;X.beginPath();X.moveTo(-w/2,-h);X.lineTo(-w/2+w*(1-open*.8),-h+12*open);X.lineTo(-w/2+w*(1-open*.8),-12*open);X.lineTo(-w/2,0);X.closePath();X.fill()}
 X.fillStyle=YEL;X.beginPath();X.arc(w/2-22,-h/2,8,0,7);X.fill();txt(label,0,-h-26,30,INK);X.restore()}

// time (in scene-local seconds) when word w (nth occurrence) of line i starts, from real aligned timings
function WT(i,w,n=0){const ws=TL.lines[i].split(' ').map(x=>x.toLowerCase().replace(/[^a-z0-9']/g,''));let c=0;for(let k=0;k<ws.length;k++)if(ws[k]==w.toLowerCase()){if(c==n)return TL.starts[i]+TL.wt[i][k]-sceneStart[i];c++}return 0}
function thief(x,y,sc,p,extra={}){return figure(x,y,sc,p||pose('idle'),{col:'#222228',hoodie:true,smile:true,...extra})}
const DOOR_COL={Email:'#2F6FED',Shop:'#FF8A3D',Bank:'#2FA66A',Social:'#B04BFF'};

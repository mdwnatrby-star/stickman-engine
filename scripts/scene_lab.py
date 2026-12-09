"""Scene-cell lab: every enabled provider draws the same lines as free scenes; stills and a per-provider report are written to <out>.
usage: python3 scripts/scene_lab.py labs/octopus_lines.json labs/out
Stand-in script lines are used when the approved script is not at hand. Needs provider keys in the environment (CI only)."""
import sys,os,json,time,subprocess,re,traceback
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import router,scene_cell
lines=json.load(open(sys.argv[1]));out=sys.argv[2];os.makedirs(out,exist_ok=True)
cfg=router.load_config();STY={'title':'lab','shirt':'#2F6FE4','cap':'#E5484D','accent':'#2FA66A','pal':0,'shirt2':'#2FA66A'}
def render(dirp,scenes):
    n=len(lines);starts=[0.4+6*i for i in range(n)];durs=[5.5]*n
    TL={'lines':lines,'starts':starts,'durs':durs,'end':starts[-1]+durs[-1],'env':[0.0]*48*40,'envfps':48,'wt':[[round(k*.33,2) for k in range(len(l.split())+1)] for l in lines],'voice':'lab','sr':24000}
    os.makedirs(dirp,exist_ok=True);json.dump(TL,open(dirp+'/timeline.json','w'));json.dump([],open(dirp+'/sfx.json','w'))
    open(dirp+'/scenes.js','w').write('const SPEC='+json.dumps({'title':'lab','style':STY,'scenes':scenes})+';\n'+open('engine/templates.js').read())
    ts=[starts[i]+3.5 for i in range(n)]
    subprocess.call(['node','scripts/render.mjs',dirp,'stills']+[str(x) for x in ts],env={**os.environ,'RENDER_SCALE':'1'})
    import shutil;res=[]
    for i,x in enumerate(ts):   # copy out of build/ (gitignored)
        src='%s/build/frames/s%s.png'%(dirp,str(x));dst='%s_still%d.png'%(dirp,i)
        if os.path.exists(src):shutil.copy(src,dst);res.append(dst)
    return res
report={};allstills={}
PROV=cfg['providers']
if os.environ.get('LAB_FAKE'):PROV=[{'name':'fake:stub','enabled':True,'key_env':'HOME'}]
for p in PROV:
    if not p.get('enabled') or not os.environ.get(p['key_env']):continue
    name=p['name'];d=out+'/'+re.sub(r'[^a-z0-9]+','-',name.lower());t0=time.time();scenes=[];rows=[]
    class _Fake:
        def chat(self,m,json_mode=True,validate=None):return json.dumps({'idea':'stub','bg':'#EAF0FB','ground':True,'els':[{'k':'ellipse','x':360,'y':500,'w':300,'h':200,'fill':'#E4572E'},{'k':'figure','x':150,'y':960,'s':.7,'pose':'point_up','expr':'happy'}]}),'fake'
    try:R=_Fake() if os.environ.get('LAB_FAKE') else router.Router(cfg={'cooldown':cfg.get('cooldown',{}),'providers':[p]},budget=240)
    except Exception as e:report[name]={'error':repr(e)[:200]};continue
    for i in range(len(lines)):
        try:
            spec,rep=scene_cell.draw_scene(R,lines,i)
        except Exception as e:spec,rep=None,{'error':repr(e)[:200]}
        rows.append(rep)
        scenes.append(spec or {'type':'free','bg':'#F4EFE6','els':[{'k':'text','x':360,'y':500,'text':'NO SCENE','size':60,'fill':'#C0392B'}]})
        if spec:json.dump(spec,open('%s_scene%d.json'%(d,i),'w'),indent=1)
    report[name]={'seconds':round(time.time()-t0),'scenes':rows,'drawn':sum(1 for s in scenes if s.get('idea') is not None and s['els'][0].get('text')!='NO SCENE')}
    try:allstills[name]=render(d,scenes)
    except Exception:report[name]['render_error']=traceback.format_exc()[-300:]
json.dump(report,open(out+'/report.json','w'),indent=1)
try:
    from PIL import Image
    for name,fs in allstills.items():
        ims=[Image.open(f).convert('RGB') for f in fs if os.path.exists(f)]
        if not ims:continue
        W=sum(i.width for i in ims);H=max(i.height for i in ims);sh=Image.new('RGB',(W,H),'white');x=0
        for i in ims:sh.paste(i,(x,0));x+=i.width
        sh.save(out+'/sheet_'+re.sub(r'[^a-z0-9]+','-',name.lower())+'.png')
except Exception:print(traceback.format_exc()[-300:])
print(json.dumps({k:{'seconds':v.get('seconds'),'drawn':v.get('drawn'),'err':v.get('error') or v.get('render_error')} for k,v in report.items()}))

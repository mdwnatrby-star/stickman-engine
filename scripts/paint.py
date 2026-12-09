"""Paint step: look cell (once) + scene cell (once per script line) -> scenes.js. The engine only executes what the cells drew.
Scene calls run in parallel across providers; each scene is retried on every other provider before it counts as undrawn.
A line that no provider can draw fails the video (exit 5): it stays unpublished and the failure is recorded. No template fallback exists.
usage: python3 scripts/paint.py <video dir> [topic]"""
import sys,os,json,re,time,threading,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import router,scene_cell,look_cell
def run(d,topic,lines,out_cfg=None,fake=None):
    cfg=router.load_config();PROV=[p for p in cfg['providers'] if p.get('enabled',True) and os.environ.get(p['key_env'])]
    if fake:PROV=[{'name':'fake:stub'}]
    BUD=int(os.environ.get('PAINT_BUDGET','170'));ROUNDS=int(os.environ.get('PAINT_ROUNDS','3'))
    def R(p):
        if fake:return fake
        return router.Router(cfg={'cooldown':cfg.get('cooldown',{}),'providers':[p]},budget=BUD)
    def with_providers(fn,start):
        err=[]
        for r in range(ROUNDS):
            for k in range(len(PROV)):
                p=PROV[(start+k)%len(PROV)]
                try:return fn(R(p)),p['name']
                except Exception as e:err.append('%s: %s'%(p['name'],repr(e)[:90]))
        raise RuntimeError('; '.join(err[-6:]))
    t0=time.time();rep={'providers':[p['name'] for p in PROV],'scenes':[]}
    look=None
    try:
        (look,lr),who=with_providers(lambda r:look_cell.draw_look(r,topic,lines),0);rep['look']={'model':who,**lr}
    except Exception as e:rep['look']={'error':str(e)[:300]}
    if not look:rep['failed']='look cell could not draw';return None,rep
    ctx='\nVISUAL IDENTITY of this video (decided by the art director; keep to it): mood: %s. Background %s to %s, ink %s, accent %s. Figure staging: %s. Motion style: %s.\n'%(look['mood'],look['bg_top'],look['bg_bottom'],look['ink'],look.get('accent',''),look['staging'],look['motion'])
    scenes=[None]*len(lines);reps=[None]*len(lines)
    def one(i):
        try:
            (spec,r),who=with_providers(lambda rr:(lambda sr:(sr if sr[0] else (_ for _ in ()).throw(RuntimeError(str(sr[1])[:120]))))(scene_cell.draw_scene(rr,lines,i,ctx=ctx)),i)
            spec.setdefault('bg',{'top':look['bg_top'],'bottom':look['bg_bottom']});spec['bg']=spec['bg'] or {'top':look['bg_top'],'bottom':look['bg_bottom']}
            if look.get('ground') and not spec.get('ground'):spec['ground']=look['ground']
            scenes[i]=spec;reps[i]={'ok':True,'model':who,'attempts':r.get('attempts'),'problems':r.get('problems',[]),'idea':spec.get('idea')}
        except Exception as e:reps[i]={'ok':False,'error':str(e)[:300]}
    with cf.ThreadPoolExecutor(max_workers=max(2,len(PROV))) as ex:list(ex.map(one,range(len(lines))))
    rep['scenes']=reps;rep['seconds']=round(time.time()-t0)
    if any(s is None for s in scenes):rep['failed']='scenes not drawn: %s'%[i for i,s in enumerate(scenes) if s is None];return None,rep
    style={'shirt':look.get('shirt','#2F6FE4'),'cap':look.get('cap','#E5484D'),'accent':look.get('accent','#2FA66A'),'ink':look['ink'],'bg':look['bg_top'],'cam':look['camera'],'pal':0}
    return {'title':topic,'style':style,'scenes':scenes,'look':look},rep
if __name__=='__main__':
    d=sys.argv[1];lines=json.load(open(d+'/lines.json'));m=json.load(open(d+'/meta.json')) if os.path.exists(d+'/meta.json') else {}
    topic=sys.argv[2] if len(sys.argv)>2 else (m.get('title') or m.get('display') or os.path.basename(d))
    fake=None
    if os.environ.get('LAB_FAKE'):
        class F:
            n=0
            def chat(self,m,json_mode=True,validate=None):
                if 'Decide the visual identity' in m[0]['content']:return json.dumps({'mood':'stub','bg_top':'#102040','bg_bottom':'#203060','ink':'#FFFFFF','accent':'#FFCC00','shirt':'#2F6FE4','cap':'#E5484D','ground':None,'camera':1,'staging':'s','motion':'m'}),'fake'
                return json.dumps({'idea':'stub','bg':'#EAF0FB','els':[{'k':'ellipse','x':360,'y':500,'w':300,'h':200,'fill':'#E4572E'},{'k':'figure','x':150,'y':960,'s':.7,'pose':'point_up','expr':'happy','talk':True}]}),'fake'
        fake=F()
    spec,rep=run(d,topic,lines,fake=fake);json.dump(rep,open(d+'/paint_report.json','w'),indent=1)
    if not spec:print('PAINT FAILED:',rep.get('failed'),flush=True);sys.exit(5)
    json.dump(spec['look'],open(d+'/look.json','w'),indent=1)
    open(d+'/scenes.js','w').write('const SPEC='+json.dumps({k:spec[k] for k in('title','style','scenes')})+';\n'+open('engine/templates.js').read())
    print('PAINT OK %d scenes in %ss; look: %s'%(len(lines),rep.get('seconds'),spec['look']['mood']),flush=True)

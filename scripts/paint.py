"""Paint step: look cell (once) + scene cell (once per script line) -> scenes.js. The engine only executes what the cells drew.
Scene calls run in parallel across providers; each scene is retried on every other provider before it counts as undrawn.
A line that no provider can draw fails the video (exit 5): it stays unpublished and the failure is recorded. No template fallback exists.
usage: python3 scripts/paint.py <video dir> [topic]"""
import sys,os,json,re,time,threading,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import router,scene_cell,look_cell

import base64,subprocess,tempfile,shutil
CRIT="""You drew scene %d of a vertical explainer video for this line: "%s"
Here is your drawing exactly as the viewer sees it (the image; captions are laid over the bottom). Your drawing spec was:
%s
Look at it as a viewer would. If anything reads poorly (the subject is not recognisable at a glance, text sits on top of drawing, low contrast, the figure is lost, big empty areas), redraw it ONCE, better, keeping the same visual identity. If it already works, return it unchanged. Return ONLY the full JSON spec, same format as before: {"idea":...,"bg":...,"ground":...,"els":[...]}"""
_RL=threading.Lock()
LAST_ERR=[]
def render_still(spec,line,style):
  with _RL:
   return _render_still(spec,line,style)
def _render_still(spec,line,style):
    tmp=tempfile.mkdtemp(prefix='crit',dir='.');TL={'lines':[line],'starts':[0.4],'durs':[5.5],'end':5.9,'env':[0.0]*48*40,'envfps':48,'wt':[[round(k*.33,2) for k in range(len(line.split())+1)]],'voice':'x','sr':24000}
    json.dump(TL,open(tmp+'/timeline.json','w'));json.dump([],open(tmp+'/sfx.json','w'))
    open(tmp+'/scenes.js','w').write('const SPEC='+json.dumps({'title':'c','style':style,'scenes':[spec]})+';\n'+open('engine/templates.js').read())
    r=subprocess.run(['node','scripts/render.mjs',tmp,'stills','3.9'],env={**os.environ,'RENDER_SCALE':'1'},capture_output=True,text=True,timeout=180);LAST_ERR[:]=[((r.stdout or '')[:150]+' || '+(r.stderr or '')[:350]).replace('\n',' ')]
    f=tmp+'/build/frames/s3.9.png';b=base64.b64encode(open(f,'rb').read()).decode() if os.path.exists(f) else None
    shutil.rmtree(tmp,ignore_errors=True);return b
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
    style={'shirt':look.get('shirt','#2F6FE4'),'cap':look.get('cap','#E5484D'),'accent':look.get('accent','#2FA66A'),'ink':look['ink'],'bg':look['bg_top'],'cam':look['camera'],'pal':0}
    scenes=[None]*len(lines);reps=[None]*len(lines)
    GEM=[p for p in PROV if p.get('kind')=='gemini']
    def one(i):
        try:
            (spec,r),who=with_providers(lambda rr:(lambda sr:(sr if sr[0] else (_ for _ in ()).throw(RuntimeError(str(sr[1])[:120]))))(scene_cell.draw_scene(rr,lines,i,ctx=ctx)),i)
            spec.setdefault('bg',{'top':look['bg_top'],'bottom':look['bg_bottom']});spec['bg']=spec['bg'] or {'top':look['bg_top'],'bottom':look['bg_bottom']}
            if look.get('ground') and not spec.get('ground'):spec['ground']=look['ground']
            crit='skipped'
            if not fake and os.environ.get('PAINT_CRITIQUE','1')=='1' and GEM:
                try:
                    b=render_still(spec,lines[i],style)
                    if b:
                        def cr(rr):
                            t,_w=rr.chat([{'role':'user','content':CRIT%(i,lines[i],json.dumps({k:spec[k] for k in('idea','bg','ground','els') if k in spec})[:6000]),'image':b}],json_mode=True,validate=lambda t:json.loads(re.search(r'\{.*\}',t,re.S).group(0)))
                            return json.loads(re.search(r'\{.*\}',t,re.S).group(0))
                        j2=None;err=[]
                        for p in GEM[i%len(GEM):]+GEM[:i%len(GEM)]:
                            try:j2=cr(R(p));break
                            except Exception as e:err.append(repr(e)[:60])
                        if j2:
                            sp2,pr2=scene_cell.sanitize(j2)
                            if sp2 and not any('off screen' in x or 'invalid' in x or 'out of range' in x for x in pr2):
                                sp2['bg']=sp2.get('bg') or spec['bg'];sp2['ground']=sp2.get('ground') or spec.get('ground');spec=sp2;crit='redrawn'
                            else:crit='kept (redraw failed technical checks)'
                        else:crit='kept (no provider answered the critique: %s)'%'; '.join(err)[:120]
                    else:crit='kept (could not render a still: %s)'%(LAST_ERR[0] if LAST_ERR else '')
                except Exception as e:crit='kept (critique error %s)'%repr(e)[:80]
            scenes[i]=spec;reps[i]={'critique':crit,'ok':True,'model':who,'attempts':r.get('attempts'),'problems':r.get('problems',[]),'idea':spec.get('idea')}
        except Exception as e:reps[i]={'ok':False,'error':str(e)[:300]}
    with cf.ThreadPoolExecutor(max_workers=max(2,len(PROV))) as ex:list(ex.map(one,range(len(lines))))
    rep['scenes']=reps;rep['seconds']=round(time.time()-t0)
    if any(s is None for s in scenes):rep['failed']='scenes not drawn: %s'%[i for i,s in enumerate(scenes) if s is None];return None,rep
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

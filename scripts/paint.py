"""Paint step: look cell (once) + scene cell (once per script line) -> scenes.js. The engine only executes what the cells drew.
Scene calls run in parallel across providers; each scene is retried on every other provider before it counts as undrawn.
A line that no provider can draw fails the video (exit 5): it stays unpublished and the failure is recorded. No template fallback exists.
usage: python3 scripts/paint.py <video dir> [topic]"""
import sys,os,json,re,time,threading,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import router,scene_cell,look_cell

import base64,subprocess,tempfile,shutil
CRIT="""You drew scene %d of a vertical explainer video (canvas 720 wide x 1280 tall) for this line: "%s"
Here is your drawing exactly as the viewer sees it (the image; the caption bar is laid over the bottom 280 px). Your drawing spec was:
%s
Programmatic facts about the spec (geometry only): %s
Judge it as a viewer would. Defects to look for: any part of the subject cut off by the frame edge; a subject that is not recognisable at a glance; stray marks, orphan shapes or dashes; text sitting on top of drawing; low contrast; the figure lost or on the edge; big empty areas.
Return ONLY a short JSON object: {"defects":["short plain description of each defect, at most 6, empty list if the scene works"]}"""

def _bb(e):
    k=e.get('k');s=float(e.get('s',1) or 1);x=float(e.get('x',360));y=float(e.get('y',640))
    if k in('rect','ellipse'):w=float(e.get('w',100))*s;h=float(e.get('h',100 if k=='rect' else 60))*s;return x-w/2,y-h/2,x+w/2,y+h/2
    if k=='circle':r=float(e.get('r',50))*s;return x-r,y-r,x+r,y+r
    if k in('line','poly'):P=e['pts'];xs=[float(q[0]) for q in P];ys=[float(q[1]) for q in P];return min(xs),min(ys),max(xs),max(ys)
    if k=='path':
        d=str(e.get('d',''))
        if re.search(r'[HhVv]',d):return None
        n=[float(v) for v in re.findall(r'-?\d+\.?\d*',d)];xs=n[0::2];ys=n[1::2]
        return (x+s*min(xs),y+s*min(ys),x+s*max(xs),y+s*max(ys)) if xs and ys else None
    if k=='figure':return x-70*s,y-415*s,x+70*s,y
    if k=='text':w=len(str(e.get('text','')))*float(e.get('size',48))*.55;return x-w/2,y-float(e.get('size',48)),x+w/2,y+10
def bounds_problems(spec,tol=12):
    """Cheap programmatic check: elements whose drawn extent crosses the 720x1280 frame edge. Faint (alpha<0.5) shapes and full-width backdrops are ignored. Geometry only (rotation and motion are not modelled)."""
    out=[]
    for j,e in enumerate(spec.get('els',[])):
        try:
            if float(e.get('a',1))<.5:continue
            b=_bb(e)
            if not b:continue
            x0,y0,x1,y1=b
            if e.get('k') in('rect','ellipse','circle') and (x1-x0)>=600:continue
            for lab,v in(('left',-x0),('right',x1-720),('top',-y0),('bottom',y1-1280)):
                if v>tol:out.append('element %d (%s) extends about %d px past the %s edge'%(j,e.get('k'),v,lab))
        except Exception:continue
    return out

CRIT2="""Scene %d of a vertical explainer video (720x1280) for the line: "%s". The image is the rendered frame (a caption bar covers the bottom). List its defects: subject cut off by the frame edge, subject not recognisable, stray marks or orphan dashes, text over the drawing, low contrast, figure lost. Facts: %s. Reply ONLY {"defects":["..."]} (at most 6, [] if none)."""
CRIT3="""Does this image have visible defects (cut off at the frame edge, unrecognisable subject, stray marks, text over drawing)? Reply ONLY {"defects":["..."]}, [] if none."""
DEAD={}   # provider name -> time until which it is skipped (it just answered 429 or nothing)
_GEM=threading.Semaphore(max(1,int(os.environ.get('PAINT_GEMINI_CONC','1'))))   # only N Gemini calls in flight at once: the free tier's per-minute limit bites on bursts
def _defects(t):
    j=json.loads(re.search(r'\{.*\}',t,re.S).group(0));d=j.get('defects')
    if not isinstance(d,list):raise ValueError('defects is not a list')
    return [str(x)[:120] for x in d][:6]
def critic(i,line,spec,bp,b,CP,cfg,BUD,TOTAL=90):
    """Provider-agnostic vision critique: chain over CP (Gemini, NVIDIA vision, any other vision provider with a key). Returns (defects or None, provider name or None, errors).
    Strict JSON, defect list only; a parse failure or empty answer retries with a smaller prompt (3 prompts per provider)."""
    err=[];facts='; '.join(bp) or 'no element crosses the frame edge'
    TEND=time.time()+TOTAL   # the whole chain is capped, not just each call: one slow provider must not eat the scene budget
    prompts=[CRIT%(i,line,json.dumps({k:spec[k] for k in('idea','bg','ground','els') if k in spec})[:6000],facts),CRIT2%(i,line,facts),CRIT3]
    for p in CP:
        if time.time()>TEND:err.append('critique chain time cap reached (%ds), %s not tried'%(TOTAL,p['name']));break
        if DEAD.get(p['name'],0)>time.time():err.append('%s skipped (recently failing)'%p['name']);continue
        gem=p.get('kind')=='gemini'
        for k,ask in enumerate(prompts[:1] if gem else prompts):
            try:
                _e={k:v for k,v in os.environ.items() if k!='TOPIC_BUDGET'}   # the router's deadline must be this call's, not the script writer's 900 s
                _left=int(TEND-time.time())
                if _left<8:err.append('%s not tried: critique chain time cap reached (%ds)'%(p['name'],TOTAL));break
                _b=max(8,min(12 if gem else min(BUD,45),_left))
                rr=router.Router(cfg={'cooldown':cfg.get('cooldown',{}),'providers':[p]},env=_e,budget=_b,timeout=max(8,min(_b,60)),max_wait=int(os.environ.get('PAINT_WAIT_CAP','20')))
                t,_w=rr.chat([{'role':'user','content':ask,'image':b}],json_mode=True,validate=_defects)
                return _defects(t),p['name'],err
            except Exception as e:
                m=repr(e);err.append('%s try %d: %s'%(p['name'],k+1,m[:160]))
                if 'HTTP 429' in m or 'request rejected' in m:DEAD[p['name']]=time.time()+240;break
        else:
            pass
    return None,None,err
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
def attempt_timeout(left, http_timeout):
    """Seconds one attempt may take: never more than a third of what the scene has left."""
    return int(max(20, min(float(http_timeout), max(0.0, float(left)) / 3.0)))


def classify_failures(bad):
    """Name the failure: budget, quality, or both. Returns (headline, kind, [(scene, class)])."""
    def _is_budget(g):
        return ('draw capacity' in g) or ('budget' in g and 'used up' in g)
    classes = [(i, 'budget' if all(_is_budget(x) for x in g) else ('quality' if not any(_is_budget(x) for x in g) else 'mixed'))
               for i, g in bad]
    kinds = {c for _, c in classes}
    head = ('draw budget exhausted' if kinds == {'budget'}
            else 'quality gate failed' if kinds == {'quality'}
            else 'quality gate failed, with scenes that also ran out of draw budget')
    return head, ('budget' if kinds == {'budget'} else 'quality' if kinds == {'quality'} else 'mixed'), classes


def run(d,topic,lines,out_cfg=None,fake=None):
    cfg=router.load_config();PROV=[p for p in cfg['providers'] if p.get('enabled',True) and not p.get('critique_only') and not p.get('probe_only') and os.environ.get(p['key_env'])]
    if fake:PROV=[{'name':'fake:stub'}]
    PROBE=[] if fake else [p for p in cfg['providers'] if p.get('enabled',True) and p.get('probe_only') and os.environ.get(p['key_env'])]
    BUD=int(os.environ.get('PAINT_BUDGET','170'));ROUNDS=int(os.environ.get('PAINT_ROUNDS','3'))
    def R(p):
        if fake:return fake
        return router.Router(cfg={'cooldown':cfg.get('cooldown',{}),'providers':[p]},budget=BUD,max_wait=int(os.environ.get('PAINT_WAIT_CAP','20')),timeout=_ATTEMPT_TIMEOUT[0] or int(os.environ.get('PAINT_HTTP_TIMEOUT','120')))
    DRAW_BUDGET=float(os.environ.get('PAINT_DRAW_TOTAL','600'));ORD={'ok':{},'cool':{}}
    HTTP_TIMEOUT=int(os.environ.get('PAINT_HTTP_TIMEOUT','120'));_ATTEMPT_TIMEOUT=[0]   # one slow provider may not eat a third of what the scene has left
    def _order(now,start):   # learned order: the provider that answered most recently first, providers still in cooldown last; start only breaks ties
        idx={p['name']:k for k,p in enumerate(PROV)}
        def key(p):
            n=p['name'];c=ORD['cool'].get(n,0)
            return (1 if c>now else 0,-ORD['ok'].get(n,0),(idx[n]-start)%len(PROV))
        return sorted(PROV,key=key)
    def _note(p,e):
        m=repr(e);n=p['name']
        d=90 if 'HTTP 429' in m else (30 if 'imeout' in m else (60 if 'HTTP 4' in m or 'HTTP 5' in m else 20))
        ORD['cool'][n]=time.time()+d
    def with_providers(fn,start,deadline=None,capmsg=None):
        err=[]
        for r in range(ROUNDS):
            order=_order(time.time(),start)
            for p in order:
                if deadline and time.time()>deadline:raise RuntimeError('draw capacity: %s used up after %d attempt(s): %s'%(capmsg or ('per-scene draw budget %.0fs'%DRAW_BUDGET),len(err),' | '.join(err)))
                now=time.time();c=ORD['cool'].get(p['name'],0)
                if c>now and any(ORD['cool'].get(q['name'],0)<=now for q in order):
                    err.append('%s: not tried, still in cooldown for another %.0fs'%(p['name'],c-now));continue
                _ATTEMPT_TIMEOUT[0]=attempt_timeout(deadline-time.time(),HTTP_TIMEOUT) if deadline else HTTP_TIMEOUT
                _g=p.get('kind')=='gemini'
                if _g:_GEM.acquire()
                try:
                    out=fn(R(p));ORD['ok'][p['name']]=time.time();ORD['cool'].pop(p['name'],None);return out,p['name']
                except Exception as e:_note(p,e);err.append('%s: %s'%(p['name'],repr(e)[:200]))
                finally:
                    if _g:_GEM.release()
        raise RuntimeError('draw capacity: all %d attempt(s) failed: %s'%(len(err),' | '.join(err)))
    LOOK_BUDGET=float(os.environ.get('PAINT_LOOK_BUDGET','600'))   # one call for the whole video's look: if no provider answers it in this long, the run is in an outage, not drawing a hard topic
    t0=time.time();STAGE_BUDGET=float(os.environ.get('PAINT_STAGE_BUDGET','900'));STAGE_END=t0+STAGE_BUDGET   # the whole draw stage is capped, so a starved run ends with a named reject instead of the job's step timeout
    rep={'providers':[p['name'] for p in PROV],'scenes':[],'stage_budget_s':STAGE_BUDGET,'probe':{}}
    for p in PROBE:   # a probe-only provider earns its place in the chain only if one cheap call answers; otherwise it is not tried at all
        try:
            _t=time.time();_pr=router.Router(cfg={'cooldown':cfg.get('cooldown',{}),'providers':[p]},budget=max(1.0,min(45.0,STAGE_END-time.time())),timeout=40)
            _pr.chat([{'role':'user','content':'Reply with {"ok":true} and nothing else.'}],json_mode=True)
            _ping=time.time()-_t
            _t2=time.time();_dr=router.Router(cfg={'cooldown':cfg.get('cooldown',{}),'providers':[p]},budget=max(1.0,min(60.0,STAGE_END-time.time())),timeout=45)
            _out,_who=_dr.chat([{'role':'user','content':'Draw one flat scene. Return ONLY JSON: {"bg":"#0b0b12","ops":[{"op":"rect","box":[100,200,400,600],"color":"#f4f4f8"}]}'}],json_mode=True)
            import json as _j;_probe_spec=_j.loads(_out)
            if not isinstance(_probe_spec,dict) or not _probe_spec.get('ops'):
                raise RuntimeError('answered the ping but its throwaway draw carried no ops: %s'%str(_out)[:120])
            PROV=[p]+PROV;rep['probe'][p['name']]='ping %.1fs, throwaway draw %.1fs with %d ops, put in the draw chain'%(_ping,time.time()-_t2,len(_probe_spec['ops']))
        except Exception as e:rep['probe'][p['name']]='not in the draw chain: %s: %s'%(type(e).__name__,str(e)[:160])
    for _n,_why in rep['probe'].items():print('probe-only %s: %s'%(_n,_why),flush=True)   # a probe failure with a reason beats a model silently missing
    rep['providers']=[p['name'] for p in PROV]
    look=None
    try:
        (look,lr),who=with_providers(lambda r:look_cell.draw_look(r,topic,lines),0,min(STAGE_END,time.time()+LOOK_BUDGET),'look cell budget %.0fs'%LOOK_BUDGET);rep['look']={'model':who,**lr}
    except Exception as e:rep['look']={'error':str(e)[:800]}
    if not look:
        if not ORD['ok']:rep['failed']='model outage: no provider answered at all during the draw stage (look cell gave up after %.0fs)'%LOOK_BUDGET;rep['outage']=True
        else:rep['failed']='look cell could not draw'
        return None,rep
    ctx='\nVISUAL IDENTITY of this video (decided by the art director; keep to it): mood: %s. Background %s to %s, ink %s, accent %s. Figure staging: %s. Motion style: %s.\n'%(look['mood'],look['bg_top'],look['bg_bottom'],look['ink'],look.get('accent',''),look['staging'],look['motion'])
    style={'shirt':look.get('shirt','#2F6FE4'),'cap':look.get('cap','#E5484D'),'accent':look.get('accent','#2FA66A'),'ink':look['ink'],'bg':look['bg_top'],'cam':look['camera'],'pal':0}
    scenes=[None]*len(lines);reps=[None]*len(lines)
    _VP=[p for p in cfg['providers'] if p.get('enabled',True) and p.get('vision') and os.environ.get(p['key_env'])];CBUD=int(os.environ.get('PAINT_CRIT_BUDGET','90'))
    CP=[p for p in PROV if p.get('kind')=='gemini']+_VP   # critique chain: Gemini, then every vision provider we hold a key for (NVIDIA vision; any other added to providers.json with vision:true)
    def one(i):
        if time.time()>STAGE_END:reps[i]={'ok':False,'error':'draw capacity: draw stage budget %.0fs used up before scene %d was drawn'%(STAGE_BUDGET,i)};return
        DL=min(time.time()+DRAW_BUDGET,STAGE_END)
        CAP=('per-scene draw budget %.0fs'%DRAW_BUDGET) if time.time()+DRAW_BUDGET<=STAGE_END else ('draw stage budget %.0fs'%STAGE_BUDGET)
        try:
            (spec,r),who=with_providers(lambda rr:(lambda sr:(sr if sr[0] else (_ for _ in ()).throw(RuntimeError(str(sr[1])[:120]))))(scene_cell.draw_scene(rr,lines,i,ctx=ctx)),i,DL,CAP)
            spec.setdefault('bg',{'top':look['bg_top'],'bottom':look['bg_bottom']});spec['bg']=spec['bg'] or {'top':look['bg_top'],'bottom':look['bg_bottom']}
            if look.get('ground') and not spec.get('ground'):spec['ground']=look['ground']
            crit='skipped';gate=None;critic_by=None;crit_s=0.0;crit_err=[]
            if not fake and os.environ.get('PAINT_CRITIQUE','1')=='1':
                gate=[];crit='passed';T0=time.time();SB=int(os.environ.get('PAINT_SCENE_BUDGET','600'));floor_only=False   # SB: seconds of critique and redraw per scene; past it the gate fails with that reason
                for n in range(3):   # evaluation 0, redraw, evaluation 1, redraw, evaluation 2 (max 2 redraws)
                    bp=bounds_problems(spec)
                    if time.time()-T0>SB:gate.append('critique time budget (%ds) used up'%SB);crit='GATE FAILED';break
                    try:b=render_still(spec,lines[i],style)
                    except Exception as e:b=None;LAST_ERR[:]=[repr(e)[:150]]
                    if not b:gate.append('could not render a still: %s'%(LAST_ERR[0] if LAST_ERR else ''));crit='GATE FAILED';break
                    _c0=time.time();dfx,who_c,err=critic(i,lines[i],spec,bp,b,CP,cfg,CBUD,int(os.environ.get('PAINT_CRIT_TOTAL','90')));crit_s+=time.time()-_c0;crit_err=crit_err+[e for e in err if e not in crit_err][:8]
                    if dfx is None:   # no vision critique answered: floor-only for this scene, the geometry check still drives redraws
                        floor_only=True;dfx=[];gate.append('no vision critique answered (floor-only): %s'%'; '.join(err)[-300:])
                    else:critic_by=who_c
                    if not dfx and not bp:break
                    if n==2:gate.append('defects remain after 2 redraws: %s'%'; '.join(dfx+bp)[:250]);crit='GATE FAILED';break
                    fix=ctx+'\nYOUR PREVIOUS DRAWING of this scene (JSON): %s\nA review of its rendered still found these defects: %s. Redraw the scene so every one is fixed, keep the same visual identity, keep the subject recognisable, and keep every element inside the 720x1280 frame.\n'%(json.dumps({k:spec[k] for k in('idea','bg','ground','els') if k in spec})[:5000],'; '.join(dfx+bp))
                    try:
                        (sp2,_r2),_w2=with_providers(lambda rr:(lambda sr:(sr if sr[0] else (_ for _ in ()).throw(RuntimeError(str(sr[1])[:120]))))(scene_cell.draw_scene(rr,lines,i,ctx=fix)),i,DL,CAP)
                        sp2['bg']=sp2.get('bg') or spec['bg'];sp2['ground']=sp2.get('ground') or spec.get('ground');spec=sp2;crit='redrawn %d'%(n+1)
                    except Exception as e:gate.append('redraw %d failed: %s'%(n+1,str(e)[:120]));crit='GATE FAILED';break
                if crit!='GATE FAILED' and floor_only:crit='floor-only'
            scenes[i]=spec;reps[i]={'critique':crit,'critic':critic_by,'critique_s':round(crit_s,1),'critic_err':crit_err[:8],'gate':gate,'ok':True,'model':who,'attempts':r.get('attempts'),'problems':r.get('problems',[]),'idea':spec.get('idea')}
        except Exception as e:reps[i]={'ok':False,'error':str(e)[:4000]}   # keep every provider's own error: a truncated list hides which provider failed and why
    with cf.ThreadPoolExecutor(max_workers=max(2,len(PROV))) as ex:list(ex.map(one,range(len(lines))))
    rep['scenes']=reps;rep['seconds']=round(time.time()-t0)
    rep['gate_mode']='floor-only (no vision critique answered for at least one scene)' if any(r and r.get('critique')=='floor-only' for r in reps) else ('vision critique by '+', '.join(sorted({r['critic'] for r in reps if r and r.get('critic')})) if any(r and r.get('critic') for r in reps) else 'not run')
    bad=[(i,r['gate']) for i,r in enumerate(reps) if r and r.get('ok') and r.get('critique')=='GATE FAILED']
    if bad and not any(s is None for s in scenes):
        # A scene can fail because its drawings were rejected, or because the providers ran out the
        # clock. Those are different failures with different fixes, so say which one it was.
        head,kind,classes=classify_failures(bad)
        rep['failed']=head+': '+'; '.join('scene %d (%s): %s'%(i,c,'; '.join(g)) for (i,g),(_i,c) in zip(bad,classes))[:600]
        rep['failure_class']=kind
        rep['gate_failed']=True;return None,rep
    if any(s is None for s in scenes):
        _sb=any(r and 'draw stage budget' in str(r.get('error','')) for r in reps)
        rep['failed']='draw capacity: scenes not drawn: %s%s; per-provider errors are in those scene entries'%([i for i,s in enumerate(scenes) if s is None],(' (draw stage budget %.0fs used up)'%STAGE_BUDGET) if _sb else ' (every provider refused or timed out)')
        if not ORD['ok']:rep['failed']='model outage: no provider answered at all during the draw stage (%s)'%rep['failed'];rep['outage']=True
        return None,rep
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
    spec,rep=run(d,topic,lines,fake=fake);rep['reasoning_answers']=sorted(set(router.REASONING_HITS));json.dump(rep,open(d+'/paint_report.json','w'),indent=1)
    if not spec:print('PAINT FAILED:',rep.get('failed'),flush=True);sys.exit(6 if rep.get('gate_failed') else (7 if rep.get('outage') else 5))
    json.dump(spec['look'],open(d+'/look.json','w'),indent=1)
    open(d+'/scenes.js','w').write('const SPEC='+json.dumps({k:spec[k] for k in('title','style','scenes')})+';\n'+open('engine/templates.js').read())
    print('PAINT OK %d scenes in %ss; look: %s'%(len(lines),rep.get('seconds'),spec['look']['mood']),flush=True)

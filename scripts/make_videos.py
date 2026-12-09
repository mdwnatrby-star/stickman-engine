"""usage: python3 scripts/make_videos.py --channel channel.json --count 4 [--out videos]
One command: topics -> script -> voice -> render -> self-review -> (regenerate if weak) -> fingerprint saved. No input needed, nothing asks the user anything.
Series are rotated so consecutive videos come from different series. Output list in <out>/<date>/index.txt."""
import sys,json,os,subprocess,datetime,re,argparse,time
sys.path.insert(0,os.path.dirname(__file__));import fp,topics
ap=argparse.ArgumentParser();ap.add_argument('--channel',default='channel.json');ap.add_argument('--count',type=int,default=1);ap.add_argument('--out',default='videos');a=ap.parse_args()
ch=json.load(open(a.channel));slug_=re.sub(r'[^a-z0-9]+','-',ch.get('name','channel').lower()).strip('-');ST='state/'+slug_;os.makedirs(ST,exist_ok=True)   # per-channel dedupe state, committed to the repo
a.count=min(a.count,int(ch.get('max_per_day',2)))   # daily cap per channel (default 2): output volume is itself a mass-production signal
day=datetime.date.today().isoformat();os.makedirs(a.out+'/'+day,exist_ok=True)
def sh(*c,**e):subprocess.check_call(list(c),env={**os.environ,'STATE_DIR':ST,**{k:str(v) for k,v in e.items()}})
def stages(d,voice):
    m=json.load(open(d+'/meta.json'));env=dict(SPEED=m['speed'],GAP=m['gap'],JOBS=os.environ.get('JOBS','6'))
    for s in('audio','render','encode'):sh('bash','scripts/build_parallel.sh',d,voice,STAGE=s,**env)
    sh('node','scripts/render.mjs',d,'thumb')   # d/thumb.png: caption-free hook frame for the upload
made=[]
spent=0
def gen_with_retries(title,d,voice,bump):
    """gen.py exit codes: 0 ready, 3 draft rejected (unsupported claims, thin facts, too close to an earlier video),
    4 = every free LLM endpoint was unavailable for the whole per-topic budget (gen.py TOPIC_BUDGET), other = crash.
    Outage: wait with growing pauses and retry the SAME topic (cached drafts are reused), up to OUTAGE_WAIT seconds (default 3600) per run, then stop honestly."""
    global spent
    k=0
    while True:
        rc=subprocess.call(['python3','scripts/gen.py',title,d,voice],env={**os.environ,'STATE_DIR':ST,'SEED_BUMP':str(bump),'TOPIC_JSON':'approvals/%s/%s/topic.json'%(slug_,re.sub(r'[^a-z0-9]+','-',title.split('|')[0].lower()).strip('-')[:40])})
        if rc in(0,3):return rc
        k+=1;w=min(60*2**k,600)
        if spent+w>float(os.environ.get('OUTAGE_WAIT',3600)):raise SystemExit('LLM outage longer than OUTAGE_WAIT, stopping without a draft for: '+title)
        print('gen.py rc=%d (LLM outage or crash), pause %ds then retry same topic'%(rc,w),flush=True);time.sleep(w);spent+=w
def reject(title,d,why):
    open(ST+'/rejects.tsv','a',encoding='utf8').write('%s\t%s\t%s\n'%(day,title,why[:400]));topics.mark(title,ST+'/topics_done.txt');print('REJECTED topic',title,'->',why[:200],flush=True)
    if '|' in title:raise SystemExit('planned topic rejected, stopping so it can be inspected and fixed instead of burning the plan: '+title)   # plan topics are chosen deliberately; do not fall through to random ones
for n in range(a.count):
    s=ch['series'][(len(fp.load(ST+'/index.tsv'))+n)%len(ch['series'])];voice=ch.get('voice','am_michael');ok=False
    for pick in range(6):   # a rejected draft, or a render that still fails its own review after 3 tries, drops the topic; the next fresh topic is tried; nothing is shown to anyone
        if not topics.plan_next(ST) and os.environ.get('ALLOW_UNPLANNED','0')!='1':raise SystemExit('no planned topic left: the factory only renders approved topics (stage 1 approval). Add rows to state/%s/plan.tsv upstream.'%slug_)
        title=topics.fresh({'type':'plan'} if topics.plan_next(ST) else s['source'],seed=n+int(day.replace('-',''))+pick*13,state=ST)   # a content plan, when present, is the source
        slug=re.sub(r'[^a-z0-9]+','-',title.split('|')[0].lower()).strip('-')[:40];d='%s/%s/%s'%(a.out,day,slug);AP='approvals/%s/%s'%(slug_,slug)
        # STAGE 1: topic + hook vetting. Nothing is written, voiced or rendered for a topic whose article cannot answer its hook.
        row=[r for r in topics.plan_rows(ST) if r[1]==title]
        if not row:raise SystemExit('refusing unplanned topic (no approved plan row): '+title)
        os.makedirs(AP,exist_ok=True)
        tj=AP+'/topic.json';ok1=os.path.exists(tj) and json.load(open(tj)).get('pass')
        if not ok1:
            rc=subprocess.call(['python3','scripts/vet_topic.py',title,row[0][3].rstrip('?')+'?',tj],env={**os.environ,'STATE_DIR':ST})
            ok1=(rc==0)
        if not ok1 and os.path.exists(tj) and any(('unavailable' in w or 'no LLM' in w) for w in json.load(open(tj)).get('llm',{}).get('why',[])):
            os.remove(tj);raise SystemExit('stage 1 vetting needs a model and no provider answered; topic NOT dropped, stopping honestly: '+title)
        if not ok1:
            why=json.load(open(tj)) if os.path.exists(tj) else {};why='; '.join(why.get('det',{}).get('why',[])+why.get('llm',{}).get('why',[])) or 'vetting could not run'
            open(ST+'/rejects.tsv','a',encoding='utf8').write('%s\t%s\tSTAGE 1 vetting failed (dropped before any script): %s\n'%(day,title,why[:300]));topics.mark(title,ST+'/topics_done.txt');print('STAGE 1 REJECT',title,'->',why[:200],flush=True);continue
        if gen_with_retries(title,d,voice,0)==3:   # STAGE 2: the writer builds the script from the vetted spine; its gates run inside
            reject(title,d,open(d+'/rejected.txt',encoding='utf8').read().replace('\n',' || ') if os.path.exists(d+'/rejected.txt') else 'LLM unavailable');continue
        _pt=subprocess.call(['python3','scripts/paint.py',d,title.split('|')[0]],env={**os.environ,'STATE_DIR':ST})   # look cell + scene cell draw every scene; no template exists to fall back on
        if _pt==7:raise SystemExit('model outage: no model answered for the whole draw stage; topic NOT dropped and no further topics spent, stopping honestly: '+title)
        if _pt:reject(title,d,'%s; video stays unpublished (see paint_report.json)'%((json.load(open(d+'/paint_report.json')).get('failed') if os.path.exists(d+'/paint_report.json') else None) or 'scene cell could not draw every line'));continue
        bad=[subprocess.call(['python3','scripts/approve.py',k,d,AP]) for k in('script','scenes')]   # seal the package: records checks and hashes; fails only if the package is incomplete
        if any(bad):raise SystemExit('package incomplete, factory stops and reports (it does not substitute or rewrite): '+'; '.join(json.load(open('%s/%s.json'%(AP,k))).get('why',[''])[0] for k,b in zip(('script','scenes'),bad) if b))
        if subprocess.call(['python3','scripts/approve.py','verify',d,AP]):raise SystemExit('package hashes do not match, factory stops and reports')
        stages(d,voice)   # executor: voice, render, encode, thumbnail. Exactly once, no regenerate-on-weak loop.
        subprocess.call(['python3','scripts/floor_check.py',d])   # deterministic floor check (no LLM): duration, frames, black/frozen, audio, narrator in frame, nothing across the edge
        subprocess.call(['python3','scripts/check.py',d]);weak=[w for w in json.load(open(d+'/weak.json')) if not w.startswith('overflow')]
        json.dump({'render_measurements_flagged':weak},open(AP+'/render.json','w'),indent=1)   # recorded measurements; Main decides on hand-over
        ok=True;break
    if not ok:raise SystemExit('no acceptable topic found after 6 tries')
    m=json.load(open(d+'/meta.json'));L=json.load(open(d+'/lines.json'))
    import lens;_dur=round(json.load(open(d+'/timeline.json'))['end'],1);m['len_profile']=lens.NAME;m['duration_s']=_dur;m['render_scale']=os.environ.get('RENDER_SCALE','1');json.dump(m,open(d+'/meta.json','w'),indent=1)
    open(ST+'/ab.tsv','a',encoding='utf8').write('%s\t%s\t%s\t%.1f\t%s\n'%(day,title.split('|')[0],lens.NAME,_dur,m['render_scale']))   # A/B log: which length profile each video used
    rec=fp.make(d,m['seq'],m['hue'],m['pal'],m['speed'],L);fp.append(ST+'/index.tsv',rec,title)
    open(ST+'/frames.tsv','a',encoding='utf8').write('%s\t%s\t%s\n'%(d,L[0],L[-1]))   # opener and closer, compared by check.py
    subprocess.call(['python3','scripts/imgsim.py','add',d+'/out.mp4',os.path.basename(d),ST+'/imgsig.tsv'])   # frame signatures for the image-similarity gate in check.py
    srcu=m.get('source_url','');open(d+'/publish.txt','w',encoding='utf8').write("TITLE: %s\n\nDESCRIPTION:\n%s\n\nSource: %s (Wikipedia, CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/). %s\nDisclosure: This video was made with AI (script, voice and animation). Not medical, legal or financial advice. Label as AI-generated where the platform asks (TikTok: AIGC label; YouTube: altered or synthetic content question).\n\nREVIEW BEFORE PUBLISHING: open the source, confirm each fact; claims are checked against the source text by word overlap and direction rules only.\n"%(m.get('display') or title.split('|')[0],' '.join(L[1:4]),srcu,('Script: the narration is adapted from the Wikipedia article under CC BY-SA 4.0 (sentences quoted and shortened, units spelled out); animation and voice are ours. This video is licensed CC BY-SA 4.0 as an adaptation. RIGHTS STATUS: extractive script, needs a rights check before publishing.' if m.get('gates',{}).get('emergency') else 'Original script and animation, written as a retelling.')))
    open(d+'/publish.txt','a',encoding='utf8').write('\nLENGTH TEST: profile %s, duration %.1f s (log the same name with views and average %% viewed)\n'%(lens.NAME,_dur))
    subprocess.call(['python3','scripts/publish_cell.py',d,AP]);_pj=json.load(open(AP+'/publish.json')) if os.path.exists(AP+'/publish.json') else {'ok':False}
    _nk=len(re.findall(r'"icon": ?"none"',open(d+'/scenes.js').read()))
    _pl=_pj.get('playlist','not produced (no model answered), not guessed') if _pj.get('ok') else 'not produced (no model answered), not guessed'
    _tg=', '.join(_pj.get('tags',[])) if _pj.get('ok') else 'not produced'
    _tc=('title matches script' if _pj.get('title_ok') else 'suggested title: '+(_pj.get('title_fix') or '(none)')) if _pj.get('ok') else 'not produced'
    open(d+'/publish.txt','a',encoding='utf8').write('\nPLAYLIST: %s\nTAGS: %s\nTITLE CHECK (publish cell): %s\nWEAK POINTS (recorded): scenes are model-drawn and can look uneven; AI-made script, voice and animation; claims are checked against the source by word overlap only.\n'%(_pl,_tg,_tc))
    _fl=json.load(open(d+'/floor.json')) if os.path.exists(d+'/floor.json') else {'ok':False,'failed':['floor check did not run']}
    _pr=json.load(open(d+'/paint_report.json')) if os.path.exists(d+'/paint_report.json') else {}
    open(d+'/publish.txt','a',encoding='utf8').write('\nQUALITY GATE: %s. Floor check (no LLM): %s\n'%(_pr.get('gate_mode','unknown'),('PASS' if _fl.get('ok') else 'FAIL, '+' | '.join(_fl.get('failed',[])))+(' (warnings: '+' | '.join(_fl.get('warnings',[]))+')' if _fl.get('warnings') else '')))
    _sj=json.load(open(AP+'/script.json'));_rj=json.load(open(AP+'/render.json'))['render_measurements_flagged'];_blk=list(_sj.get('publish_blockers',[]))+([] if _fl.get('ok') else ['floor check failed: '+' | '.join(_fl.get('failed',[]))])+(['render measurements flagged: '+'; '.join(_rj)] if _rj else [])+(['safety wording flags: '+', '.join(m.get('safety_flags',[]))] if m.get('safety_flags') else [])
    open(d+'/publish.txt','a',encoding='utf8').write('\nHAND-OVER (recorded by the packaging step, no decision made here): publish_eligible=%s\n%s\nRecorded observations from the cells (not vetoes): %s\n'%('YES' if not _blk else 'NO, hold',' ; '.join(_blk),' | '.join(_sj.get('notes',[]))[:800]))
    open(ST+'/series.tsv','a',encoding='utf8').write('%s\t%s\t%s\n'%(day,s['id'],title))   # topic spread, read by audit.py
    topics.mark(title,ST+'/topics_done.txt');made.append((d+'/out.mp4',title,s['id']))
open('%s/%s/index.txt'%(a.out,day),'w').write('\n'.join('%s\t%s\t%s'%x for x in made)+'\n')
print('\n'.join('%s  [%s] %s'%(x[0],x[2],x[1]) for x in made))

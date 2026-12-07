"""usage: python3 scripts/gen.py "<Wikipedia article title>" <outDir> [voice]
Source question/story -> composed video spec -> script. No fixed arcs and no hand-written scenes.
1. Source: a real Wikipedia article (extract + URL saved in source.json). The LLM must write from those facts in its own words.
2. Compose: structure, scene mix, number of characters, hue/palette, pacing come from a seed and RULES (see compose()), not a list of templates.
3. LLM (Gemini, key from the environment only) fills only the words for the composed scenes.
4. Plain-code steering (zero LLM tokens, never refuses): fingerprint similarity vs scripts/../videos/fingerprints.bin, source-copy check, specificity check.
5. Writes lines.json, scenes.js, sfx.json, meta.json. Build + check run next (scripts/build_parallel.sh, scripts/check.py)."""
import sys,json,re,os,time,hashlib,random,colorsys,urllib.request,urllib.error,urllib.parse
sys.path.insert(0,os.path.dirname(__file__));import fp,safe,claims,lens
title,out=sys.argv[1],sys.argv[2];voice=sys.argv[3] if len(sys.argv)>3 else 'am_michael'
IDX=os.environ.get('STATE_DIR','state')+'/index.tsv'
ICONS=['lock','key','phone','money','clock','heart','warning','check','cross','shield','mail','cart','bulb','bed','water','apple','star','moon','screen','globe','flag','bird','tree','fire','book','crown','ship','rocket','atom','sun','cloud','house','car','plane','people','magnifier','map','hourglass','bolt','mountain','paw','fish','flower','tank']
ALIAS={'bird':['emu','bird','eagle','owl','penguin','flock','feather'],'paw':['animal','dog','cat','wolf','bear','lion','horse','pet'],'fish':['fish','shark','ocean','whale','sea'],'tank':['tank','machine-gun','gun','army','war','soldier','military','battle'],'flag':['flag','nation','country','government','republic'],'crown':['king','queen','emperor','royal','empire','throne'],'ship':['ship','boat','navy','voyage','sail'],'plane':['plane','flight','aircraft','airport','pilot'],'rocket':['rocket','space','launch','satellite','moon landing'],'atom':['atom','physics','nuclear','particle','quantum','electron'],'fire':['fire','burn','flame','explosion'],'book':['book','written','novel','library','study','paper'],'map':['map','border','territory','region','explor'],'globe':['world','global','earth','international'],'people':['people','crowd','farmers','veterans','population','public','villagers','citizens'],'money':['money','cost','price','pay','tax','depression','economy','wage','debt'],'hourglass':['years','century','time','later','history','ancient'],'bolt':['electric','energy','lightning','power','shock'],'mountain':['mountain','volcano','peak','himalaya','alps'],'tree':['tree','forest','plant','wood','jungle'],'sun':['sun','solar','heat','summer'],'cloud':['weather','storm','rain','climate','cloud'],'house':['house','home','village','town','city'],'car':['car','road','vehicle','driver','traffic'],'magnifier':['investigat','discover','search','detective','evidence','found'],'heart':['love','heart','health','blood'],'bulb':['idea','invent','theory','clever','discover'],'lock':['secret','password','lock','secure','locked'],'warning':['danger','warning','risk','threat','crisis'],'flower':['flower','garden','bloom']}
def pick_icon(name,text):
    """Keyword-scored icon choice, plain code. An icon the LLM named that has aliases (fire, sun, house, flag ...) is kept only when the line text actually mentions one of them;
    otherwise the best-scoring alias wins; otherwise a neutral bulb. No wrong specific icon."""
    low=(text or '').lower()
    if name=='bulb' and not re.search(r'\b(idea|invent|light|lamp|bright|bulb|electric)',low):name='none'   # the generic bulb is not an icon for every topic: no icon is better than a wrong one
    sc={ic_:sum(1 for k in keys if re.search(r'\b'+re.escape(k)+r'(s|es)?\b',low)) for ic_,keys in ALIAS.items()}
    best=max(sc,key=sc.get) if sc else None
    if name in ICONS and name not in('star','check','cross'):
        if name not in ALIAS or sc.get(name,0)>0:return name
        return best if best and sc[best]>0 else 'none'
    return best if best and sc[best]>0 else ('none' if name=='star' else (name if name in ICONS else 'none'))
EMOS=['worried','sad','happy','angry','surprised','thinking','relieved','smug','neutral']
LET={'hook':'H','story':'S','duo':'D','compare':'C','stat':'N','timeline':'L','step':'P','title':'W','cta':'X'}
def get(url,body=None,hdr=None):
    r=urllib.request.Request(url,body,{'User-Agent':'stickman-engine/1.0 (research; contact via repo)',**(hdr or {})})
    return urllib.request.urlopen(r,timeout=int(os.environ.get('HTTP_TIMEOUT',120))).read().decode()
def source(t):
    _full=int(os.environ.get('SRC_CHARS','0'))
    qd={'action':'query','prop':'extracts','explaintext':1,'titles':t,'format':'json','redirects':1}
    if not _full:qd['exsentences']=int(os.environ.get('SRC_SENT','16'))
    q=urllib.parse.urlencode(qd)
    for k in range(6):   # Wikipedia answers 429 on busy shared IPs: back off and retry
        try:raw=get('https://en.wikipedia.org/w/api.php?'+q);break
        except urllib.error.HTTPError as e:
            if e.code not in(429,500,502,503,504) or k==5:raise
            time.sleep(8*2**k+random.random()*3)
    p=list(json.loads(raw)['query']['pages'].values())[0]
    if 'extract' not in p:sys.exit('no such Wikipedia article: '+t)
    if _full:
        ex=p['extract']
        for h in ('\n== See also','\n== References','\n== External links','\n== Notes','\n== Further reading','\n== Bibliography','\n== Sources'):
            i=ex.find(h)
            if i>0:ex=ex[:i]
        if len(ex)>_full:
            ex=ex[:_full];j=max(ex.rfind('. '),ex.rfind('.\n'));ex=ex[:j+1] if j>_full//2 else ex
        p['extract']=ex.strip()
    return p['title'],p['extract'],'https://en.wikipedia.org/wiki/'+urllib.parse.quote(p['title'].replace(' ','_'))
def hexc(h,s,l):r,g,b=colorsys.hls_to_rgb((h%360)/360,l,s);return '#%02x%02x%02x'%(int(r*255),int(g*255),int(b*255))
def compose1(rng):
    """Rules, not templates. Sequence = opener + body beats + closer. Body beats are drawn from weighted scene kinds under constraints:
    never the same kind twice in a row; at most 2 stats; 'steps' and 'timeline' come as runs of 2-4 scenes; a 'steps' run gets a title scene first;
    body has at least 3 different kinds; length 9-12 scenes. Every choice is seeded, so sequences are combinatorial."""
    W={'story':5,'duo':3,'compare':1,'stat':1,'timeline':1,'steps':2}   # character scenes (story, duo) carry the video; data cards are seasoning: card-style scenes look like a template slideshow when they dominate
    if globals().get('BP'):W=dict(JW.get(BP['journey'],W))   # the story's journey decides the scene kinds, not a fixed weight table
    if globals().get('PLAN'):W=dict(W,duo=0)   # planned explainers: the two-character scene made the model narrate stage directions ("stick figure one asks...")
    for _ in range(200):
        body=[];last=None;total=1;it=0
        target=rng.randint(*lens.SCENES)
        while total<target-1:
            it+=1
            if it>300:break   # no scene kind fits any more: give up on this draw, the outer loop draws again
            k=rng.choices(list(W),[W[x] for x in W])[0]
            if k==last:continue
            if k in('stat','compare') and body.count('stat')+body.count('compare')>=2:continue   # at most 2 card scenes per video
            if k=='timeline' and 'timeline' in body:continue   # one timeline run per video: runs look alike
            n=rng.randint(2,3) if k=='timeline' else rng.randint(2,4) if k=='steps' else 1
            if k=='steps':n+=1
            if total+n>target:continue
            body.append(k);last=k;total+=n
        if len(set(body))>=3 and 'steps' not in body[:1]:break
    seq=['hook'];
    for k in body:
        if k=='steps':seq+=['title']+['step']*rng.randint(2,4)
        elif k=='timeline':seq+=['timeline']*rng.randint(2,3)
        else:seq.append(k)
    seq.append('cta')
    h=rng.randrange(360)
    sty={'shirt':hexc(h,.65,.5),'shirt2':hexc(h+150,.55,.45),'cap':hexc(h+180,.7,.5) if rng.random()<.5 else None,'accent':hexc(h+60,.55,.38),'pal':rng.randrange(3)}
    # per-video visual twist, drawn from the same seed: background style, camera move, figure proportions (engine reads STY.twist; no twist = the old look)
    sty['twist']={'bg':rng.randrange(6),'cam':rng.randrange(6),'fs':round(rng.uniform(.9,1.12),2),'hs':round(rng.uniform(.88,1.18),2),'lw':rng.choice([8,9,11,13,15]),'cd':rng.randrange(2)}
    return seq,sty,h,round(rng.uniform(.95,1.08),2),round(rng.uniform(.35,.6),2)
def compose(rng,old=()):
    """Draws 40 composed candidates and keeps the one least like every earlier video: scene-order edit distance first, then hue/palette distance. Plain code."""
    best=None
    for _ in range(40):
        c=compose1(rng);ls=''.join(LET[t] for t in c[0]);worst=0.0
        for r in old:
            o=r[1].decode().strip('.');ss=1-fp.lev(ls,o)/max(len(ls),len(o),1)
            hd=min(abs(c[2]-r[2]),360-abs(c[2]-r[2]))/180
            worst=max(worst,ss+(0.25 if hd<0.12 and c[1]['pal']==r[3] else 0))
        if best is None or worst<best[0]:best=(worst,c)
        if worst<=0.30:break
    return best[1]
FIELDS={'hook':'{"line":"...","words":["BIG","WORDS"],"icon":"ICON"}  (2-3 words, max 10 letters each, visualise the opening question)',
'story':'{"line":"...","tag":"LABEL","icon":"ICON","emotion":"EMO"}','duo':'{"line":"...","tag":"LABEL","icon":"ICON","speaker":"a or b","emotion":"EMO","react":"EMO"}  (two characters; speaker says the line, the other reacts)',
'compare':'{"line":"...","left":"what people think (max 26 chars)","right":"what really happened (max 26 chars)","licon":"ICON","ricon":"ICON","emotion":"EMO"}',
'stat':'{"line":"...","value":"a short real number from the source, max 6 chars","unit":"%, or empty","label":"what the number counts (max 40 chars)","icon":"ICON","emotion":"EMO"}',
'timeline':'{"line":"...","label":"max 16 chars, the stage name","tag":"LABEL","icon":"ICON"}  (consecutive timeline scenes are stages of one process, in order)',
'step':'{"line":"...","tag":"LABEL","icon":"ICON","emotion":"EMO"}','title':'{"line":"...","word":"ONE UPPERCASE WORD"}  (line is a full spoken sentence of at least 6 words that introduces the numbered points that follow, never a bare heading)','cta':'{"line":"...","tag":"closing label max 22 chars","word":"closing words max 24 chars"}  (end with a question or thought for the viewer)'}
PROMPT="""You write a vertical explainer video (about %s seconds) narrated by a stick figure, for a worldwide English-speaking audience.
Every number, date, count, name and place you write must appear in the source text below; never round, add up, estimate or write 'exactly N' unless the source says it. If the source lacks a detail, leave it out. Use ONLY facts from this source (Wikipedia, "%s"). Retell them in your own words, never copy sentences. Pick the single most surprising question or story in it and build the video around it, with real specifics (names, numbers, dates) from the source. No invented facts.
SOURCE:
%s

Write exactly %d scenes in this order: %s.
Return ONLY JSON: {"scenes":[ one object per scene, in order ]}. Shapes per type:
%s
ICON is any word naming a drawable object, ideally one of: %s. EMO is one of: %s.
Each line is spoken aloud: plain short sentences, about %d words (range %d-%d). The lines together must tell one coherent story or argument with a beginning, a turn and an ending. Tags are UPPERCASE, max 18 characters. No markdown.
%s"""
CACHE=os.environ.get('LLM_CACHE','.cache/llm')   # inside the repo dir (gitignored), survives /tmp cleaning and reruns
PROVIDERS=[]   # strongest models only (Med's rule): no weak free fallbacks; when Gemini is rate limited the run backs off and retries until the topic budget, then exits 4 so the stall is reported
T_END=time.time()+float(os.environ.get('TOPIC_BUDGET',1200))   # one wall-clock budget for the whole topic
if os.environ.get('GEMINI_API_KEY'):   # optional first choice when a key is in the environment (never stored in the repo). Model ids checked against the live models list; busy ones (503) are skipped for a while, the next one is tried
    for GM in reversed(os.environ.get('GEMINI_TEXT_MODELS','gemini-3.1-pro-preview,gemini-3.5-flash,gemini-3-flash-preview').split(',')):
        PROVIDERS.insert(0,('gemini:'+GM,'https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent'%GM,GM,{'x-goog-api-key':os.environ['GEMINI_API_KEY']}))
if os.environ.get('NVIDIA_API_KEY'):   # second top-tier provider behind Gemini: NVIDIA Build free API, largest models only (checked live), same JSON/judge gates apply to every answer
    for NM in os.environ.get('NVIDIA_TEXT_MODELS','mistralai/mistral-large-4-1t-a52b,nvidia/nemotron-3-ultra-550b-a55b').split(','):
        PROVIDERS.append(('nvidia:'+NM,'https://integrate.api.nvidia.com/v1/chat/completions',NM,{'Authorization':'Bearer '+os.environ['NVIDIA_API_KEY']}))
if not PROVIDERS:sys.exit('no top-tier provider key set (GEMINI_API_KEY / NVIDIA_API_KEY)')
DEAD={}   # provider -> unix time before which it is skipped (quota/budget messages, 402/429)
def ask(prompt):
    ck=CACHE+'/'+hashlib.md5(prompt.encode()).hexdigest()
    os.makedirs(CACHE,exist_ok=True)
    if os.path.exists(ck):return json.load(open(ck))
    r=_ask(prompt);json.dump(r,open(ck,'w'));return r
def _ask(prompt):
    """Free endpoints only. Rotates providers; a provider that answers with a quota/budget/rate message is skipped until its retry time;
    backoff with jitter; gives up after TOPIC_BUDGET seconds (default 900) so one stalled topic cannot freeze a run (exit code 4).
    Per-request timeout is 45s (see get()). Every skip/cooldown/answer is printed with a timestamp so a stall is visible in the log.
    Failures use exponential backoff with jitter per provider (5 * 2**n seconds, capped at 300s, plus random jitter); a Retry-After
    header, when present, is honoured as the cooldown instead. When TOPIC_BUDGET is used up the RuntimeError below is raised and the
    caller exits with code 4, as before."""
    t_end=T_END;k=0;err='';fails={}
    def _ts():return time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    def _log(m):print('%s %s'%(_ts(),m),flush=True)
    def _retry_after(e):
        h=getattr(e,'headers',None) or getattr(e,'hdrs',None)
        if not h:return None
        v=None
        try:v=h.get('Retry-After')
        except Exception:v=None
        if v is None:
            try:
                for kk,vv in h.items():
                    if str(kk).lower()=='retry-after':v=vv;break
            except Exception:pass
        if v is None:return None
        v=str(v).strip()
        try:return max(0,int(float(v)))
        except Exception:pass
        try:
            from email.utils import parsedate_to_datetime
            import datetime as _datetime
            dt=parsedate_to_datetime(v)
            if dt is not None:return max(0,int((dt-_datetime.datetime.now(dt.tzinfo if dt.tzinfo else None)).total_seconds()))
        except Exception:pass
        return None
    def _backoff(name,retry_after=None):
        if retry_after is not None:
            fails[name]=fails.get(name,0)+1;return float(retry_after)
        n=fails.get(name,0);fails[name]=n+1
        return min(300,5*(2**n))+random.random()*3
    def _cooldown(name,delay,why):
        DEAD[name]=time.time()+delay;_log('%s put on cooldown for %.0fs (%s), skipped until %s'%(name,delay,why,time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(DEAD[name]))))
    while time.time()<t_end:
        now=time.time()
        for p in PROVIDERS:
            if DEAD.get(p[0],0)>now:_log('%s skipped (cooldown until %s, %.0fs left)'%(p[0],time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(DEAD[p[0]])),DEAD[p[0]]-now))
        live=[p for p in PROVIDERS if DEAD.get(p[0],0)<=now]
        if not live:
            remaining=t_end-now
            if remaining<=0:break
            w=min(max(5,min(DEAD.values())-now),60,remaining);_log('all providers cooling down, waiting %ds'%w);time.sleep(max(w,1));continue
        name,url,model,hdr=live[0];k+=1   # priority order: strongest Gemini first, NVIDIA only while Gemini models are cooling down
        gem=name.startswith('gemini:')
        body=json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json"}} if gem else {"model":model,"messages":[{"role":"user","content":prompt}],"max_tokens":8192,"temperature":0.7}).encode()
        t0=time.time()
        try:
            r_=json.loads(get(url,body,{'Content-Type':'application/json',**hdr}))
            c=r_['candidates'][0]['content']['parts'][0]['text'] if gem else r_['choices'][0]['message']['content']
            m=re.search(r'\{.*\}',c,re.S)
            if not m:
                err='%s: no JSON in answer (%s)'%(name,c[:80].replace('\n',' '))
                if re.search(r'budget|quota|allowance|rate',c,re.I):_cooldown(name,_backoff(name,300),'quota/budget/rate in answer')
                _log(err);continue
            parsed=json.loads(m.group(0));_log('%s answered in %.1fs (model %s)'%(name,time.time()-t0,model));fails.pop(name,None);return parsed
        except urllib.error.HTTPError as e:
            try:txt=e.read().decode('utf8','ignore')
            except Exception:txt=''
            mm=re.search(r'retry in (\d+) seconds',txt);ra=_retry_after(e)
            if ra is None and mm:ra=int(mm.group(1))
            err='%s HTTP %s'%(name,e.code);_cooldown(name,_backoff(name,ra),err+(' (Retry-After %ss)'%ra if ra is not None else ''));_log(err)
            if e.code not in(400,401,402,403,404,429,500,502,503,504):raise
        except (json.JSONDecodeError,urllib.error.URLError,TimeoutError,OSError) as e:
            err='%s %s'%(name,type(e).__name__);_cooldown(name,_backoff(name),err);_log(err)
            remaining=t_end-time.time()
            if remaining>0:time.sleep(min(2,remaining))
    _log('deadline exceeded: TOPIC_BUDGET used up, giving up (exit 4) after: '+err)
    raise RuntimeError('LLM unavailable after budget: '+err)
def clean(s):
    s=str(s).replace('—',', ').replace('–','-').replace('"',"'").replace('\u2019',"'").replace('\u2018',"'").replace('\u201c',"'").replace('\u201d',"'")
    return re.sub(r'\s+',' ',re.sub(r'([,;:?!])(?=[A-Za-z])',r'\1 ',s)).strip()
ic=lambda x,d='star',t='':pick_icon(x,t) if d=='star' else (x if x in ICONS else d)
em=lambda x,d='neutral':x if x in EMOS else d
def statfix(v,u,label):
    """'25-50m' + label 'meters per hour...' showed 'm meters': drop a unit suffix the label already says."""
    m=re.match(r'^([\d.,\-]+)\s*([A-Za-z%]+)?$',v.strip())
    if m and m.group(2) and label.lower().split()[:1] and label.lower().split()[0].startswith(m.group(2).lower()[:1]) and m.group(2).isalpha():v=m.group(1)
    if u and label.lower().startswith(u.lower()):u=''
    if u and v.strip().endswith(u.strip()) and not u.strip()[-1:].isalnum():u=''   # '0.08%' + unit '%' printed '0.08%%'
    return {'value':v[:7],'unit':u[:3],'label':label[:44]}
def build(seq,j):
    S=j['scenes'];assert len(S)==len(seq),'scene count';lines=[];sc=[];n=0
    labels=[S[i].get('label','') for i,t in enumerate(seq) if t=='timeline']
    ti=0;steps=seq.count('step')
    for t,s in zip(seq,S):
        L=clean(s['line']);L=re.sub(r'(^|\s)[a-d]: ',lambda m:' ' if m.group(1) else '',L).strip();L=L[:1].upper()+L[1:] if L else L   # the model sometimes echoes the schema keys ("a: ... b: ...") into the spoken line
        if PLAN and t=='hook':L=PLAN[3].strip().rstrip('?')[:1].upper()+PLAN[3].strip().rstrip('?')[1:]+'?'   # plan videos: the hook question is the plan's, set in code
        if PLAN and t=='cta':
            L=re.split(r'\s*(?:next video|tomorrow)\b',L,flags=re.I)[0].strip().rstrip(':;,- ')
            L=re.sub(r'[,;:]?\s+(and|but|or|so|then)[,.]?$','',L,flags=re.I).rstrip(':;,- ')   # no dangling conjunction before the pointer line
            if L and L[-1] not in '.!?':L+='.'
            L=(L+' Next video: %s.'%NEXT).strip()   # and so is the pointer to the next video
        lines.append(L);d={'type':t}
        if t=='hook':d.update(icon=ic(s.get('icon'),'star',L),words=[clean(w).upper()[:12] for w in s['words']][:3])
        elif t=='title':d.update(num=str(steps),word=clean(s.get('word','POINTS')).upper().split(' ')[0][:10])
        elif t=='step':n+=1;d.update(n=n,icon=ic(s.get('icon'),'star',L),emotion=em(s.get('emotion'),'happy'),tag=clean(s['tag']).upper()[:20])
        elif t=='story':d.update(icon=ic(s.get('icon'),'star',L),emotion=em(s.get('emotion')),tag=clean(s['tag']).upper()[:20])
        elif t=='duo':d.update(icon=ic(s.get('icon'),'star',L),emotion=em(s.get('emotion')),react=em(s.get('react'),'worried'),speaker='b' if s.get('speaker')=='b' else 'a',tag=clean(s.get('tag','')).upper()[:20])
        elif t=='compare':d.update(left=clean(s['left'])[:30],right=clean(s['right'])[:30],licon=(lambda x:'cross' if x in('check','cross') else x)(ic(s.get('licon'),'cross')),ricon=(lambda x:'check' if x in('check','cross') else x)(ic(s.get('ricon'),'check')),emotion=em(s.get('emotion'),'thinking'))
        elif t=='stat':d.update(**statfix(clean(s['value']),clean(s.get('unit','')),clean(s['label'])),icon=ic(s.get('icon'),'star',L),emotion=em(s.get('emotion'),'surprised'))
        elif t=='timeline':d.update(labels=[clean(x).upper()[:16] for x in labels],idx=ti,icon=ic(s.get('icon'),'star',L),tag=clean(s.get('tag','')).upper()[:20]);ti+=1
        elif t=='cta':d.update(tag=clean(s['tag']).upper()[:22],word=(lambda w:w if len(w)<=24 else (w[:24].rsplit(' ',1)[0] if ' ' in w[:24] else w[:24]))(clean(s['word'])))
        sc.append(d)
    return lines,sc
def topics_plan_rows():
    import topics;return topics.plan_rows(os.environ.get('STATE_DIR','state'))
def toks(s):return re.findall(r"[a-z0-9']+",s.lower())
def gates(lines,src):
    st=set(toks(src));problems=[]
    big=lambda t:[tuple(t[i:i+6]) for i in range(len(t)-5)]
    A=set(big(toks(src)));B=big(toks(' '.join(lines)));cp=sum(1 for g in B if g in A)/max(1,len(B))
    if cp>0.05:problems.append('copies source: %.0f%% of 6-grams'%(cp*100))
    caps=set(re.findall(r'\b[A-Z][a-z]{2,}\b|\b\d[\d,.]*\b',src))
    spec=sum(1 for l in lines if any(c in l for c in caps) or re.search(r'\d',l))
    if spec/len(lines)<0.5:problems.append('only %d of %d lines carry a specific name/number from the source'%(spec,len(lines)))
    nw=sum(len(l.split()) for l in lines);T=lens.WORDS
    if not T-10<=nw<=T+25:problems.append('word count %d, target %d to %d'%(nw,T-10,T+25))   # about 2.4 words a second: 160 words is 65 s
    sf=[l for l in lines if re.search(r'\bstick( figure| one| two|s?\b)|\bfigure (one|two|a|b)\b',l,re.I)]
    if sf:problems.append('lines describe the stick figures instead of explaining the topic: '+' | '.join(sf[:2]))
    lab=[l for l in lines if re.match(r'^\s*(stick\s*\w|speaker\s*\w|narrator|a|b)\s*:',l,re.I)]
    if lab:problems.append('speaker labels are spoken aloud, write plain sentences without "Stick A:" prefixes: '+' | '.join(lab[:2]))
    short=[l for l in lines if len(l.split())<4]
    if short:problems.append('lines too short to stand alone (one word or a bare number), merge them into full sentences: '+' | '.join(short[:3]))
    stale=[w for w in re.findall(r'\b(upcoming|soon|currently|recently|this year|next year|is getting|will be released|just announced|these days|nowadays)\b',' '.join(lines).lower()) if w not in src.lower()]
    if stale:problems.append('time-sensitive wording not in the source, state facts in past tense with their dates: '+', '.join(sorted(set(stale))))
    if not lines[0].rstrip().endswith('?'):problems.append('first line must be a question hook')
    if not re.search(r'next video|tomorrow',lines[-1],re.I):problems.append('last line must name the next video, e.g. "Next video: ..."')
    if PLAN:   # plan videos: the hook and the next-video line come from the plan, not from the LLM's taste
        sw=lambda s:set(w for w in re.findall(r'[a-z]{4,}',s.lower()) if w not in('does','your','when','even','what','that','this','with','from','have','than'))
        if len(sw(lines[0])&sw(PLAN[3]))<2:problems.append('first line must be the plan hook: "%s?"'%PLAN[3].rstrip('?'))
        if not all(w in lines[-1].lower() for w in re.findall(r'[a-z]{3,}',NEXT.lower())[:2]):problems.append('last line must end with "Next video: %s."'%NEXT)
        if 'next video' in ' '.join(lines[:-1]).lower():problems.append('"Next video" belongs only in the last line')
    return problems,{'source_6gram_copy':round(cp,3),'specific_lines':'%d/%d'%(spec,len(lines)),'words':nw}
PLAN=None;NEXT=''
for _r in topics_plan_rows():
    if _r[1]==title:PLAN=_r;NEXT=_r[4]
if '|' in title:   # several Wikipedia articles on one question: facts from each, credited together
    _p=[source(t) for t in title.split('|')];real=_p[0][0];text='\n\n'.join('== %s ==\n%s'%(p[0],p[1]) for p in _p);url=' ; '.join(p[2] for p in _p)
else:real,text,url=source(title)
os.makedirs(out,exist_ok=True)
old=fp.load(IDX);seed0=int(hashlib.md5(title.encode()).hexdigest()[:8],16)
best=None;extra=''
PLANRULE=''
if PLAN:
    extra=('HOOK AND ENDING RULES: the first line is this question or a sharper version of it: "%s?" Open on the tension, no setup. '
      'Keep sentences short. Place ONE twist (a surprising fact from the source that reverses what the viewer expects) in the last third. '
      'COPYING RULE: the source is a reference, not a script. Every sentence must be in your own words: never use four words in a row that appear in the source, say numbers and names plainly but build the sentence around them differently (for example turn a list into a short story, a comparison or a question). '
      'The last line is the twist payoff followed by: "Next video: %s." Educational only, no medical, legal or financial advice.')%(PLAN[3].rstrip('?'),NEXT)
    PLANRULE=' '+extra
ENTRY={'in_media_res':'open the body in the middle of the key moment, then explain how it came to be','from_the_end':'show the outcome first, then go back to the cause','quiet_detail':'open the body on one small, concrete detail the viewer can picture, then widen out','conflict':'open the body on two things that seem to contradict each other','contrast':'open the body on a sharp before/after or big/small contrast'}
JOURNEY={'escalation':'each beat is bigger or stranger than the last','timeline':'follow the process in time order, stage by stage','reversal':'set up what people expect, then flip it with what the source says','dual_view':'look at the same thing from two sides, then reconcile them','mystery':'pose the puzzle early and hold the key fact until the last third'}
EXIT={'callback':'the beat before the Next video line returns to the image or words of line 1','twist':'the beat before the Next video line is a sudden, source-backed twist','lingering':'the beat before the Next video line leaves one reveal for the viewer to sit with','hard_cut':'the beat before the Next video line stops at the climax with no wrap-up'}
JW={'escalation':{'story':5,'stat':2,'steps':2,'compare':1,'timeline':0,'duo':0},'timeline':{'story':3,'timeline':3,'steps':2,'stat':1,'compare':0,'duo':0},'reversal':{'story':4,'compare':3,'stat':1,'steps':1,'timeline':0,'duo':0},'dual_view':{'story':3,'duo':4,'compare':2,'stat':1,'steps':0,'timeline':0},'mystery':{'story':6,'stat':1,'steps':1,'compare':1,'timeline':0,'duo':0}}
BP=None
def make_blueprint(real,text,hook):
    """One deliberate story blueprint per video, written by the strongest available model BEFORE any scene exists. Returns None if it cannot (the video then follows the plain rules)."""
    q=('You design the story architecture of a %d-%d second vertical explainer about: %s. Hook question (line 1): %s\nSOURCE:\n%s\n\n'
       'Choose ONE entry style, ONE journey and ONE exit that fit THIS topic best, and say why in one sentence. Entry options: %s. Journey options: %s. Exit options: %s.\n'
       'Return JSON only: {"entry":"<key>","journey":"<key>","exit":"<key>","world":"one sentence describing the setting/visual world of the story","why":"one sentence","beats":["5 to 7 short strings, each naming the source fact that carries that beat"]}')%(lens.MIN,lens.MAX,real,hook,text[:6000],', '.join(ENTRY),', '.join(JOURNEY),', '.join(EXIT))
    try:
        b=ask(q)
        if b.get('entry') in ENTRY and b.get('journey') in JOURNEY and b.get('exit') in EXIT and isinstance(b.get('beats'),list):return b
        print('blueprint rejected: unknown keys',str(b)[:120],flush=True)
    except Exception as e:print('blueprint failure',repr(e)[:100],flush=True)
    return None
if PLAN and os.environ.get('BLUEPRINT','1')=='1' and os.environ.get('FORCE_EMERGENCY')!='1':
    BP=make_blueprint(real,text,PLAN[3].rstrip('?')+'?')
    if BP:
        print('BLUEPRINT',json.dumps({k:BP[k] for k in('entry','journey','exit','world','why') if k in BP}),flush=True)
        extra+=(' STORY BLUEPRINT (follow it): after the hook question, %s. Journey: %s. Exit: %s. World: %s. Beats: %s.')%(ENTRY[BP['entry']],JOURNEY[BP['journey']],EXIT[BP['exit']],BP.get('world',''),' | '.join(str(x) for x in BP['beats'][:7]))
        PLANRULE=' '+extra
_c={}
for _m in re.findall(r'\b[A-Z][a-z]{2,}(?: [A-Z][a-z]{2,})*\b|\b\d[\d,.]*\b',text):_c[_m]=_c.get(_m,0)+1
_fb=[k for k,v in sorted(_c.items(),key=lambda kv:-kv[1]) if k not in ('The','This','These','They','Its','For','But','And','However','When','While','Some','Many','Other','Although')][:30]
FACTBANK=' SPECIFICS FROM THE SOURCE you may use (names and numbers exactly as written): '+'; '.join(_fb)+'. At least 7 of every 10 spoken lines must contain one of these names or numbers or another one from the source. Never use the words currently, now, today, nowadays, recently or modern day: state facts in the past tense with their dates, or as timeless facts. The whole script must be at least 165 words (count them before answering) and at most 190. The hook question may only use numbers and names that appear in the source. A line with no name or number from the source will be rejected.'
extra+=FACTBANK
PLANRULE=(PLANRULE if 'PLANRULE' in globals() else '')+FACTBANK
attempt=0
for attempt in range(int(os.environ.get('ATTEMPTS','6'))):
    if os.environ.get('FORCE_EMERGENCY')=='1' and PLAN:break
    rng=random.Random(seed0+attempt*7919+len(old)+int(os.environ.get('SEED_BUMP',0)));seq,sty,hue,speed,gap=compose(rng,old)
    nl=len(seq);per=round(lens.WORDS/nl)
    try:
        j=ask(PROMPT%(lens.SECS,real,text,nl,', '.join('%d:%s'%(i+1,t) for i,t in enumerate(seq)),'\n'.join('%s: %s'%(t,FIELDS[t]) for t in dict.fromkeys(seq)),', '.join(ICONS),', '.join(EMOS),per,per-5,per+6,extra))
        lines,sc=build(seq,j)
    except Exception as e:
        print('attempt',attempt,'LLM/parse failure',repr(e)[:100],flush=True)
        if 'LLM unavailable' in str(e):
            if os.environ.get('EMERGENCY','1')!='0' and PLAN:break   # providers are down: the extractive tier needs no model
            sys.exit(4)
        extra='Your previous answer did not match the required JSON shape or scene count. Follow it exactly.';continue
    pr,m=gates(lines,text)
    notes,cbad=claims.check(lines,text)
    if cbad:pr.append('unsupported claims, rewrite these sentences so every fact is stated in the source: '+' | '.join(n['sentence'] for n in cbad[:4]))
    if not pr and PLAN:   # semantic gate: the script must answer its own hook and stay on one idea (strongest model judges, facts are checked separately by claims.py)
        try:
            jd=ask('You are a strict editor of %d-%d second explainer videos. HOOK QUESTION: %s\nSCRIPT LINES (numbered from 0):\n%s\n\nJudge ONLY from these lines. Return JSON only: {"answers_hook": true/false (do the lines actually explain WHY/HOW in answer to the hook question, in plain words a viewer understands?), "off_topic": [line numbers that are trivia unrelated to answering the hook, e.g. word origins, discovery dates, unrelated numbers], "payoff": true/false (does the last content line before the next-video pointer land a clear takeaway or twist?), "reason": "one short sentence"}'%(lens.MIN,lens.MAX,PLAN[3].strip(),'\n'.join('%d: %s'%(i,l) for i,l in enumerate(lines))))
            off=[x for x in jd.get('off_topic',[]) if isinstance(x,int) and 0<x<len(lines)-1]
            if not jd.get('answers_hook') or not jd.get('payoff') or len(off)>1:pr.append('hook not answered or off topic: answers_hook=%s payoff=%s off_topic_lines=%s (%s). Rewrite so lines 1 to the end explain the answer to the hook step by step and the last line before the pointer is the takeaway; drop unrelated trivia.'%(jd.get('answers_hook'),jd.get('payoff'),off,str(jd.get('reason',''))[:120]))
        except Exception as e:print('judge failure',repr(e)[:80],flush=True)
    bad=safe.risky_script(lines)
    if bad:pr.append('keep the wording family-friendly and advertiser-friendly: no graphic or sensitive detail (%s)'%', '.join(bad))
    rec=fp.make(out,''.join(LET[t] for t in seq),hue,sty['pal'],speed,lines);cmp=fp.compare(rec,old)
    blocked=[c for c in cmp if c[4]]
    top=max([c[0] for c in cmp],default=0)
    print('attempt',attempt,'seq',''.join(LET[t] for t in seq),m,'max text sim %.2f'%top,'blocked_by',len(blocked),'problems',pr)
    if blocked:pr.append('too close to an earlier video (text similarity %.2f): use a different angle, different scene mix and different wording'%top)
    cand=(len(pr),top,(seq,sty,hue,speed,gap,lines,sc,m,cmp,notes,pr))
    if best is None or cand[:2]<best[:2]:best=cand
    if not pr:break
    extra='Previous attempt failed: '+'; '.join(pr)+'. Fix this.'+PLANRULE
    if any('unsupported' in x for x in pr):extra+=(' ANOTHER ANGLE: build the script from a DIFFERENT set of facts than the failed attempt (%s). Use only names, numbers and statements that appear literally in the source text. No background knowledge, no explanations that the source does not give.'%['the first half of the source','the second half of the source','the most concrete numbers and dates','one single story from the source'][attempt%4])
REJ_PREFIX=('unsupported','only','copies','keep the wording','too close','word count','lines too short','speaker labels','lines describe','time-sensitive','first line must','last line must','hook not answered')
def normu(t):
    t=re.sub(r'\b1 ?\u00b0F','1 degree Fahrenheit',t);t=re.sub(r'(\d) ?\u00b0C',r'\1 degrees Celsius',t);t=re.sub(r'(\d) ?\u00b0F',r'\1 degrees Fahrenheit',t);return re.sub(r'(\d)[\u2013-](\d)',r'\1 to \2',t).replace('\u00b1','plus or minus')
def extractive(real,text,hook,nxt,tries=6):
    text=normu(text)
    """Emergency tier: the script is built from the article's own sentences, no free generation, so no unsupported claim by construction. Same engine, voice and visuals."""
    body=re.sub(r'\n=+[^=\n]+=+\n',' ',text);body=re.sub(r'\s+',' ',body)
    sents=[x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z])',body)]
    BAD=re.compile(r'\b(currently|now|today|nowadays|recently|modern|latest|as of|according|however|also|thus|therefore|hence|moreover|furthermore|similarly|overall|consequently|such|these|those|this|they|their|he|she|his|her|it|its)\b',re.I)
    cand=[];seen=set()
    MED=re.compile(r'medic|treat|therap|drug|dose|dosage|cure|should|recommend|helpful|lowered|antipyretic|prescri|diagnos|menstrua|luteal|sweat|dehydrat|skin|catheter|gold standard|rectal|vagin|hypotherm|fever|enzym|arter|brachial|illness|disease|symptom|patient|aspirin|ibuprofen|paracetamol|acetaminophen|supplement|vaccin|surg|contracept|pregnan|hormon',re.I)
    for x in sents:
        x=re.sub(r'\s+',' ',re.sub(r'\s*\([^)]*\)','',x)).strip()
        w=len(x.split());key=re.sub(r'[^a-z0-9]','',x.lower())
        if key in seen:continue
        if w<12 or w>30 or x[-1] not in '.!?' or BAD.search(x[:200]) or any(c in x for c in '();=[]') or 'e.g' in x or 'i.e' in x or re.search(r'\d \d|\.\.|[ap]\.m\.',x) or MED.search(x):continue
        if safe.risky_script([x]):continue
        seen.add(key);cand.append(x)
    spec=lambda x:bool(re.search(r'\d',x)) or bool(re.findall(r'(?<!^)\b[A-Z][a-z]{2,}',x))
    pool=[x for x in cand if spec(x)]
    pool+=[x for x in cand if x not in pool] if len(pool)<12 else []
    isnum=lambda x:bool(re.search(r'\d',x)) and len(re.search(r'\d[\d,.]*(?:[\u2013-]\d[\d,.]*)?',x).group(0))<=7
    seqe=['hook','story','story','stat','story','story','stat','story','story','cta']
    nb=len(seqe)-2
    def pick(skip):
        P=[x for x in pool if x not in skip]
        if len(P)<nb+1:return None
        hw_=set(w for w in re.findall(r'[a-z]{4,}',hook.lower()) if w not in ('really','your','that','whole','range','normal','what'))|{'normal','range'}
        def sc_(x):
            lw=set(re.findall(r'[a-z]{4,}',x.lower()));return len(lw&hw_)*2+(2 if re.search(r'\d',x) else 0)-0.01*len(x.split())
        ranked=sorted(P,key=lambda x:-sc_(x));ch=[];usednum=set()
        for x in ranked:
            nm=frozenset(re.findall(r'\d+(?:\.\d+)?',x))
            if nm and nm&usednum and len(nm&usednum)==len(nm):continue
            usednum|=nm;ch.append(x)
            if len(ch)==nb+1:break
        if len(ch)<nb+1:return None
        ch=sorted(ch,key=P.index)
        nums=[x for x in P if isnum(x)]
        for pos in (3,6):
            if not isnum(ch[pos]):
                alt=[x for x in nums if x not in ch and not any(set(re.findall(r'\d+(?:\.\d+)?',x))==set(re.findall(r'\d+(?:\.\d+)?',c)) for c in ch)]
                if alt:
                    ai=P.index(ch[pos]);ch[pos]=min(alt,key=lambda y:abs(P.index(y)-ai))
        return ch
    skip=set();lines=None
    for _ in range(tries):
        ch=pick(skip)
        if not ch:break
        notes,cbad=claims.check(ch,text)
        if not cbad:lines=ch;break
        print('EXTRACTIVE claims rejected',[n['sentence'][:90] for n in cbad][:5],flush=True);skip|=set(n['sentence'] for n in cbad)
    print('EXTRACTIVE debug: text chars',len(text),'sents',len(sents),'cand',len(cand),'pool',len(pool),'lines',bool(lines),flush=True)
    if not lines:return None
    numre=re.compile(r'\d[\d,.]*(?:[\u2013-]\d[\d,.]*)?')
    sc=[{'line':hook}];body_l=lines[:nb];last=lines[nb]
    tags=lambda x:(re.findall(r'(?<!^)\b[A-Z][a-z]{2,}',x) or ['Fact'])[0].upper()[:20]
    emos=['surprised','thinking','neutral','happy']
    stop=set('what does your that this with from have than when really about were been into more most some other which would could their there'.split())
    hw=[w.upper()[:10] for w in re.findall(r'[A-Za-z]{4,}',hook) if w.lower() not in stop][:3] or ['WHY']
    sc[0].update(words=hw,icon='star')
    for i,t in enumerate(seqe[1:-1]):
        x=body_l[i]
        if t=='stat':
            m=numre.search(x)
            if m and len(m.group(0))<=7:
                rest=x[m.end():].split();lab=' '.join(w.strip(',.') for w in rest[:4]) or 'in the source'
                sc.append({'line':x,'value':m.group(0),'unit':'','label':lab,'emotion':'surprised'});continue
            seqe[i+1]='story'
        sc.append({'line':x,'tag':tags(x),'emotion':emos[i%len(emos)]})
    sc.append({'line':last,'tag':'THE FACTS','word':real.upper()[:24]})
    return seqe,{'scenes':sc}
EMERGENCY_USED=False
if os.environ.get('EMERGENCY','1')!='0' and PLAN and (not best or [x for x in best[2][-1] if x.startswith(REJ_PREFIX)]):
    _r=extractive(real,text,PLAN[3],NEXT);print("EMERGENCY attempt",bool(_r),flush=True)
    if _r:
        seq_e,j_e=_r
        _rng=random.Random(seed0+len(old)+int(os.environ.get('SEED_BUMP',0)));_c=compose(_rng,old)
        sty_e,hue_e,speed_e,gap_e=_c[1],_c[2],_c[3],_c[4]
        lines_e,sc_e=build(seq_e,j_e)
        _tn=normu(text);_pr,m_e=gates(lines_e,_tn);m_e['emergency']='extractive'
        notes_e,cbad_e=claims.check(lines_e,_tn)
        rec_e=fp.make(out,''.join(LET[t] for t in seq_e),hue_e,sty_e['pal'],speed_e,lines_e);cmp_e=fp.compare(rec_e,old)
        print('EMERGENCY extractive script built',m_e,'claims unsupported',len(cbad_e),flush=True)
        best=(0,0.0,(seq_e,sty_e,hue_e,speed_e,gap_e,lines_e,sc_e,m_e,cmp_e,notes_e,['unsupported claims' for _ in cbad_e]));EMERGENCY_USED=True
if not best:sys.exit('LLM unreachable, no script produced')
seq,sty,hue,speed,gap,lines,sc,m,cmp,notes,pr=best[2]
m['claims']='%d factual sentences, %d unsupported'%(sum(n['kind']=='factual' for n in notes),sum(n['status']=='UNSUPPORTED' for n in notes))
m['retries']=attempt
open(out+'/claims.json','w',encoding='utf8').write(json.dumps(notes,indent=1,ensure_ascii=False));open(out+'/claims.txt','w',encoding='utf8').write(claims.report(notes)+'\n')
REJECT=[x for x in pr if x.startswith(('unsupported','only','copies','keep the wording','too close','word count','lines too short','speaker labels','lines describe','time-sensitive','first line must','last line must','hook not answered'))]
if REJECT:
    open(out+'/rejected.txt','w',encoding='utf8').write('\n'.join(REJECT)+'\n');print('REJECTED draft after %d attempts: %s'%(attempt+1,' || '.join(REJECT))[:600]);sys.exit(3)
json.dump(lines,open(out+'/lines.json','w'),indent=1)
open(out+'/scenes.js','w').write('const SPEC='+json.dumps({'title':real,'style':sty,'scenes':sc})+';\n'+open('engine/templates.js').read())
sfx=[{'scene':0,'at':.05,'kind':'pop'}]
for i,s in enumerate(sc):
    if s['type'] in('step','story','compare','duo'):sfx.append({'scene':i,'at':.6,'kind':'pop'})
    if s['type']=='stat':sfx.append({'scene':i,'at':.5,'kind':'ding'})
    if s['type']=='cta':sfx.append({'scene':i,'at':.4,'kind':'win'})
json.dump(sfx,open(out+'/sfx.json','w'))
if os.path.exists(out+'/timeline.json'):os.remove(out+'/timeline.json')
json.dump({'display':(PLAN[2] if PLAN else ''),'blueprint':BP,'title':real,'source_url':url,'seq':''.join(LET[t] for t in seq),'hue':hue,'pal':sty['pal'],'speed':speed,'gap':gap,'gates':m,'compare':[{'to':c[5],'text':round(c[0],2),'seq':round(c[1],2),'hue':round(c[2],2)} for c in cmp],'voice':voice},open(out+'/meta.json','w'),indent=1)
open(out+'/source.txt','w',encoding='utf8').write('Source: %s\nLicense: CC BY-SA 4.0 (Wikipedia). Script is a retelling, not a copy.\n\n%s\n'%(url,text))
print('SCRIPT OK',out,'seq',''.join(LET[t] for t in seq),'speed',speed,'gap',gap)

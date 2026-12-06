"""Topic engine. Finds a fresh topic per series from real sources (Wikipedia), deduped in code against state/<channel>/topics_done.txt.
Sources: wikipedia_onthisday (today's events, changes every day), wikipedia_category (members of a category), wikipedia_random.
A topic qualifies if the article has a long enough extract (enough facts to build a story). No LLM tokens."""
import sys;sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)));import safe,json,os,random,urllib.request,urllib.parse,urllib.error,datetime,re
UA={'User-Agent':'stickman-engine/1.0 (https://github.com/mdwnatrby-star/stickman-engine; topic engine, low volume)'}
def api(**q):
    import time
    q.update(format='json')
    for w in range(6):
        time.sleep(0.4)   # polite spacing: Wikimedia throttles bursts
        try:return json.loads(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(q),headers=UA),timeout=60).read())
        except urllib.error.HTTPError as e:
            if e.code!=429:raise
            time.sleep(min(60,max(5*(w+1),int(e.headers.get('Retry-After','0') or 0))))
def done(path='state/topics_done.txt'):
    return set(open(path).read().splitlines()) if os.path.exists(path) else set()
def candidates(src,rng):
    t=src['type']
    if t=='wikipedia_onthisday':
        d=datetime.date.today();j=json.loads(urllib.request.urlopen(urllib.request.Request('https://api.wikimedia.org/feed/v1/wikipedia/en/onthisday/selected/%02d/%02d'%(d.month,d.day),headers=UA),timeout=60).read())
        return [p['title'].replace('_',' ') for e in j.get('selected',[]) for p in e.get('pages',[])][:60]
    if t=='wikipedia_category':
        def mem(cat,ty):return [m['title'] for m in api(action='query',list='categorymembers',cmtitle=cat,cmlimit=200,cmtype=ty)['query']['categorymembers']]
        out=mem(src['name'],'page')
        subs=mem(src['name'],'subcat')
        for sub in rng.sample(subs,min(6,len(subs))):out+=mem(sub,'page')   # one level down: wide pool
        return out
    if t=='wikipedia_top':
        out=[];d=datetime.date.today().replace(day=1)
        for k in range(rng.randint(1,6)):   # a random past month's most viewed articles
            d=(d-datetime.timedelta(days=1)).replace(day=1)
            try:j=json.loads(urllib.request.urlopen(urllib.request.Request('https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/%d/%02d/all-days'%(d.year,d.month),headers=UA),timeout=60).read())
            except Exception:continue
            out+=[a['article'].replace('_',' ') for a in j['items'][0]['articles'][:300] if ':' not in a['article'] and a['article']!='Main_Page']
        return out
    return [m['title'] for m in api(action='query',list='random',rnnamespace=0,rnlimit=30)['query']['random']]
LOWV=re.compile(r"\b(is|was) (an?|the) [^.]{0,80}?\b(company|corporation|brand|subsidiary|retailer|franchise|conglomerate|manufacturer|restaurant chain|hotel|resort|record label|television network|broadcast(?:ing)? network|commercial|publisher|bank|airline|slang|meme|neologism|colloquial|internet phenomenon|hospital|university|college|school|committee|council|forum|organi[sz]ation|council|stadium|airport|railway station|video game console|console|television series|film series|album|song|single)\b",re.I)
LOWT=re.compile(r"\b\d{4}[\u2013\-/]\d{2,4}\b|\b(derby|division|divisione|league|season|championship|cup|F\.?C\.?|Institute of|Association of|Society of|Council of|Committee|District|Township|Railway station|County)\b",re.I)
def lowvalue(title,extract):
    """Plain-code value filter: skip pages that are about a brand, company, venue, slang term, or a committee. Prefer concepts and events with a lesson or a surprise."""
    return bool(re.search(r'\(born |\b(team|club|franchise|singer|actor|actress|rapper|footballer|politician)\b',extract[:220])) or bool(LOWV.search(extract[:260])) or bool(LOWT.search(title))
def story_score(extract):
    low=extract.lower();return len(re.findall(r'\b1\d{3}\b|\b20\d\d\b',extract))+3*len(re.findall(r'\b(because|caused|discovered|despite|surprising|unexpected|first|mistake|accident|experiment|paradox|effect|myth|nobody|never)\b',low))
def plan_rows(state):
    """state/<channel>/plan.tsv, tab separated: date, Wikipedia titles joined by |, display title, hook question, next video's display title."""
    p=state+'/plan.tsv'
    return [l.split('\t') for l in open(p,encoding='utf8').read().splitlines() if l.count('\t')>=4] if os.path.exists(p) else []
def plan_next(state):
    """First planned topic not yet made or rejected, or None. The plan is the engine's source when it has rows left."""
    used=done(state+'/topics_done.txt')
    for r in plan_rows(state):
        if r[1] not in used:return r[1]
    return None
def fresh(src,seed=0,min_chars=1600,state='state',tries=0):
    if src.get('type')=='plan':
        t=plan_next(state)
        if t:return t
        src={'type':'wikipedia_top'}   # plan exhausted: fall back to the pageviews source
    rng=random.Random(seed);used=done(state+'/topics_done.txt');c=[x for x in candidates(src,rng) if x not in used and not x.startswith(('List of','Category:'))];rng.shuffle(c)
    skipped=0;ok=[]
    c=c[:100];views={}
    for i in range(0,len(c),50):   # popularity: last-60-day views for 50 titles per request
        try:
            for pg in api(action='query',prop='pageviews',pvipdays=60,titles='|'.join(c[i:i+50]),redirects=1)['query']['pages'].values():views[pg['title']]=sum(v or 0 for v in (pg.get('pageviews') or {}).values())
        except Exception:pass
    c.sort(key=lambda x:-views.get(x,0)*rng.uniform(.5,1.5))
    for t in c[:40]:
        p=list(api(action='query',prop='extracts',explaintext=1,exsentences=16,titles=t,redirects=1)['query']['pages'].values())[0]
        if safe.risky(p['title'],p.get('extract','')):skipped+=1;continue   # silent steering: pick another topic, nothing is shown or refused
        if lowvalue(p['title'],p.get('extract','')):continue   # silent: another topic
        if len(p.get('extract',''))>=min_chars and 'may refer to' not in p['extract'][:300]:
            import math;ok.append((story_score(p['extract'])+4*math.log10(1+views.get(p['title'],0)),p['title']))
            if len(ok)>=6:break   # best of six valid candidates: highest story score wins
    if ok:return max(ok)[1]
    if src['type']!='wikipedia_random':return fresh({'type':'wikipedia_random'},seed+1,min_chars,state,tries)   # source ran dry: widen silently
    if tries<5:return fresh(src,seed+1,max(900,min_chars-300) if tries>=1 else min_chars,state,tries+1)   # another random batch, then a shorter minimum source
    raise RuntimeError('no topic found')
def mark(title,path='state/topics_done.txt'):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True);open(path,'a',encoding='utf8').write(title+'\n')

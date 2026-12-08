"""Stage 1 of 3: topic + hook vetting, BEFORE a plan row may be used.
usage: python3 scripts/vet_topic.py "<Wikipedia title>[|alt]" "<hook question>" <out topic.json> [--no-llm]
Pass needs ALL of:
  det  : plain-code checks on the source article (length, enough non-history sentences that carry the hook's own keywords)
  llm  : a strong model must quote 5+ sentences from the article that together answer the hook step by step, and every quote
         must be found VERBATIM in the article (checked in code). The quotes become the 'spine' the writer must build on.
No LLM key (local run) -> llm check is 'not run' and the item does NOT pass; only CI (keys in secrets) can approve."""
import sys,os,re,json,hashlib,urllib.request,urllib.parse,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
UA={'User-Agent':'stickman-engine/1.0 (https://github.com/mdwnatrby-star/stickman-engine; topic vetting, low volume)'}
STOP=set('how does what why when where which that this with from have than your really whole there them they were been into more most some other would could their about inside make makes made things thing has not the and for are can you its who is it a an of to in on at or be do'.split())
SKIP_SEC=re.compile(r'^(history|etymology|terminology|notes?|references?|see also|external links|further reading|bibliography|gallery|in (popular )?culture|popular culture|legal|controversy|criticism)\b',re.I)
def fetch(title):
    q=urllib.parse.urlencode({'action':'query','prop':'extracts','explaintext':1,'titles':title,'format':'json','redirects':1})
    for w in range(5):
        try:
            j=json.loads(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?'+q,headers=UA),timeout=60).read())
            p=list(j['query']['pages'].values())[0];return p['title'],p.get('extract','')
        except Exception as e:time.sleep(3*(w+1))
    raise SystemExit('wikipedia unreachable')
def body_text(full):
    """article text without history-style and reference sections"""
    parts=re.split(r'\n(={2,}) *([^=\n]+?) *\1\n',full);out=[parts[0]];skip=False
    for i in range(1,len(parts),3):
        name,txt=parts[i+1],parts[i+2]
        out.append('' if SKIP_SEC.match(name.strip()) else txt)
    return '\n'.join(out)
def sentences(t):
    t=re.sub(r'\s+',' ',t);return [x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z])',t) if len(x.split())>=6]
def norm(s):return re.sub(r'[^a-z0-9 ]','',re.sub(r'\s+',' ',s.lower())).strip()
def hook_words(hook,title):
    tw=set(re.findall(r'[a-z]{3,}',title.lower()))
    return sorted(w for w in set(re.findall(r'[a-z]{3,}',hook.lower())) if w not in STOP and w not in tw)
def det(title,hook,full):
    body=body_text(full);ss=sentences(body);hw=hook_words(hook,title)
    stem=lambda w:w[:max(3,len(w)-1)]
    carry=[s for s in ss if any(stem(w) in s.lower() for w in hw)]
    r={'article_chars':len(full),'body_chars':len(body),'body_sentences':len(ss),'hook_words':hw,'hook_sentences':len(carry),'history_share':round(1-len(body)/max(1,len(full)),2)}
    why=[]
    if len(body)<3500:why.append('article body under 3500 chars after dropping history/reference sections')
    if len(hw)<1:why.append('hook has no keyword beyond the article title')
    if len(carry)<6:why.append('only %d non-history sentences carry a hook keyword (need 6)'%len(carry))
    r['pass']=not why;r['why']=why;return r,body
def llm(title,hook,body):
    try:
        import router as R;ro=R.Router(budget=600)
    except Exception as e:return {'ran':False,'pass':False,'why':['no LLM provider available here: '+str(e)[:80]]}
    prompt="""You vet a topic for a 60-second explainer. HOOK QUESTION: %s
SOURCE ARTICLE (Wikipedia, "%s"):
%s

Can this article, by itself, answer the hook question step by step? Return ONLY JSON: {"answerable": true or false, "quotes": [5 to 8 sentences copied VERBATIM from the article, in an order that explains the answer step by step, each one a concrete fact, no history trivia], "reason": "one short sentence"}. If the article cannot answer the hook, answerable is false and quotes may be empty. Never paraphrase a quote."""%(hook,title,body[:15000])
    def v(t):json.loads(re.search(r'\{.*\}',t,re.S).group(0))
    try:
        text,who=ro.chat([{'role':'user','content':prompt}],json_mode=True,validate=v)
    except Exception as e:return {'ran':False,'pass':False,'why':['LLM unavailable: '+str(e)[:80]]}
    j=json.loads(re.search(r'\{.*\}',text,re.S).group(0));nb=norm(body)
    good=[q for q in j.get('quotes',[]) if isinstance(q,str) and len(q.split())>=6 and norm(q) in nb]
    bad=len(j.get('quotes',[]))-len(good);why=[]
    if not j.get('answerable'):why.append('model says the article cannot answer the hook: '+str(j.get('reason',''))[:160])
    if len(good)<5:why.append('only %d verbatim quotes found in the article (need 5; %d quotes were not verbatim)'%(len(good),bad))
    return {'ran':True,'model':who if isinstance(who,str) else str(who),'pass':not why,'why':why,'spine':good[:8],'reason':str(j.get('reason',''))[:200]}
def vet(titles,hook,use_llm=True):
    t0=titles.split('|')[0];title,full=fetch(t0)
    d,body=det(title,hook,full);out={'stage':'topic','title':titles,'article':title,'source_url':'https://en.wikipedia.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),'hook':hook,'article_sha256':hashlib.sha256(full.encode()).hexdigest(),'det':d}
    out['llm']=llm(title,hook,body) if (use_llm and d['pass']) else {'ran':False,'pass':False,'why':['not run' if not use_llm else 'det check failed first']}
    out['pass']=bool(d['pass'] and out['llm']['pass']);return out
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')];r=vet(a[0],a[1],'--no-llm' not in sys.argv)
    os.makedirs(os.path.dirname(a[2]) or '.',exist_ok=True);json.dump(r,open(a[2],'w'),indent=1,ensure_ascii=False)
    print('VET',a[0],'PASS' if r['pass'] else 'FAIL',json.dumps(r['det']),json.dumps({k:v for k,v in r['llm'].items() if k!='spine'}))
    sys.exit(0 if r['pass'] else 5)

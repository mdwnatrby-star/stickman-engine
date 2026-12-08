"""Stage 0: topic proposer. Keeps the plan from running dry, UPSTREAM of the factory.
usage: python3 scripts/propose_topics.py channel.json [--ahead 3] [--budget 900]
Keeps at least --ahead plan rows that are approved (stage 1) and not yet made. For each candidate article (existing topic sources,
dedupe, safety and low-value filters from topics.py) a strong model proposes a how/why HOOK QUESTION and a display title; the
pair then goes through stage 1 (vet_topic.py: code checks plus verbatim-quote check). Only rows that pass are appended to
state/<channel>/plan.tsv, with approvals/<channel>/<slug>/topic.json committed next to them. The previous last row's
'Next video' field is rewritten to the new row's display title so the spoken promise stays true.
No model available = nothing is added (fails closed)."""
import sys,os,re,json,time,random,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import topics,safe,vet_topic
GENERIC='Another everyday mystery, explained'
def slugify(t):return re.sub(r'[^a-z0-9]+','-',t.split('|')[0].lower()).strip('-')[:40]
def ask_hook(title,extract):
    import router as R
    ro=R.Router(budget=240)
    q=('You plan a 60-second explainer video from ONE Wikipedia article. ARTICLE: "%s"\nOPENING OF THE ARTICLE:\n%s\n\n'
       'Propose a HOOK QUESTION: a how/why/what-really question an ordinary viewer wants answered, that this article can answer with its explanation of a mechanism, cause or measurement (NOT its history, a list, or biography trivia). '
       'The question must be plain words, under 20 words, and must not contain the answer. Also give a DISPLAY title under 60 characters that states the topic plainly (no clickbait, no claims). '
       'If the article cannot support such a question, return {"hook": null}. Return JSON only: {"hook":"...?","display":"..."}')%(title,extract[:1800])
    def v(t):json.loads(re.search(r'\{.*\}',t,re.S).group(0))
    text,who=ro.chat([{'role':'user','content':q}],json_mode=True,validate=v)
    return json.loads(re.search(r'\{.*\}',text,re.S).group(0))
def pool(ch,rng,used):
    out=[]
    for s in ch['series']:
        try:out+=[(s['id'],t) for t in topics.candidates(s['source'],rng)]
        except Exception as e:print('candidate source failed',s['id'],repr(e)[:80],flush=True)
    rng.shuffle(out);seen=set();res=[]
    for sid,t in out:
        if t in used or t in seen or t.startswith(('List of','Category:')):continue
        seen.add(t);res.append(t)
    return res
def run(chfile,ahead=3,budget=900,vet=vet_topic.vet,hooker=ask_hook,seed=None):
    ch=json.load(open(chfile));ST='state/'+re.sub(r'[^a-z0-9]+','-',ch['name'].lower()).strip('-');AP='approvals/'+ST.split('/')[1]
    rows=topics.plan_rows(ST);used=topics.done(ST+'/topics_done.txt')|{r[1] for r in rows}|{r[1].split('|')[0] for r in rows}
    open_rows=[r for r in rows if r[1] not in topics.done(ST+'/topics_done.txt')]
    need=ahead-len(open_rows)
    print('PROPOSER plan rows open: %d, want %d, need %d more'%(len(open_rows),ahead,max(0,need)),flush=True)
    if need<=0:return []
    t0=time.time();rng=random.Random(seed if seed is not None else int(datetime.date.today().strftime('%Y%m%d')));added=[];tried=0
    for t in pool(ch,rng,used):
        if len(added)>=need or time.time()-t0>budget or tried>=40:break
        tried+=1
        try:
            p=list(topics.api(action='query',prop='extracts',explaintext=1,exsentences=16,titles=t,redirects=1)['query']['pages'].values())[0];ex=p.get('extract','')
        except Exception as e:continue
        if safe.risky(p.get('title',t),ex) or topics.lowvalue(p.get('title',t),ex) or len(ex)<1200 or 'may refer to' in ex[:300]:continue
        try:h=hooker(p['title'],ex)
        except Exception as e:print('PROPOSER model unavailable, adding nothing:',repr(e)[:100],flush=True);break
        hook=(h.get('hook') or '').strip();disp=(h.get('display') or p['title']).strip()[:60]
        if not hook or not hook.endswith('?') or len(hook.split())>22:continue
        tj='%s/%s/topic.json'%(AP,slugify(p['title']));os.makedirs(os.path.dirname(tj),exist_ok=True)
        r=vet(p['title'],hook);json.dump(r,open(tj,'w'),indent=1,ensure_ascii=False)
        print('PROPOSER',p['title'],'|',hook,'->','APPROVED' if r['pass'] else 'dropped: '+'; '.join(r['det'].get('why',[])+r['llm'].get('why',[]))[:160],flush=True)
        if not r['pass']:
            open(ST+'/rejects.tsv','a',encoding='utf8').write('%s\t%s\tSTAGE 0/1 candidate dropped: %s\n'%(datetime.date.today().isoformat(),p['title'],'; '.join(r['det'].get('why',[])+r['llm'].get('why',[]))[:250]));continue
        added.append((p['title'],disp,hook))
    if not added:return []
    allr=topics.plan_rows(ST);last=datetime.date.fromisoformat(allr[-1][0]) if allr else datetime.date.today()
    lines=[]
    for r in allr:lines.append('\t'.join(r))
    # the previous last row now has a real successor: its spoken "Next video" becomes the first new display title (only if it is not made yet)
    if allr and allr[-1][1] not in topics.done(ST+'/topics_done.txt'):
        parts=allr[-1];parts[4]=added[0][1];lines[-1]='\t'.join(parts)
    for i,(t,d,h) in enumerate(added):
        last+=datetime.timedelta(days=1);nxt=added[i+1][1] if i+1<len(added) else GENERIC
        lines.append('\t'.join([last.isoformat(),t,d,h.rstrip('?')[0].lower()+h.rstrip('?')[1:],nxt]))
    open(ST+'/plan.tsv','w',encoding='utf8').write('\n'.join(lines)+'\n');print('PROPOSER added',[a[0] for a in added],flush=True);return added
if __name__=='__main__':
    a=sys.argv;ahead=int(a[a.index('--ahead')+1]) if '--ahead' in a else 3;bud=int(a[a.index('--budget')+1]) if '--budget' in a else 900
    run(a[1],ahead,bud)

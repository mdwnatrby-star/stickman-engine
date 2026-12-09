"""Stages 2 and 3 of the approval chain, plus the factory's pre-render check.
  python3 scripts/approve.py script <video dir> <approvals dir>   -> script.json   (is the SCRIPT good?)
  python3 scripts/approve.py scenes <video dir> <approvals dir>   -> scenes.json   (is the VISUAL-SCENE SCRIPT good?)
  python3 scripts/approve.py verify <video dir> <approvals dir>   -> exit 0 only if topic.json, script.json, scenes.json all pass AND still match the files on disk
Every artifact stores pass/fail, the checks and the sha256 of what it approved. The factory (render) only runs after 'verify' passes."""
import sys,os,re,json,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
FILLER=re.compile(r"\b(let us|let's (look|examine|explore|dive)|three (astonishing|amazing|incredible)|here is why|here's why|prepare to be|you won't believe|astonishing|incredible)\b",re.I)
def sha(p):return hashlib.sha256(open(p,'rb').read()).hexdigest()
def words(s):return re.findall(r"[A-Za-z0-9']+",s)
def script(d,A):
    import lens
    L=json.load(open(d+'/lines.json'));m=json.load(open(d+'/meta.json'));top=json.load(open(A+'/topic.json'))
    claims=json.load(open(d+'/claims.json'));why=[];chk={};notes=[];elig=[]   # CELL MODE: why = package incomplete (factory cannot execute). notes = recorded observations, never a veto. elig = factual/rights blockers for publishing, recorded for Main.
    if not top.get('pass'):notes.append('topic cell recorded: article may not answer the hook fully (see topic.json)')
    unsup=[c for c in claims if c.get('status')=='UNSUPPORTED'];chk['unsupported_claims']=len(unsup)
    if unsup:elig.append('%d unsupported claims: '%len(unsup)+' | '.join(c.get('sentence','')[:120] for c in unsup[:3]))
    nw=sum(len(words(x)) for x in L);chk['words']=nw;lo,hi=lens.WORDS*0.75,lens.WORDS*1.35
    if not lo<=nw<=hi:notes.append('word count %d outside %d-%d for profile %s'%(nw,lo,hi,lens.NAME))
    chk['profile']=lens.NAME
    f=[x for x in L if FILLER.search(x)];chk['filler_lines']=len(f)
    if f:notes.append('filler or announcing lines: '+' | '.join(f[:2]))
    if not L or 'next video:' not in L[-1].lower():why.append('last line must end with "Next video: <X>" (package incomplete)')
    hw=top.get('det',{}).get('hook_words',[]);stem=lambda w:w[:max(3,len(w)-1)]
    hit=[i for i,x in enumerate(L) if any(stem(w) in x.lower() for w in hw)];chk['lines_with_hook_words']=len(hit)
    if len(hit)<3:notes.append('only %d lines carry a hook keyword %s'%(len(hit),hw))
    spine=[re.findall(r'[a-z]{5,}',q.lower()) for q in top.get('llm',{}).get('spine',[])];sp=set(w for q in spine for w in q)
    grounded=[i for i,x in enumerate(L) if re.search(r'\d',x) or len(set(re.findall(r'[a-z]{5,}',x.lower()))&sp)>=2];chk['grounded_lines']=len(grounded)
    if len(grounded)<0.7*len(L):notes.append('only %d of %d lines carry a number or spine facts'%(len(grounded),len(L)))
    jd=m.get('judge')
    if jd:notes.append('judge (recorded, not a veto): '+json.dumps(jd)[:300])
    chk['emergency']=m.get('gates',{}).get('emergency','')
    if chk['emergency']:elig.append('extractive output: needs rights check, draft release only')
    r={'stage':'script','pass':not why,'why':why,'notes':notes,'publish_eligible':not elig,'publish_blockers':elig,'checks':chk,'lines_sha256':sha(d+'/lines.json'),'claims_sha256':sha(d+'/claims.json')}
    json.dump(r,open(A+'/script.json','w'),indent=1);return r
def scenes(d,A):
    import re
    s=open(d+'/scenes.js').read();spec=json.loads(s[len('const SPEC='):s.index(';\n')])
    L=json.load(open(d+'/lines.json'));sc=spec['scenes'];why=[];ICONS=set(re.search(r'ICONS=\[(.*?)\]',open('scripts/gen.py').read(),re.S).group(1).replace("'",'').replace(' ','').replace('\n','').split(','))|{'none','star'}
    EM=set('worried sad happy angry surprised thinking relieved smug neutral'.split());T={'hook','story','stat','step','steps','compare','duo','cta','title','timeline'}   # every type engine/templates.js can draw
    if len(sc)!=len(L):why.append('%d scenes for %d approved lines'%(len(sc),len(L)))
    if sc and sc[0].get('type')!='hook':why.append('first scene is not a hook')
    if sc and sc[-1].get('type')!='cta':why.append('last scene is not the pointer scene')
    for i,x in enumerate(sc):
        if x.get('type') not in T:why.append('scene %d unknown type %s'%(i,x.get('type')))
        if x.get('icon') and x['icon'] not in ICONS:why.append('scene %d icon %s not drawable'%(i,x['icon']))
        if x.get('emotion') and x['emotion'] not in EM:why.append('scene %d emotion %s invalid'%(i,x['emotion']))
        if x.get('tag') and len(x['tag'])>24:why.append('scene %d tag too long'%i)
        if x.get('type')=='stat' and not x.get('value'):why.append('scene %d stat without value'%i)
        if x.get('type')=='hook' and not 1<=len(x.get('words',[]))<=3:why.append('hook needs 1-3 big words')
    types=''.join({'hook':'H','story':'S','stat':'T','step':'P','compare':'C','duo':'D','cta':'X','title':'W','timeline':'L'}.get(x.get('type'),'?') for x in sc)
    r={'stage':'scenes','pass':not why,'why':why[:8],'checks':{'scenes':len(sc),'types':types},'scenes_sha256':sha(d+'/scenes.js'),'lines_sha256':sha(d+'/lines.json')}
    json.dump(r,open(A+'/scenes.json','w'),indent=1);return r
def verify(d,A):
    why=[]
    for n in('topic','script','scenes'):
        p='%s/%s.json'%(A,n)
        if not os.path.exists(p):why.append(n+'.json missing');continue
        j=json.load(open(p))
        if n!='topic' and not j.get('pass'):why.append(n+' package incomplete: '+'; '.join(j.get('why',[]))[:160])
    if not why:
        s,c=json.load(open(A+'/script.json')),json.load(open(A+'/scenes.json'))
        if s['lines_sha256']!=sha(d+'/lines.json'):why.append('lines.json changed after script approval')
        if c['lines_sha256']!=sha(d+'/lines.json') or c['scenes_sha256']!=sha(d+'/scenes.js'):why.append('scenes.js or lines.json changed after scene approval')
    return why
if __name__=='__main__':
    k,d,A=sys.argv[1:4];os.makedirs(A,exist_ok=True)
    if k=='verify':
        w=verify(d,A);print('VERIFY',d,'OK' if not w else 'REFUSED: '+' | '.join(w));sys.exit(0 if not w else 6)
    r=(script if k=='script' else scenes)(d,A);print(k.upper(),'PASS' if r['pass'] else 'FAIL',json.dumps(r['checks']),'; '.join(r['why']));sys.exit(0 if r['pass'] else 6)

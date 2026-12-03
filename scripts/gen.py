"""usage: python3 scripts/gen.py "<topic>" <outDir> [voice]
Topic in -> finished video out, no hand-written scenes.
1. Script: free LLM (text.pollinations.ai, no key) writes a structured script as JSON (hook, story lines, N steps, CTA).
2. Validate/repair: icons from the library, tag length, word budget (150-215 words ~ 60-90 s). Retries with feedback. No offline fallback: if the LLM is unreachable it stops (a template script would be empty content).
3. Writes lines.json, scenes.js (SPEC + engine/templates.js), sfx.json, then scripts/build.sh, then scripts/check.py.
"""
import sys,json,re,os,subprocess,time,urllib.request,urllib.error
topic,out=sys.argv[1],sys.argv[2];voice=sys.argv[3] if len(sys.argv)>3 else 'am_michael'
ICONS=['lock','key','phone','money','clock','heart','warning','check','cross','shield','mail','cart','bulb','bed','water','apple','star','moon','screen']
EMOS=['worried','sad','happy','angry','surprised','thinking','relieved','smug','neutral']
PROMPT="""You write 75-second vertical explainer videos narrated by one stick figure for a worldwide English-speaking audience. Topic: "%s".
Return ONLY one JSON object, no markdown, in this exact shape:
{"hook":{"line":"...","words":["BIG","WORDS","HERE?"],"icon":"ICON"},
 "story":[{"line":"...","tag":"SHORT LABEL","icon":"ICON","emotion":"EMO"}, ...2 or 3 items],
 "title":{"line":"So here are N fixes.","num":"N","word":"FIXES"},
 "steps":[{"line":"...","tag":"SHORT LABEL","icon":"ICON","emotion":"EMO"}, ...N items, N is 3 or 4],
 "cta":{"line":"...","tag":"SEND IT TO SOMEONE","word":"Closing words."}}
Rules: plain spoken English, short sentences, concrete and accurate, no medical or financial claims you are unsure of, no brand names.
hook.line is a question or bold claim that grabs in 2 seconds. hook.words = 2 or 3 words (max 10 letters each) that visualise it.
Each line is 12-28 words. Total words across all lines: 175-205 (count them). Tags are UPPERCASE, max 18 characters.
icon must be one of: %s. emotion must be one of: %s.
The story shows the problem (a relatable person, no names needed). Each step is one clear action.
%s"""
def ask(extra=''):
    body=json.dumps({"model":"openai","messages":[{"role":"user","content":PROMPT%(topic,', '.join(ICONS),', '.join(EMOS),extra)}]}).encode()
    r=urllib.request.Request('https://text.pollinations.ai/openai',body,{'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
    for w in range(6):
        try:c=json.load(urllib.request.urlopen(r,timeout=120))['choices'][0]['message']['content'];break
        except urllib.error.HTTPError as e:
            if e.code not in (402,429,502,503):raise
            print('rate limited',e.code,'waiting');time.sleep(25)
    else:raise RuntimeError('LLM rate limited')
    m=re.search(r'\{.*\}',c,re.S);return json.loads(m.group(0))
def clean(s):return re.sub(r'\s+',' ',s.replace('—',',').replace('–','-').replace('"',"'")).strip()
def icon(x,default='star'):return x if x in ICONS else default
def build(j):
    sc=[];lines=[];fixes=[]
    def add(line,**k):lines.append(clean(line));sc.append(k)
    h=j['hook'];w=[clean(x).upper()[:12] for x in h['words']][:3]
    add(h['line'],type='hook',icon=icon(h.get('icon')),words=w)
    for s in j['story'][:3]:
        e=s.get('emotion') if s.get('emotion') in EMOS else 'neutral'
        if e!=s.get('emotion'):fixes.append('emotion')
        add(s['line'],type='story',icon=icon(s.get('icon')),emotion=e,tag=clean(s['tag']).upper()[:20])
    t=j['title'];add(t['line'],type='title',num=str(t['num'])[:2],word=clean(t['word']).upper()[:10])
    for n,s in enumerate(j['steps'][:4],1):
        e=s.get('emotion') if s.get('emotion') in EMOS else 'happy'
        add(s['line'],type='step',n=n,icon=icon(s.get('icon')),emotion=e,tag=clean(s['tag']).upper()[:20])
    c=j['cta'];add(c['line'],type='cta',tag=clean(c['tag']).upper()[:22],word=clean(c['word'])[:24])
    return lines,sc
extra='';res=None
for attempt in range(5):
    try:
        j=ask(extra);lines,sc=build(j)
    except Exception as e:
        print('LLM/parse failure',attempt,repr(e)[:120]);extra='Previous answer was not valid JSON in the required shape. Follow the shape exactly.';continue
    nw=sum(len(l.split()) for l in lines);ns=sum(1 for s in sc if s['type']=='step')
    print('attempt',attempt,'words',nw,'steps',ns)
    nt=int(sc[[s['type'] for s in sc].index('title')]['num']) if re.match(r'\d',sc[[s['type'] for s in sc].index('title')]['num']) else ns
    if 150<=nw<=215 and nt==ns:res=(lines,sc);break
    extra='Previous attempt had %d words and %d steps (title said %s). Total must be 175-205 words and the title number must equal the number of steps.'%(nw,ns,nt)
if not res:sys.exit('could not get a valid script from the LLM')
lines,sc=res;os.makedirs(out,exist_ok=True)
json.dump(lines,open(out+'/lines.json','w'),indent=1)
spec={'topic':topic,'scenes':sc}
open(out+'/scenes.js','w').write('const SPEC='+json.dumps(spec)+';\n'+open('engine/templates.js').read())
sfx=[{'scene':0,'at':.05,'kind':'pop'}]
for i,s in enumerate(sc):
    if s['type']=='step':sfx+= [{'scene':i,'at':.9,'kind':'pop'}]
    if s['type']=='story':sfx+= [{'scene':i,'at':.6,'kind':'pop'}]
    if s['type']=='cta':sfx+= [{'scene':i,'at':.4,'kind':'win'}]
json.dump(sfx,open(out+'/sfx.json','w'))
for f in ('timeline.json',):
    if os.path.exists(out+'/'+f):os.remove(out+'/'+f)
subprocess.check_call(['bash','scripts/build.sh',out,voice])
subprocess.call([sys.executable,'scripts/check.py',out])

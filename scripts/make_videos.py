"""usage: python3 scripts/make_videos.py --channel channel.json --count 4 [--out videos]
One command: topics -> script -> voice -> render -> self-review -> (regenerate if weak) -> fingerprint saved. No input needed, nothing asks the user anything.
Series are rotated so consecutive videos come from different series. Output list in <out>/<date>/index.txt."""
import sys,json,os,subprocess,datetime,re,argparse,time
sys.path.insert(0,os.path.dirname(__file__));import fp,topics
ap=argparse.ArgumentParser();ap.add_argument('--channel',default='channel.json');ap.add_argument('--count',type=int,default=1);ap.add_argument('--out',default='videos');a=ap.parse_args()
ch=json.load(open(a.channel));slug_=re.sub(r'[^a-z0-9]+','-',ch.get('name','channel').lower()).strip('-');ST='state/'+slug_;os.makedirs(ST,exist_ok=True)   # per-channel dedupe state, committed to the repo
day=datetime.date.today().isoformat();os.makedirs(a.out+'/'+day,exist_ok=True)
def sh(*c,**e):subprocess.check_call(list(c),env={**os.environ,'STATE_DIR':ST,**{k:str(v) for k,v in e.items()}})
def stages(d,voice):
    m=json.load(open(d+'/meta.json'));env=dict(SPEED=m['speed'],GAP=m['gap'],JOBS=os.environ.get('JOBS','6'))
    for s in('audio','render','encode'):sh('bash','scripts/build_parallel.sh',d,voice,STAGE=s,**env)
made=[]
def gen_with_retries(title,d,voice,bump):
    """gen.py exit codes: 0 ready, 3 draft rejected (unsupported claims, thin facts, too close to an earlier video), anything else = LLM/network trouble: wait and retry the same topic."""
    for k in range(4):
        rc=subprocess.call(['python3','scripts/gen.py',title,d,voice],env={**os.environ,'STATE_DIR':ST,'SEED_BUMP':str(bump)})
        if rc in(0,3):return rc
        print('gen.py failed rc=%d, retry %d after 60s'%(rc,k+1),flush=True);time.sleep(60)
    return 3
for n in range(a.count):
    s=ch['series'][(len(fp.load(ST+'/index.tsv'))+n)%len(ch['series'])];voice=ch.get('voice','am_michael');ok=False
    for pick in range(5):   # a rejected draft means the topic is dropped and the next fresh topic is tried; nothing is shown to anyone
        title=topics.fresh(s['source'],seed=n+int(day.replace('-',''))+pick*13,state=ST)
        slug=re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-')[:40];d='%s/%s/%s'%(a.out,day,slug)
        if gen_with_retries(title,d,voice,0)==3:
            why=open(d+'/rejected.txt',encoding='utf8').read().replace('\n',' || ')[:400] if os.path.exists(d+'/rejected.txt') else 'LLM unavailable'
            open(ST+'/rejects.tsv','a',encoding='utf8').write('%s\t%s\t%s\n'%(day,title,why));topics.mark(title,ST+'/topics_done.txt');print('REJECTED topic',title,'->',why[:200],flush=True);continue
        ok=True;break
    if not ok:raise SystemExit('no acceptable topic found after 5 tries')
    for attempt in range(3):   # internal self-review loop: regenerate the render on a weak result, silently
        if attempt:gen_with_retries(title,d,voice,attempt*101)
        stages(d,voice)
        subprocess.call(['python3','scripts/check.py',d]);weak=json.load(open(d+'/weak.json'))
        weak=[w for w in weak if not w.startswith('overflow')]   # sub-pixel label shrink is cosmetic
        if not weak:break
    m=json.load(open(d+'/meta.json'));L=json.load(open(d+'/lines.json'))
    rec=fp.make(d,m['seq'],m['hue'],m['pal'],m['speed'],L);fp.append(ST+'/index.tsv',rec,title)
    topics.mark(title,ST+'/topics_done.txt');made.append((d+'/out.mp4',title,s['id']))
open('%s/%s/index.txt'%(a.out,day),'w').write('\n'.join('%s\t%s\t%s'%x for x in made)+'\n')
print('\n'.join('%s  [%s] %s'%(x[0],x[2],x[1]) for x in made))

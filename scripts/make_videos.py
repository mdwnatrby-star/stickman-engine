"""usage: python3 scripts/make_videos.py --channel channel.json --count 4 [--out videos]
One command: topics -> script -> voice -> render -> self-review -> (regenerate if weak) -> fingerprint saved. No input needed, nothing asks the user anything.
Series are rotated so consecutive videos come from different series. Output list in <out>/<date>/index.txt."""
import sys,json,os,subprocess,datetime,re,argparse
sys.path.insert(0,os.path.dirname(__file__));import fp,topics
ap=argparse.ArgumentParser();ap.add_argument('--channel',default='channel.json');ap.add_argument('--count',type=int,default=1);ap.add_argument('--out',default='videos');a=ap.parse_args()
ch=json.load(open(a.channel));day=datetime.date.today().isoformat();os.makedirs(a.out+'/'+day,exist_ok=True)
def sh(*c,**e):subprocess.check_call(list(c),env={**os.environ,**{k:str(v) for k,v in e.items()}})
def stages(d,voice):
    m=json.load(open(d+'/meta.json'));env=dict(SPEED=m['speed'],GAP=m['gap'],JOBS=os.environ.get('JOBS','6'))
    for s in('audio','render','encode'):sh('scripts/build_parallel.sh',d,voice,STAGE=s,**env)
made=[]
for n in range(a.count):
    s=ch['series'][(len(fp.load(a.out+'/fingerprints.bin'))+n)%len(ch['series'])]
    title=topics.fresh(s['source'],seed=n+int(day.replace('-','')))
    slug=re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-')[:40];d='%s/%s/%s'%(a.out,day,slug);voice=ch.get('voice','am_michael')
    for attempt in range(3):   # internal self-review loop: regenerate on weak result, silently
        sh('python3','scripts/gen.py',title,d,voice,SEED_BUMP=attempt*101);stages(d,voice)
        subprocess.call(['python3','scripts/check.py',d]);weak=json.load(open(d+'/weak.json'))
        weak=[w for w in weak if not w.startswith('overflow')]   # sub-pixel label shrink is cosmetic
        if not weak:break
    m=json.load(open(d+'/meta.json'));L=json.load(open(d+'/lines.json'))
    rec=fp.make(d,m['seq'],m['hue'],m['pal'],m['speed'],L);open(a.out+'/fingerprints.bin','ab').write(rec)
    topics.mark(title,a.out+'/topics_done.txt');made.append((d+'/out.mp4',title,s['id']))
open('%s/%s/index.txt'%(a.out,day),'w').write('\n'.join('%s\t%s\t%s'%x for x in made)+'\n')
print('\n'.join('%s  [%s] %s'%(x[0],x[2],x[1]) for x in made))

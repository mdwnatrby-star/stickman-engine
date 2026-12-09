"""Body-of-work audit, plain code. usage: python3 scripts/audit.py [state/<channel>] [last N]
Reviewers judge a channel as a whole (main theme, most viewed, newest videos), so this measures the portfolio, not one video:
 - skeleton spread: how many distinct scene-order skeletons in the last N videos, and the closest pair
 - text overlap between videos (word 2-gram minhash)
 - repeated openers and closers (word 3-grams)
 - skin spread: hue and palette
Verdict is printed as numbers and PASS/FAIL against the thresholds below. Nothing is shown to a tool user unless this is run."""
import sys,os,re,collections;sys.path.insert(0,os.path.dirname(__file__));import fp,lens
st=sys.argv[1] if len(sys.argv)>1 else 'state/odd-facts-explained';N=int(sys.argv[2]) if len(sys.argv)>2 else 12
R=fp.load(st+'/index.tsv')[-N:]
if len(R)<3:print('need at least 3 videos, have',len(R));sys.exit(0)
seqs=[r[1].decode().strip('.') for r in R];K=fp.K
close=[];tx=[]
for i in range(len(R)):
    for j in range(i+1,len(R)):
        close.append((1-fp.lev(seqs[i],seqs[j])/max(len(seqs[i]),len(seqs[j]),1),i,j))
        tx.append(sum(1 for a,b in zip(R[i][5:],R[j][5:]) if a==b)/K)
def tri(t):
    w=re.findall(r"[a-z0-9']+",t.lower());return {' '.join(w[i:i+3]) for i in range(max(len(w)-2,0))}
op=[];cl=[]
fr=st+'/frames.tsv'
if os.path.exists(fr):
    F=[l.split('\t') for l in open(fr,encoding='utf8').read().splitlines() if l.count('\t')>=2][-N:]
    for i in range(len(F)):
        for j in range(i+1,len(F)):
            for L,k in((op,1),(cl,2)):
                a,b=tri(F[i][k]),tri(F[j][k]);L.append(len(a&b)/max(len(a|b),1))
ser=[];sf=st+'/series.tsv'
if os.path.exists(sf):ser=[l.split('\t')[1] for l in open(sf,encoding='utf8').read().splitlines() if l.count('\t')>=2][-N:]
top=max(collections.Counter(ser).values())/len(ser) if ser else 0
vid=[];dis=[]
import glob,subprocess
for pf in glob.glob(os.path.join(os.path.dirname(st.rstrip('/')) or '.','..','videos','*','*','publish.txt')):
    t=open(pf,encoding='utf8').read();dis.append('made with ai (script, voice and animation)' in t.lower() and 'Source:' in t)
    mp=os.path.join(os.path.dirname(pf),'out.mp4')
    if os.path.exists(mp):
        try:vid.append(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp])))
        except Exception:pass
hues=sorted(r[2] for r in R);pals=collections.Counter(r[3] for r in R)
res=[('distinct scene-order skeletons',len(set(seqs)),len(set(seqs))>=0.9*len(R)),
('closest skeleton pair similarity %.2f'%max(c[0] for c in close),max(c[0] for c in close),max(c[0] for c in close)<0.75),
('highest text overlap between two videos %.2f'%max(tx),max(tx),max(tx)<0.20),
('highest opener repeat %.2f'%max(op or [0]),max(op or [0]),max(op or [0])<0.5),
('highest closer repeat %.2f'%max(cl or [0]),max(cl or [0]),max(cl or [0])<0.5),
('largest share of one topic series %.2f (limit 0.40, no niche bias)'%top,top,top<=0.40),
('videos shorter than %ds (shortest profile in config/lengths.json): %d of %d'%(lens.ALL_MIN,sum(1 for v in vid if v<lens.ALL_MIN),len(vid)),0,all(v>=lens.ALL_MIN for v in vid)),
('publish.txt with the AI disclosure (script, voice and animation) and source credit: %d of %d'%(sum(dis),len(dis)),0,all(dis)),
('palettes used %s'%dict(pals),len(pals),len(pals)>=2 or len(R)<6)]
print('BODY OF WORK, last %d videos in %s'%(len(R),st))
for t,v,ok in res:print(('PASS ' if ok else 'FAIL ')+t)
sys.exit(0 if all(o for _,_,o in res) else 1)

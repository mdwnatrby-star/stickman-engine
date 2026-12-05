"""Tiny per-video fingerprints + plain-code similarity gate. Zero LLM tokens.
Record = 92 bytes: id(8) scene-type letters(16) hue(u16) palette(u8) speed(u8) minhash 32 x u16 of the lines' word 2-grams.
Index = one file, records back to back (state/<channel>/index.tsv, text). Compare = integer loops, linear in number of videos."""
import struct,zlib,re,os,hashlib,sys,json
REC=struct.Struct('<8s16sHBB32H');K=32;P=2**31-1
A=[(zlib.crc32(b'a%d'%i)|1) for i in range(K)];B=[zlib.crc32(b'b%d'%i) for i in range(K)]
def shingles(lines):
    w=re.findall(r"[a-z0-9']+",' '.join(lines).lower());return {zlib.crc32((w[i]+' '+w[i+1]).encode()) for i in range(len(w)-1)}
def minhash(lines):
    S=shingles(lines);return [min(((a*s+b)%P) for s in S)&0xffff for a,b in zip(A,B)]
def make(vid,seq,hue,pal,speed,lines):
    return REC.pack(hashlib.md5(vid.encode()).digest()[:8],seq.encode()[:16].ljust(16,b'.'),int(hue)%360,pal,int(speed*100)-50,*minhash(lines))
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        c=[i]
        for j,y in enumerate(b,1):c.append(min(p[j]+1,c[j-1]+1,p[j-1]+(x!=y)))
        p=c
    return p[-1]
def load(path):
    """Index is a small TEXT file, one video per line: <184 hex chars = the 92-byte record><TAB><title>. Diff-friendly, committed to the repo, survives a fresh clone."""
    if not os.path.exists(path):return []
    out=[]
    for l in open(path,encoding='utf8').read().splitlines():
        h=l.split('\t')[0].strip()
        if len(h)==REC.size*2:out.append(REC.unpack(bytes.fromhex(h)))
    return out
def append(path,rec,title=''):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True)
    open(path,'a',encoding='utf8').write(rec.hex()+'\t'+title+'\n')
def compare(new,old):
    n=REC.unpack(new);ns=n[1].decode().strip('.');worst=[]
    for r in old:
        if r[0]==n[0]:continue
        ts=sum(1 for x,y in zip(n[5:],r[5:]) if x==y)/K
        os_=r[1].decode().strip('.');ss=1-lev(ns,os_)/max(len(ns),len(os_),1)
        hd=min(abs(n[2]-r[2]),360-abs(n[2]-r[2]))/180;ps=n[3]==r[3]
        block=ts>=0.20 or ss>=0.75   # same scene-order skeleton blocks on its own: a new colour or palette is a skin, not a different video
        worst.append((ts,ss,hd,ps,block,r[0].hex()))
    return worst
if __name__=='__main__':  # python3 scripts/fp.py bench N
    import time,random
    random.seed(1);W=[''.join(random.choice('abcdefgh') for _ in range(5)) for _ in range(900)]
    n=int(sys.argv[2]);old=[make('v%d'%i,''.join(random.choice('HSDCNLPWX') for _ in range(11)),random.randrange(360),random.randrange(3),1.0,[' '.join(random.choice(W) for _ in range(190))]) for i in range(n)]
    new=make('new','HSDCNLPWXSX',10,1,1.0,[' '.join(random.choice(W) for _ in range(190))])
    t=time.time();r=compare(new,[REC.unpack(x) for x in old]);print(n,'videos compared in %.3fs'%(time.time()-t),'record bytes',REC.size)

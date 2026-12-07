"""Frame-image similarity between videos, plain code (Pillow + ffmpeg, zero LLM tokens).
Each video -> 8 frames spread over its length -> crop out caption bar and progress bar -> two 256-bit signatures per frame:
 d = difference hash of the grayscale layout (where the figure/shapes are), c = coarse colour grid (4x4 of quantised RGB).
Similarity of two videos = mean over frame positions of the best match against ANY frame of the other video (so a reordered copy still matches).
usage: python3 scripts/imgsim.py sig <video.mp4>   -> prints a signature line
       python3 scripts/imgsim.py cmp <video.mp4> <state/channel/imgsig.tsv>   -> prints worst similarity and id
       python3 scripts/imgsim.py add <video.mp4> <id> <state/channel/imgsig.tsv>"""
import sys,os,subprocess,tempfile,glob,json
from PIL import Image
N=8
def frames(mp4):
    d=tempfile.mkdtemp(prefix='isim')
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp4]).decode().strip() or 0)
    out=[]
    for i in range(N):
        t=max(0.2,dur*(i+.5)/N-0.3);f=d+'/%d.png'%i
        subprocess.call(['ffmpeg','-y','-loglevel','error','-ss','%.2f'%t,'-i',mp4,'-frames:v','1',f])
        if os.path.exists(f):out.append(f)
    return out
def sig(png):
    im=Image.open(png).convert('RGB');w,h=im.size;im=im.crop((0,int(h*.08),w,int(h*.78)))
    g=im.convert('L').resize((17,16));px=list(g.getdata());dh=0
    for y in range(16):
        for x in range(16):dh=(dh<<1)|(px[y*17+x]>px[y*17+x+1])
    c=im.resize((4,4));ch=0
    for r,g_,b in c.getdata():
        for v in(r,g_,b):ch=(ch<<5)|(v>>3)   # 4x4x3 channels x 5 bits = 240 bits
    return dh,ch
def hd(a,b):return bin(a^b).count('1')
def video_sig(mp4):
    fs=frames(mp4);r=[sig(f) for f in fs]
    for f in fs:os.remove(f)
    return r
def enc(s):return ' '.join('%064x:%060x'%(a,b) for a,b in s)
def dec(t):return [tuple(int(x,16) for x in p.split(':')) for p in t.split()]
def sim(A,B):
    tot=0
    for a in A:
        best=min(.7*hd(a[0],b[0])/256+.3*hd(a[1],b[1])/240 for b in B)
        tot+=1-best
    return tot/len(A)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sig':print(enc(video_sig(sys.argv[2])))
    elif m=='cmp':
        s=video_sig(sys.argv[2]);worst=(0,'')
        if os.path.exists(sys.argv[3]):
            for l in open(sys.argv[3]).read().splitlines():
                i,t=l.split('\t')[:2];v=sim(s,dec(t))
                if v>worst[0]:worst=(v,i)
        print(json.dumps({'sim':round(worst[0],3),'to':worst[1]}))
    elif m=='add':
        s=video_sig(sys.argv[2]);os.makedirs(os.path.dirname(sys.argv[4]) or '.',exist_ok=True);open(sys.argv[4],'a').write(sys.argv[3]+'\t'+enc(s)+'\n')

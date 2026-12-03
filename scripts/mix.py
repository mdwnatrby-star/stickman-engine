"""usage: python3 scripts/mix.py <videoDir>
Mixes build/voice.npy + soft synthesized pad + SFX from <videoDir>/sfx.json -> build/mix.wav.
sfx.json: [{"scene":N,"at":secondsIntoScene,"kind":"whoosh|pop|buzz|err|ding|click|win"}] ; scene start = line start - 0.15 (scene 0 = 0)."""
import sys,json,numpy as np,wave
d=sys.argv[1];TL=json.load(open(d+'/timeline.json'));sr=TL['sr'];v=np.load(d+'/build/voice.npy');n=len(v);t=np.arange(n)/sr
v=v/np.abs(v).max()*0.85
bed=sum(a*np.sin(2*np.pi*f*t+np.sin(2*np.pi*.1*t)*2) for f,a in [(110,1),(164.8,.6),(220,.5),(130.8,.4)])*0.03*(0.7+0.3*np.sin(2*np.pi*.08*t))
env=np.convolve(np.abs(v),np.ones(int(sr*.1))/int(sr*.1),'same');bed*=1-0.6*np.clip(env*8,0,1)
def X(d_):return np.arange(int(d_*sr))/sr
def pop(f=520,d_=.12):x=X(d_);return np.sin(2*np.pi*(f+x*900)*x)*np.exp(-x*28)
def buzz(d_=.9):x=X(d_);return np.sign(np.sin(2*np.pi*180*x))*0.5*(np.sin(2*np.pi*9*x)>0)*np.exp(-x*1.5)
def whoosh(d_=.35):x=X(d_);r=np.convolve(np.random.RandomState(1).randn(len(x)),np.ones(40)/40,'same');return r*np.sin(np.pi*x/d_)**2*2
def err(d_=.5):x=X(d_);return (np.sin(2*np.pi*140*x)+np.sin(2*np.pi*147*x))*np.exp(-x*5)
def ding(d_=.8):x=X(d_);return (np.sin(2*np.pi*880*x)+.5*np.sin(2*np.pi*1320*x))*np.exp(-x*5)
def click(d_=.05):x=X(d_);return np.random.RandomState(2).randn(len(x))*np.exp(-x*90)
def win(d_=.7):x=X(d_);return sum(np.sin(2*np.pi*f*x)*(x>i*.12)*np.exp(-np.maximum(x-i*.12,0)*6) for i,f in enumerate([523,659,784,1046]))
K=dict(pop=(pop,.5),buzz=(buzz,.5),whoosh=(whoosh,.12),err=(err,.5),ding=(ding,.4),click=(click,.5),win=(win,.35))
S=[0]+[s-.15 for s in TL['starts'][1:]];fx=np.zeros(n)
ev=json.load(open(d+'/sfx.json')) if __import__('os').path.exists(d+'/sfx.json') else []
ev+= [{"scene":i,"at":0,"kind":"whoosh"} for i in range(len(S))]
for e in ev:
    f,g=K[e['kind']];sig=f();i=int((S[e['scene']]+e['at'])*sr);m=min(len(sig),n-i)
    if m>0:fx[i:i+m]+=sig[:m]*g
mix=v+bed+fx;mix=mix/np.abs(mix).max()*0.9
w=wave.open(d+'/build/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close();print('mix',n/sr)

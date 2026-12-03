"""usage: python3 scripts/tts.py <videoDir> [voice] [speed]
Reads <videoDir>/lines.json, synthesizes each line with Kokoro-82M (free, Apache-2.0, CPU),
aligns real word times with faster-whisper, writes <videoDir>/timeline.json and build/voice.wav.
Models: kokoro-v1.0.onnx + voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0)."""
import sys,json,os,numpy as np,soundfile as sf,wave
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
d=sys.argv[1];voice=sys.argv[2] if len(sys.argv)>2 else 'am_michael';speed=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
KD=os.environ.get('KOKORO_DIR','/tmp/kk');GAP=float(os.environ.get('GAP',0.5));LEAD=0.4;TAIL=2.4
L=json.load(open(d+'/lines.json'));os.makedirs(d+'/build/audio',exist_ok=True)
k=Kokoro(KD+'/kokoro-v1.0.onnx',KD+'/voices-v1.0.bin');wm=WhisperModel('tiny.en',device='cpu',compute_type='int8')
sr=24000;mism=[];segs=[];wt=[];t=LEAD;starts=[];durs=[]
for i,line in enumerate(L):
    a,s=k.create(line,voice=voice,speed=speed,lang='en-us' if voice[0]=='a' else 'en-gb')
    a=np.asarray(a,dtype=np.float32)
    # trim leading/trailing silence
    nz=np.where(np.abs(a)>0.01)[0];a=a[max(0,nz[0]-int(.02*s)):nz[-1]+int(.12*s)]
    p=f'{d}/build/audio/l{i}.wav';sf.write(p,a,s);s_=s
    ws,_=wm.transcribe(p,word_timestamps=True,language='en');w=[(x.word.strip(),float(x.start)) for sg in ws for x in sg.words]
    n=len(line.split());m=len(w);st=[x[1] for x in w]
    if m!=n:mism.append(i)
    if m==0:st=[len(a)/s_*j/max(1,n) for j in range(n)];m=n;mism.append(i)
    wt.append(st if m==n else [st[round(j*(m-1)/max(1,n-1))] for j in range(n)])
    starts.append(t);durs.append(len(a)/s);segs.append((int(t*sr),a));t+=len(a)/s+GAP
end=t-GAP+TAIL;tot=np.zeros(int(end*sr)+sr)
for s0,a in segs:tot[s0:s0+len(a)]+=a
np.save(d+'/build/voice.npy',tot)
hop=sr//48;env=[float(np.sqrt((tot[j:j+hop*2]**2).mean())) for j in range(0,len(tot)-hop,hop)]
m=np.percentile(env,95);env=[round(min(1,e/m),3) for e in env]
json.dump({'lines':L,'starts':starts,'durs':durs,'end':end,'env':env,'envfps':48,'wt':wt,'voice':voice,'sr':sr,'align_mismatch':mism},open(d+'/timeline.json','w'))
print('end',end,'voice',voice)

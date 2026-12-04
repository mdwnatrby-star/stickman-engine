"""usage: python3 scripts/tts.py <videoDir> [voice] [speed]
Reads <videoDir>/lines.json, synthesizes each line with Gemini TTS when GEMINI_API_KEY is set (default auto), otherwise Kokoro-82M (free, Apache-2.0, CPU). Voice, style and pace follow the script mood (scripts/mood.py), forced by mood.txt.
OPTIONAL backend: TTS_BACKEND=gemini plus GEMINI_API_KEY in the environment uses Google's Gemini TTS (official API, google-genai SDK). The key is read from the environment only and is never written to disk or committed.
One Gemini call covers the whole script (the free quota counts requests); lines are split by word timing snapped to the quietest point. Any failure (no key, no SDK, 429 after retries, other error) throws away the Gemini audio of that video and redoes the WHOLE video with Kokoro, so one video never mixes two voices. The backend used is written to timeline.json as tts_backend.
aligns real word times with faster-whisper, writes <videoDir>/timeline.json and build/voice.wav.
Models: kokoro-v1.0.onnx + voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0)."""
import signal,sys,json,os,io,time,base64,numpy as np,soundfile as sf,wave
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mood import MOODS,mood as pick_mood
d=sys.argv[1];voice=sys.argv[2] if len(sys.argv)>2 else 'am_michael';speed=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
BACKEND=os.environ.get('TTS_BACKEND','auto').lower();GKEY=os.environ.get('GEMINI_API_KEY','')
L=json.load(open(d+'/lines.json'))
WM=WhisperModel('tiny.en',device='cpu',compute_type='int8')
MD=open(d+'/mood.txt').read().strip() if os.path.exists(d+'/mood.txt') else pick_mood(L)
MD=MD if MD in MOODS else 'neutral';M=MOODS[MD]
if not os.environ.get('TTS_VOICE_FIXED'):voice=M['k'];speed=speed*M['f']
GMODEL=os.environ.get('GEMINI_TTS_MODEL','gemini-2.5-flash-preview-tts');GVOICE=os.environ.get('GEMINI_TTS_VOICE') or M['g']
def gemini_all(L,speed):
    """Audio for every line from Gemini TTS, or None on any problem (caller then uses Kokoro for the whole video)."""
    if BACKEND not in('gemini','auto'):return None
    if not GKEY:
        if BACKEND=='gemini':print('tts: GEMINI_API_KEY is not set, using Kokoro')
        return None
    try:
        from google import genai
        client=genai.Client(api_key=GKEY,http_options={'api_version':'v1beta','timeout':30000})
    except Exception as e:print('tts: google-genai unavailable (%s), using Kokoro'%type(e).__name__);return None
    style=M['style']+(', at a brisk pace' if speed>1.15 else '')
    # ONE call per video (free-tier quota is per request): the whole script in one take, then split into lines by word timing snapped to the quietest point.
    script=' '.join(L)
    for attempt in range(3):
        try:
            signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('gemini tts call over 90 s')));signal.alarm(90)
            from google.genai import types
            r=client.models.generate_content(model=GMODEL,contents='Say this in a %s voice with a clear pause between sentences, nothing else: %s'%(style,script),config=types.GenerateContentConfig(response_modalities=['AUDIO'],speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=GVOICE)))))
            pcm=r.candidates[0].content.parts[0].inline_data.data;signal.alarm(0)
            a=np.frombuffer(pcm,dtype='<i2').astype(np.float32)/32768
            return split_lines(a,L)
        except BaseException as e:
            signal.alarm(0);m=str(e)
            if attempt<2 and ('429' in m or 'RESOURCE_EXHAUSTED' in m or '503' in m):time.sleep(20*(attempt+1));continue
            print('tts: Gemini failed (%s), using Kokoro for the whole video'%type(e).__name__);return None
def split_lines(a,L):
    sr=24000;os.makedirs(d+'/build/audio',exist_ok=True);p=d+'/build/audio/whole.wav';sf.write(p,a,sr)
    ws,_=WM.transcribe(p,word_timestamps=True,language='en');w=[float(x.start) for sg in ws for x in sg.words]
    n=[len(l.split()) for l in L];tot=sum(n);hop=int(.02*sr);env=np.array([np.abs(a[j:j+hop]).mean() for j in range(0,len(a)-hop,hop)])
    cuts=[0];k=0
    for ln in n[:-1]:
        k+=ln;t=(w[round(k*(len(w)-1)/max(1,tot-1))] if w else len(a)/sr*k/tot)-0.1   # expected boundary
        lo=max(int((cuts[-1]/sr+0.5)*50),int((t-.5)*50));hi=min(len(env)-1,int((t+.5)*50))
        j=lo+int(np.argmin(env[lo:hi+1])) if hi>lo else int(t*50);cuts.append(int(j*hop))
    cuts.append(len(a));return [a[cuts[i]:cuts[i+1]] for i in range(len(L))]
KD=os.environ.get('KOKORO_DIR','/tmp/kk');GAP=float(os.environ.get('GAP',0.5));LEAD=0.4;TAIL=2.4
os.makedirs(d+'/build/audio',exist_ok=True)
PRE=gemini_all(L,speed);wm=WM;k=None if PRE else Kokoro(KD+'/kokoro-v1.0.onnx',KD+'/voices-v1.0.bin')
sr=24000;mism=[];segs=[];wt=[];t=LEAD;starts=[];durs=[]
for i,line in enumerate(L):
    a,s=(PRE[i],24000) if PRE else k.create(line,voice=voice,speed=speed,lang=M['lang'] if not os.environ.get('TTS_VOICE_FIXED') else ('en-us' if voice[0]=='a' else 'en-gb'))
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
json.dump({'lines':L,'starts':starts,'durs':durs,'end':end,'env':env,'envfps':48,'wt':wt,'voice':voice if not PRE else 'gemini:'+GVOICE,'tts_backend':'gemini' if PRE else 'kokoro','mood':MD,'sr':sr,'align_mismatch':mism},open(d+'/timeline.json','w'))
print('end',end,'mood',MD,'voice',voice)

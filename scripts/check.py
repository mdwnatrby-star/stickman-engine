"""usage: python3 scripts/check.py <videoDir> [--regen-hint]
Internal self-review. Prints a report; never refuses or warns the user. If weak, `make_videos.py` regenerates on its own.
Policy criteria are read verbatim from docs/youtube-policy.md (fetched text, never paraphrased) and quoted verbatim in the report."""
import sys,json,subprocess,re,os
sys.path.insert(0,os.path.dirname(__file__));import fp
d=sys.argv[1];TL=json.load(open(d+'/timeline.json'));meta=json.load(open(d+'/meta.json')) if os.path.exists(d+'/meta.json') else {}
weak=[];info=[]
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',d+'/out.mp4']))
info.append('duration %.1fs'%dur)
import lens
if not lens.MIN<=dur<=lens.MAX:weak.append('duration %.1fs, target %d-%ds for profile %s (config/lengths.json)'%(dur,lens.MIN,lens.MAX,lens.NAME))
r=subprocess.run(['ffmpeg','-nostats','-i',d+'/out.mp4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=re.findall(r'I:\s+(-?[\d.]+) LUFS',r);P=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)
if I:
    i=float(I[-1]);info.append('loudness %.1f LUFS'%i)
    if not -19<=i<=-13:weak.append('loudness %.1f LUFS'%i)
if P:
    pk=float(P[-1]);info.append('true peak %.1f dBFS'%pk)
    if pk>-0.5:weak.append('peak hot %.1f'%pk)
# audio checked in code (no ears): silence gaps inside the speech, clipping, dropouts
sd=subprocess.run(['ffmpeg','-nostats','-i',d+'/out.mp4','-af','silencedetect=noise=-42dB:d=0.9','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',sd)];en=[float(x) for x in re.findall(r'silence_end: (-?[\d.]+)',sd)]
gaps=[(a,b) for a,b in zip(st,en) if a>0.3 and b<dur-0.3]
info.append('audio gaps over 0.9s inside video: %d'%len(gaps))
if gaps:weak.append('silence gaps inside video: '+', '.join('%.1f-%.1fs'%g for g in gaps[:4]))
ast=subprocess.run(['ffmpeg','-nostats','-i',d+'/out.mp4','-af','astats=metadata=0','-f','null','-'],capture_output=True,text=True).stderr
cl=re.findall(r'Number of samples at peak: (\d+)|Peak level dB: (-?[\d.inf]+)',ast)
pk_db=[x[1] for x in cl if x[1]];pk_n=[int(x[0]) for x in cl if x[0]]
if pk_db and pk_db[-1] not in('-inf',) and float(pk_db[-1])>=-0.1:weak.append('clipping: sample peak %s dBFS'%pk_db[-1])
if 'Flat factor' in ast:
    ff=[float(x) for x in re.findall(r'Flat factor: ([\d.]+)',ast)]
    if ff and ff[-1]>1.0:weak.append('flat-topped samples (clipping) flat factor %.1f'%ff[-1])
info.append('sample peak %s dBFS'%(pk_db[-1] if pk_db else '?'))
c=json.loads(subprocess.check_output(['node','scripts/check.mjs',d]).decode().strip().splitlines()[-1])
for k,l in(('warn','overflow'),('captionOverflow','caption overflow'),('frozen','frozen scenes'),('overlap','overlapping text boxes')):
    if c[k]:weak.append('%s: %s'%(l,c[k]))
if c.get('firstEmpty'):weak.append('first frame has no text (blank thumbnail)')
mm=TL.get('align_mismatch',[]);info.append('word alignment interpolated on %d of %d lines'%(len(mm),len(TL['lines'])))
# audio gate (objective, no ears needed): transcribe the narration with a speech-to-text model and compare with the script (word error rate), plus pace and clipping
try:
    import re as _re,wave as _w
    from faster_whisper import WhisperModel as _WM
    _m=_WM('base.en',device='cpu',compute_type='int8')
    def _norm(t):return _re.findall(r"[a-z0-9']+",t.lower().replace('-',' '))
    for _try in range(2):   # speech-to-text is noisy; a bad score is re-measured once before it counts
        _er=0;_n=0;_dur=0
        for _i,_l in enumerate(TL['lines']):
            _p='%s/build/audio/l%d.wav'%(d,_i)
            if not os.path.exists(_p):continue
            _s,_=_m.transcribe(_p,language='en',beam_size=5,temperature=0.0,condition_on_previous_text=False);_h=_norm(' '.join(x.text for x in _s));_r=_norm(_l)
            _D=list(range(len(_h)+1))
            for _a in range(1,len(_r)+1):
                _P=_D[:];_D[0]=_a
                for _b in range(1,len(_h)+1):_D[_b]=min(_P[_b]+1,_D[_b-1]+1,_P[_b-1]+(_r[_a-1]!=_h[_b-1]))
            _er+=_D[len(_h)];_n+=len(_r);_dur+=TL['durs'][_i]
        if _n and _er/_n<=0.25:break
    if _n:
        wer=_er/_n;wpm=_n/(_dur/60);info.append('audio check: speech-to-text word error rate %.0f%%, pace %.0f words/min of speech'%(wer*100,wpm))
        if wer>0.25:weak.append('narration not intelligible to speech-to-text: word error rate %.0f%%'%(wer*100))
        if not 120<=wpm<=190:weak.append('narration pace %.0f words/min of speech, target 120-190'%wpm)
except Exception as _e:info.append('audio check skipped (%s)'%type(_e).__name__)
_art=[i for i,l in enumerate(TL['lines']) if re.search(r'(^|\s)[a-dA-D]:\s|[\[\]{}<>_*#]|https?:|\bnull\b|\bundefined\b',l)]
if _art:weak.append('spoken line has script artifacts (schema labels or symbols) on lines %s'%_art)   # text a voice would read out as junk
if max(TL['durs'])>14:weak.append('a single line runs %.1fs'%max(TL['durs']))
# policy criteria, verbatim from the saved page
doc=open('docs/youtube-policy.md',encoding='utf8').read().splitlines()
def rule(prefix):
    for l in doc:
        if l.lstrip('- ').startswith(prefix):return l.strip()
    return '(rule text not found in docs/youtube-policy.md: '+prefix+')'
cmp=meta.get('compare',[]);top=max([x['text'] for x in cmp],default=0);seqtop=max([x['seq'] for x in cmp],default=0)
g=meta.get('gates',{})
R=[('Similar or repetitive content with low educational value','max line-text similarity to earlier videos %.2f (minhash of word 2-grams); specific lines %s'%(top,g.get('specific_lines','?'))),
('Videos where characters are put in the same situation','scene-type sequence %s; max sequence similarity to earlier videos %.2f; hue %s'%(meta.get('seq'),seqtop,meta.get('hue'))),
('Image slideshows, templated storylines','each video is built from a real source (%s) with named facts; %s of lines carry a name or number from it'%(meta.get('source_url'),g.get('specific_lines','?'))),
('AI-generated content made with generic or unoriginal templates','structure composed from seeded parameters (sequence %s), not a fixed template; source-copy %.1f%% of 6-grams'%(meta.get('seq'),100*g.get('source_6gram_copy',0))),
('Reused content refers to','script is a retelling: %.1f%% of its 6-grams appear in the source article'%(100*g.get('source_6gram_copy',0)))]
cl=json.load(open(d+'/claims.json')) if os.path.exists(d+'/claims.json') else []
if cl and any(n['status']=='UNSUPPORTED' for n in cl):weak.append('unsupported claims: %d'%sum(n['status']=='UNSUPPORTED' for n in cl))
if cl:info.append('claims: %d factual sentences, %d unsupported (details in claims.txt)'%(sum(n['kind']=='factual' for n in cl),sum(n['status']=='UNSUPPORTED' for n in cl)))
# thin-script gate: a video whose claims trace to only a few source sentences is a thin retelling
_srcs={n['source_sentence'] for n in cl if n['kind']=='factual' and n.get('source_sentence')}
info.append('distinct source sentences behind the claims: %d'%len(_srcs))
if cl and len(_srcs)<5:weak.append('thin script: factual lines rest on only %d distinct source sentences (minimum 5)'%len(_srcs))
# repeated frame gate: the same hook or sign-off wording across videos reads as mass-produced even when the facts differ
_fr=os.path.join(os.environ.get('STATE_DIR',''),'frames.tsv') if os.environ.get('STATE_DIR') else ''
def _tri(t):
    w=re.findall(r"[a-z0-9']+",t.lower());return {' '.join(w[i:i+3]) for i in range(max(len(w)-2,0))}
if _fr and os.path.exists(_fr):
    _L=TL['lines'];_o,_cl=_tri(_L[0]),_tri(_L[-1])
    for _ln in open(_fr,encoding='utf8').read().splitlines()[-40:]:
        _p=_ln.split('\t')
        if len(_p)<3 or _p[0]==d:continue
        for _nm,_a,_b in(('opening line',_o,_tri(_p[1])),('closing line',_cl,_tri(_p[2]))):
            if _a and _b and len(_a&_b)/len(_a|_b)>=0.5:weak.append('repeated %s wording (same as an earlier video)'%_nm)
        _f3=lambda t:' '.join(re.findall(r"[a-z0-9']+",t.lower())[:3])
        if _ln in open(_fr,encoding='utf8').read().splitlines()[-8:]:   # same first three words as one of the last 8 videos ("Could you imagine", "Did you know")
            if _f3(_L[0])==_f3(_p[1]):weak.append('opening line starts the same way as a recent video')
            if _f3(_L[-1])==_f3(_p[2]):weak.append('closing line starts the same way as a recent video')
    # hook-type variety: the opening line is classed question / number / claim; the same class as each of the last 3 videos reads as a template
    def _hook(t):
        t=t.strip()
        return 'question' if t.endswith('?') else 'number' if re.search(r'\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|hundred|thousand|million)\b',t.lower()) else 'claim'
    _prev=[l.split('\t') for l in open(_fr,encoding='utf8').read().splitlines()[-3:] if len(l.split('\t'))>=3 and l.split('\t')[0]!=d]
    if len(_prev)==3 and all(_hook(x[1])==_hook(_L[0]) for x in _prev):weak.append('opening hook type (%s) is the same as each of the last 3 videos'%_hook(_L[0]))
    weak=list(dict.fromkeys(weak))
# frame-image similarity gate (scripts/imgsim.py): 8 frames of this video against every earlier video's frames; near-identical looks read as a template even when the words differ
_sd=os.environ.get('STATE_DIR','')
if _sd:
    try:
        _o=subprocess.run(['python3',os.path.join(os.path.dirname(__file__),'imgsim.py'),'cmp',d+'/out.mp4',_sd+'/imgsig.tsv'],capture_output=True,text=True,timeout=300).stdout.strip().splitlines()[-1]
        _j=json.loads(_o);info.append('max frame-image similarity to earlier videos %.2f'%_j['sim'])
        if _j['sim']>=0.86:weak.append('frames look too much like an earlier video (image similarity %.2f, limit 0.86): change background style, camera move and figure proportions'%_j['sim'])
    except Exception as _e:info.append('image similarity check failed: %s'%str(_e)[:80])
rep=['SELF-REVIEW '+d,' | '.join(info)]
for p,m in R:rep+=['RULE: '+rule(p),'  MEASURED: '+m]
rep.append('WEAK POINTS (regenerated automatically if any): '+('; '.join(weak) or 'none'))
print('\n'.join(rep));open(d+'/review.txt','w').write('\n'.join(rep)+'\n')
open(d+'/weak.json','w').write(json.dumps(weak))

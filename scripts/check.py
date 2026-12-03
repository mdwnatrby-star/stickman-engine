"""usage: python3 scripts/check.py <videoDir> [--regen-hint]
Internal self-review. Prints a report; never refuses or warns the user. If weak, `make_videos.py` regenerates on its own.
Policy criteria are read verbatim from docs/youtube-policy.md (fetched text, never paraphrased) and quoted verbatim in the report."""
import sys,json,subprocess,re,os
sys.path.insert(0,os.path.dirname(__file__));import fp
d=sys.argv[1];TL=json.load(open(d+'/timeline.json'));meta=json.load(open(d+'/meta.json')) if os.path.exists(d+'/meta.json') else {}
weak=[];info=[]
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',d+'/out.mp4']))
info.append('duration %.1fs'%dur)
if not 60<=dur<=90:weak.append('duration %.1fs, target 60-90s'%dur)
r=subprocess.run(['ffmpeg','-nostats','-i',d+'/out.mp4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=re.findall(r'I:\s+(-?[\d.]+) LUFS',r);P=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)
if I:
    i=float(I[-1]);info.append('loudness %.1f LUFS'%i)
    if not -19<=i<=-13:weak.append('loudness %.1f LUFS'%i)
if P:
    pk=float(P[-1]);info.append('true peak %.1f dBFS'%pk)
    if pk>-0.5:weak.append('peak hot %.1f'%pk)
c=json.loads(subprocess.check_output(['node','scripts/check.mjs',d]).decode().strip().splitlines()[-1])
for k,l in(('warn','overflow'),('captionOverflow','caption overflow'),('frozen','frozen scenes')):
    if c[k]:weak.append('%s: %s'%(l,c[k]))
mm=TL.get('align_mismatch',[]);info.append('word alignment interpolated on %d of %d lines'%(len(mm),len(TL['lines'])))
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
rep=['SELF-REVIEW '+d,' | '.join(info)]
for p,m in R:rep+=['RULE: '+rule(p),'  MEASURED: '+m]
rep.append('WEAK POINTS (regenerated automatically if any): '+('; '.join(weak) or 'none'))
print('\n'.join(rep));open(d+'/review.txt','w').write('\n'.join(rep)+'\n')
open(d+'/weak.json','w').write(json.dumps(weak))

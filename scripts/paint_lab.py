"""Paint lab (CI): the real paint step (look cell + scene cell, parallel across providers) on the Octopus stand-in lines; stills + sheet + report to labs/paint/."""
import sys,os,json,subprocess,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import paint
lines=json.load(open('labs/octopus_lines.json'));out='labs/paint';os.makedirs(out,exist_ok=True)
spec,rep=paint.run(out,'How smart is an octopus?',lines)
json.dump(rep,open(out+'/paint_report.json','w'),indent=1)
if not spec:   # never leave a stale sheet behind: a failed gate must not look like the previous run's frames
    for f in ('sheet.png',)+tuple('scene%d.json'%i for i in range(12)):   # keep still*.png: a failed run must still show what was drawn
        try:os.remove(out+'/'+f)
        except OSError:pass
    print('PAINT FAILED',rep.get('failed'),'gate_mode',rep.get('gate_mode'));sys.exit(0)
json.dump(spec['look'],open(out+'/look.json','w'),indent=1)
for i,s in enumerate(spec['scenes']):json.dump(s,open('%s/scene%d.json'%(out,i),'w'),indent=1)
n=len(lines);starts=[0.4+6*i for i in range(n)];durs=[5.5]*n
TL={'lines':lines,'starts':starts,'durs':durs,'end':starts[-1]+durs[-1],'env':[0.0]*48*40,'envfps':48,'wt':[[round(k*.33,2) for k in range(len(l.split())+1)] for l in lines],'voice':'lab','sr':24000}
json.dump(TL,open(out+'/timeline.json','w'));json.dump([],open(out+'/sfx.json','w'))
open(out+'/scenes.js','w').write('const SPEC='+json.dumps({k:spec[k] for k in('title','style','scenes')})+';\n'+open('engine/templates.js').read())
ts=[starts[i]+3.5 for i in range(n)]
subprocess.call(['node','scripts/render.mjs',out,'stills']+[str(x) for x in ts],env={**os.environ,'RENDER_SCALE':'1'})
from PIL import Image
ims=[]
for i,x in enumerate(ts):
    src='%s/build/frames/s%s.png'%(out,str(x))
    if os.path.exists(src):shutil.copy(src,'%s/still%d.png'%(out,i));ims.append(Image.open(src).convert('RGB'))
if ims:
    sh=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),'white');x=0
    for i in ims:sh.paste(i,(x,0));x+=i.width
    sh.save(out+'/sheet.png')
shutil.rmtree(out+'/build',ignore_errors=True)
print(json.dumps({'gate_mode':rep.get('gate_mode'),'seconds':rep.get('seconds'),'scenes':[(r or {}).get('ok') for r in rep['scenes']],'models':[(r or {}).get('model') for r in rep['scenes']]}))

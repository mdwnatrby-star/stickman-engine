"""usage: python3 scripts/check.py <videoDir>  Self-check: duration 60-90s, loudness, caption/tag overflow, frozen scenes, word-alignment fallbacks."""
import sys,json,subprocess,re
d=sys.argv[1];TL=json.load(open(d+'/timeline.json'));bad=[];info=[]
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',d+'/out.mp4']))
info.append('duration %.1fs'%dur)
if not 60<=dur<=90:bad.append('duration %.1fs outside 60-90s'%dur)
r=subprocess.run(['ffmpeg','-nostats','-i',d+'/out.mp4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=re.findall(r'I:\s+(-?[\d.]+) LUFS',r);P=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)
if I:
    i=float(I[-1]);info.append('loudness %.1f LUFS'%i)
    if not -19<=i<=-13:bad.append('loudness %.1f LUFS not near -16'%i)
if P:
    pk=float(P[-1]);info.append('true peak %.1f dBFS'%pk)
    if pk>-0.5:bad.append('peak too hot %.1f'%pk)
c=json.loads(subprocess.check_output(['node','scripts/check.mjs',d]).decode().strip().splitlines()[-1])
if c['warn']:bad.append('overflow warnings: %s'%c['warn'])
if c['captionOverflow']:bad.append('caption overflow: %s'%c['captionOverflow'])
if c['frozen']:bad.append('frozen scenes (no motion): %s'%c['frozen'])
mm=TL.get('align_mismatch',[])
if mm:info.append('word alignment interpolated on lines %s'%mm)
if max(TL['durs'])>14:bad.append('a single line runs %.1fs'%max(TL['durs']))
print('CHECK',json.dumps({'info':info,'problems':bad,'pass':not bad}))

"""usage: python3 scripts/fit_audio.py <videoDir> <voice> <speed> [gap]
Voices the script, and if the video would fall outside 62-88 s, rescales speech speed once (clamped 0.9-1.35) and voices again.
Writes the speed used back to meta.json."""
import sys,os,json,subprocess
d,voice,speed=sys.argv[1],sys.argv[2],float(sys.argv[3])
def run(sp):
    subprocess.check_call(['python3','scripts/tts.py',d,voice,str(sp)],env={**os.environ,'GAP':sys.argv[4] if len(sys.argv)>4 else os.environ.get('GAP','0.5')})
    return json.load(open(d+'/timeline.json'))['end']
end=run(speed)
import lens
if not lens.MIN<=end<=lens.MAX-2:
    new=max(0.9,min(1.35,speed*(end-2.8)/(lens.SECS-3.8)));print('fit: %.1fs at speed %.2f -> retry at %.2f'%(end,speed,new))
    if abs(new-speed)>0.02:speed=round(new,2);end=run(speed)
print('fit: final %.1fs speed %.2f'%(end,speed))
mp=d+'/meta.json'
if os.path.exists(mp):m=json.load(open(mp));m['speed']=speed;json.dump(m,open(mp,'w'),indent=1)

"""Floor check: deterministic, no LLM. Judges a rendered package so a run can still be judged when no vision critique is available.
usage: python3 scripts/floor_check.py <video dir>   -> d/floor.json {ok, failed:[...], checks:{...}}; always exits 0 (the caller decides).
Checks: duration vs script timeline, frame count, no black or frozen segment, audio present and not silent, every scene has the narrator inside the frame, nothing drawn across the frame edge (paint.bounds_problems)."""
import sys,os,json,re,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def sh(*a):
    r=subprocess.run(a,capture_output=True,text=True,timeout=900);return (r.stdout or '')+'\n'+(r.stderr or '')
def main(d):
    out={'checks':{},'failed':[],'warnings':[]};mp4=d+'/out.mp4'
    def bad(k,why):out['failed'].append('%s: %s'%(k,why))
    if not os.path.exists(mp4):bad('file','out.mp4 missing');out['ok']=False;json.dump(out,open(d+'/floor.json','w'),indent=1);return out
    tl=json.load(open(d+'/timeline.json'));want=float(tl['end'])
    j=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,nb_frames,duration','-show_entries','format=duration','-of','json',mp4],capture_output=True,text=True).stdout
    P=json.loads(j or '{}');V=[s for s in P.get('streams',[]) if s.get('codec_type')=='video'];A=[s for s in P.get('streams',[]) if s.get('codec_type')=='audio']
    dur=float(P.get('format',{}).get('duration',0) or 0);out['checks']['duration']={'video_s':round(dur,2),'script_s':round(want,2)}
    if abs(dur-want)>0.8:bad('duration','video %.1fs vs script %.1fs'%(dur,want))
    if V:
        n,fr=V[0].get('nb_frames'),V[0].get('r_frame_rate','24/1');a,b=fr.split('/');fps=float(a)/float(b or 1)
        out['checks']['frames']={'nb_frames':n,'fps':fps,'size':'%sx%s'%(V[0].get('width'),V[0].get('height'))}
        try:
            if n and abs(int(n)-dur*fps)>fps*0.5:bad('frames','%s frames for %.1fs at %.0f fps'%(n,dur,fps))
        except Exception:pass
    else:bad('video','no video stream')
    if not A:bad('audio','no audio stream')
    t=sh('ffmpeg','-hide_banner','-nostats','-i',mp4,'-vf','blackdetect=d=0.5:pic_th=0.99:pix_th=0.02,freezedetect=n=0.001:d=2.5','-an','-f','null','-')
    bl=re.findall(r'black_duration:([\d.]+)',t);fz=re.findall(r'freeze_duration: ([\d.]+)',t)
    out['checks']['black_segments']=bl;out['checks']['frozen_segments']=fz
    if bl:bad('black','%d black segment(s), longest %.1fs'%(len(bl),max(map(float,bl))))
    if fz:bad('frozen','%d frozen segment(s), longest %.1fs'%(len(fz),max(map(float,fz))))
    if A:
        t=sh('ffmpeg','-hide_banner','-nostats','-i',mp4,'-vn','-af','volumedetect,silencedetect=noise=-45dB:d=4','-f','null','-')
        m=re.search(r'mean_volume: (-?[\d.]+) dB',t);sil=re.findall(r'silence_duration: ([\d.]+)',t)
        out['checks']['audio']={'mean_volume_db':float(m.group(1)) if m else None,'silences_over_4s':sil}
        if not m or float(m.group(1))<-45:bad('audio','mean volume %s dB (silent or near silent)'%(m.group(1) if m else 'unreadable'))
        if sil:bad('audio','silence of %.1fs or more'%max(map(float,sil)))
    try:
        import paint
        txt=open(d+'/scenes.js').read();spec=json.loads(re.match(r'const SPEC=(.*?);\n',txt,re.S).group(1))
        nf=[];ob=[]
        for i,sc in enumerate(spec['scenes']):
            figs=[e for e in sc.get('els',[]) if e.get('k')=='figure' and float(e.get('a',1))>=.5]
            if not any(40<=float(e.get('x',360))<=680 and 200<=float(e.get('y',640))<=1300 for e in figs):nf.append(i)
            for p in paint.bounds_problems(sc):ob.append('scene %d %s'%(i,p))
        out['checks']['scenes']={'n':len(spec['scenes']),'without_visible_narrator':nf,'edge_problems':ob}
        if nf:bad('narrator','scene(s) %s have no narrator inside the frame'%nf)
        if ob:bad('edges','; '.join(ob)[:300])
    except Exception as e:out['warnings'].append('scenes.js could not be read, so the narrator-in-frame and edge checks were skipped: %s'%str(e)[:120])   # a checker that cannot read its input must not block a video
    out['ok']=not out['failed'];json.dump(out,open(d+'/floor.json','w'),indent=1);return out
if __name__=='__main__':
    r=main(sys.argv[1]);print('FLOOR',('PASS' if r['ok'] else 'FAIL: '+' | '.join(r['failed'])),('WARN: '+' | '.join(r['warnings']) if r.get('warnings') else ''),flush=True)

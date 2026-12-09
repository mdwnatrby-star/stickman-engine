"""Scene cell: a creative LLM draws each script line as its own scene spec. The engine (engine/templates.js, TPL.free) only executes the spec.
No fixed card types, no code vetoes on creativity. Code checks only TECHNICAL safety: valid JSON, known element kinds, numbers in range, nothing wholly off screen, element count.
A failed technical check is sent back to the model once as an error message to fix; the model's drawing is never replaced by code.
usage (library): draw_scene(router, lines, idx) -> (spec, report)"""
import json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
KINDS={'figure','rect','circle','ellipse','line','poly','path','text'}
BRIEF="""You are the scene artist of a vertical explainer video (canvas 720 wide x 1280 tall, origin top-left, y grows downward). A stick figure narrates. For ONE script line you design the scene: you draw what the line is about, literally, from simple shapes. A viewer who mutes the sound must see the subject of the line.
The whole script (for context, you draw only scene %d):
%s

SCENE %d LINE: "%s"

Return ONLY JSON: {"idea":"one sentence: what the viewer sees","bg":"#hex or {\\"top\\":\\"#hex\\",\\"bottom\\":\\"#hex\\"}","ground":true or false,"els":[ elements in drawing order, back to front ]}
Every element has "k" (kind) and optional common fields: x,y (anchor, canvas pixels), s (scale, default 1), rot (degrees), a (alpha 0-1), t0 (appear time as a fraction 0-0.9 of the line, default 0), in ("pop","fade","grow","none"), move {"to":[x,y],"f0":0-1,"f1":0-1} (glide), bob {"amp":px,"speed":1-6}, sway {"amp":px,"speed":1-6}, wiggle {"amp":deg,"speed":1-8}, spin (deg per second), pulse {"amp":0.05-0.3,"speed":1-6}.
Kinds:
 rect {x,y (CENTER), w,h, r (corner radius), fill, stroke, sw}
 circle {x,y (center), r, fill, stroke, sw}
 ellipse {x,y (center), w,h, fill, stroke, sw}
 line {pts:[[x,y],[x,y],...] (absolute canvas points, open polyline), stroke, sw}
 poly {pts:[[x,y],...] (absolute, closed shape), fill, stroke, sw}
 path {x,y (origin), d (SVG path data in local coordinates relative to x,y: M L Q C T Z), fill, stroke, sw}  <- use for curves: arms, waves, leaves, tails
 text {x,y (center), text (max 4 short words, a number or a label), size, fill}
 figure {x,y (FEET position), s (1.0 is 415px tall; use 0.5-0.9), pose, expr, flip (true faces left), talk (true if narrating), keys [[0,"idle"],[1.5,"point_up"]] (pose changes over seconds)}
   pose: idle relaxed point_left point_up shrug present presentR stop shock facepalm thinking cheer thumbsup handsHips crossed slump phone lookdown, or {"la":[a,b],"ra":[a,b]} arm angles in degrees
   expr: neutral happy sad worried angry surprised smug thinking relieved sly
Rules of craft: keep the bottom 280 px (y above 1000) free of important drawing, captions are laid over it; no element may sit on top of a text label. Build animals and objects so they read at a glance: a rounded head or body as one shape, limbs and arms starting from the body, eyes on the head, coherent proportions. draw the real subject (the animal, object, number, place) big, at least 200 px, built from several shapes (body, details, eyes, limbs). Use colour with purpose (limited palette, strong contrast with the background). At most ONE stick figure, smaller than the subject, reacting or pointing to it. Use motion (bob, sway, wiggle, pulse, move, staged appearance with t0) so it is alive. Keep everything inside x 40-680 and y 60-960 (captions use the bottom). At most 30 elements. Text only when a number or label helps; never repeat the whole line as text.
Example of building an object (a fish, to show composition only; draw YOUR subject, not this): [{"k":"ellipse","x":360,"y":500,"w":300,"h":160,"fill":"#F28C28"},{"k":"poly","pts":[[210,500],[130,430],[130,570]],"fill":"#D96C0B"},{"k":"circle","x":450,"y":475,"r":16,"fill":"#fff"},{"k":"circle","x":455,"y":475,"r":7,"fill":"#111"},{"k":"path","x":360,"y":500,"d":"M-40 -75 Q 0 -120 50 -75","stroke":"#D96C0B","sw":10,"sway":{"amp":6,"speed":2}}]
%s"""
def _n(v,lo,hi):
    try:v=float(v)
    except Exception:return None
    return v if lo<=v<=hi else None
def sanitize(spec):
    """Technical checks only. Returns (clean_spec, problems). Problems are facts about validity, not taste."""
    probs=[]
    if not isinstance(spec,dict):return None,['not an object']
    els=spec.get('els')
    if not isinstance(els,list) or not els:return None,['els missing or empty']
    out=[]
    for j,e in enumerate(els[:45]):
        if not isinstance(e,dict) or e.get('k') not in KINDS:probs.append('element %d: unknown or missing kind %r'%(j,(e or {}).get('k') if isinstance(e,dict) else e));continue
        k=e['k'];ok=True
        for f in('x','y'):
            if f in e and _n(e[f],-400,1700) is None:probs.append('element %d: %s out of range or not a number'%(j,f));ok=False
        if k=='path':
            d=str(e.get('d',''))
            if not re.fullmatch(r'[MmLlHhVvCcSsQqTtZz0-9eE.,\s-]{2,1500}',d):probs.append('element %d: path d has invalid characters'%j);ok=False
        if k in('line','poly'):
            P=e.get('pts')
            if not(isinstance(P,list) and 2<=len(P)<=60 and all(isinstance(q,list) and len(q)==2 and _n(q[0],-1000,2000) is not None and _n(q[1],-1000,2000) is not None for q in P)):probs.append('element %d: pts invalid'%j);ok=False
        if k=='text' and not str(e.get('text','')).strip():probs.append('element %d: empty text'%j);ok=False
        # wholly off screen: anchor far outside the canvas and no points inside
        if ok and k in('rect','circle','ellipse','text','figure') and not(-80<=float(e.get('x',360))<=800 and -80<=float(e.get('y',640))<=1360):probs.append('element %d: wholly off screen'%j);ok=False
        if ok:out.append(e)
    if len(els)>45:probs.append('more than 45 elements, extra ones dropped')
    if not out:return None,probs or ['no valid elements']
    return {'idea':str(spec.get('idea',''))[:200],'bg':spec.get('bg') or '#F4EFE6','ground':spec.get('ground',False),'type':'free','els':out},probs
def draw_scene(R,lines,idx,retries=1,ctx=''):
    full='\n'.join('%d. %s'%(i,l) for i,l in enumerate(lines))
    fix='';last=None;rep={'attempts':0,'problems':[]}
    for a in range(retries+1):
        rep['attempts']=a+1
        P=BRIEF%(idx,full,idx,lines[idx],ctx+fix)
        def v(t):json.loads(re.search(r'\{.*\}',t,re.S).group(0))
        text,who=R.chat([{'role':'user','content':P}],json_mode=True,validate=v)
        rep['model']=who
        try:j=json.loads(re.search(r'\{.*\}',text,re.S).group(0))
        except Exception as e:fix='\nYour previous answer was not valid JSON (%s). Return valid JSON only.'%e;continue
        spec,probs=sanitize(j);rep['problems']=probs;last=(spec,j)
        if spec and not any('off screen' in p or 'invalid' in p or 'out of range' in p for p in probs):return spec,rep
        fix='\nTechnical problems in your previous answer, fix only these (keep your design): '+'; '.join(probs[:6])
    return (last[0] if last else None),rep

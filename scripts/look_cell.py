"""Look cell: a creative LLM decides the visual identity of ONE video from its topic and script: palette, background mood, figure colours, camera move, how the figure is staged and how things move.
There is no shared default look. Code only checks that colours are valid hex and numbers are in range (technical safety).
draw_look(router, topic, lines) -> (look, report)"""
import json,re
HEX=re.compile(r'^#[0-9a-fA-F]{6}$')
BRIEF="""You are the art director of ONE vertical explainer video (720x1280, a stick figure narrates). Decide the visual identity of this video from its topic, so it looks different from any other video.
TOPIC: %s
SCRIPT:
%s

Return ONLY JSON: {"mood":"one sentence: the feeling and world of this video","bg_top":"#RRGGBB","bg_bottom":"#RRGGBB","ink":"#RRGGBB (outline and text colour, strong contrast with the background)","accent":"#RRGGBB","shirt":"#RRGGBB (stick figure's shirt)","cap":"#RRGGBB (figure's cap)","ground":"#RRGGBB or null (colour of a ground strip, null for none)","camera":0-6 (0 slow zoom in, 1 zoom out, 2 drift left, 3 drift right, 4 gentle rise, 5 strong zoom out, 6 static),"staging":"one sentence: where the figure stands and how it relates to the subject (e.g. small in a corner pointing, or peeking from behind things)","motion":"one sentence: the motion style (e.g. slow floaty, snappy pops, constant gentle sway)"}
Choose colours from the subject (deep sea, desert, night sky, lab, kitchen...) not from habit. Strong contrast between background and subject colours."""
def sanitize(j):
    probs=[]
    if not isinstance(j,dict):return None,['not an object']
    out={'mood':str(j.get('mood',''))[:200],'staging':str(j.get('staging',''))[:240],'motion':str(j.get('motion',''))[:240]}
    for k in('bg_top','bg_bottom','ink','accent','shirt','cap'):
        v=j.get(k)
        if isinstance(v,str) and HEX.match(v):out[k]=v
        else:probs.append('%s is not a #RRGGBB colour'%k)
    g=j.get('ground');out['ground']=g if isinstance(g,str) and HEX.match(g) else None
    try:c=int(j.get('camera',0));out['camera']=c if 0<=c<=6 else 0
    except Exception:out['camera']=0
    need=[k for k in('bg_top','bg_bottom','ink') if k not in out]
    return (None if need else out),probs
def draw_look(R,topic,lines):
    fix='';rep={'attempts':0};last=None
    for a in range(2):
        rep['attempts']=a+1
        def v(t):json.loads(re.search(r'\{.*\}',t,re.S).group(0))
        text,who=R.chat([{'role':'user','content':BRIEF%(topic,'\n'.join('%d. %s'%(i,l) for i,l in enumerate(lines)))+fix}],json_mode=True,validate=v)
        rep['model']=who
        try:j=json.loads(re.search(r'\{.*\}',text,re.S).group(0))
        except Exception as e:fix='\nYour previous answer was not valid JSON. Return valid JSON only.';continue
        look,probs=sanitize(j);rep['problems']=probs
        if look and not probs:return look,rep
        fix='\nTechnical problems, fix only these: '+'; '.join(probs)
        if look:last=look
    return last,rep

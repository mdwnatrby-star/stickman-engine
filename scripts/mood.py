"""Narration mood from the script text, plain code. mood(lines) -> name; MOODS[name] -> Gemini voice+style, Kokoro voice+lang+speed factor.
A video can force one with <videoDir>/mood.txt."""
import re
MOODS={
 'dramatic':dict(g='Charon',style='serious, dramatic documentary narrator, low and measured, tension in the pauses, slow',k='bm_george',lang='en-gb',f=0.93),
 'upbeat':dict(g='Puck',style='cheerful and playful, smiling while talking, light and lively, quick',k='af_heart',lang='en-us',f=1.04),
 'calm':dict(g='Achernar',style='calm, curious, thoughtful science explainer, gentle and clear, unhurried',k='bf_emma',lang='en-gb',f=0.96),
 'energetic':dict(g='Fenrir',style='energetic, enthusiastic tech presenter, punchy, confident, fast',k='am_adam',lang='en-us',f=1.07),
 'neutral':dict(g='Kore',style='clear, warm explainer narration',k='am_michael',lang='en-us',f=1.0)}
KW={
 'dramatic':'war battle killed death died murder crime prison trial executed massacre army soldiers siege empire invasion revolt rebellion disaster famine plague genocide persecuted conquered assassinated sentenced police victims jews nazi holocaust ghetto deported refugees slavery',
 'upbeat':'funny strange weird bizarre odd tiny cute silly joke jokes festival party animal animals cake candy comedy hilarious prank pranks laugh',
 'calm':'star planet orbit atom cell species brain psychology study experiment theory physics chemistry biology gene evolution climate ocean forest river mineral light wave energy bias effect',
 'energetic':'computer software internet app phone robot ai chip network startup tech data code online digital password hack scam battery smartphone algorithm'}
def mood(lines):
    w=re.findall(r"[a-z]+",' '.join(lines).lower());sc={}
    for m,k in KW.items():
        ks=set(k.split());sc[m]=sum(1 for x in w if x in ks)
    # default calm: most stories (history, people, products) read best unhurried. A mood needs 3+ hits and a clear lead.
    order=['dramatic','calm','upbeat','energetic'];b=max(order,key=lambda m:(sc[m],-order.index(m)));rest=sorted(sc.values())[-2]
    return b if sc[b]>=3 and sc[b]>rest else 'calm'

"""Claim-support check. Plain code, no LLM. Every factual sentence of the script must be traceable to a sentence of the source article.
A sentence counts as FACTUAL when it has a number, a proper name (a capitalised word that is not the first word) or is a long declarative statement.
Questions, very short sentences, hedged or rhetorical sentences (might, seems, imagine, think and similar) with no number or name, and address-the-viewer lines are FRAMING and are recorded as such.
A factual sentence is SUPPORTED when: (1) all numbers in it appear in the source (digits or number words), (2) at least 70% of its proper names appear in the source,
(3) its best-matching source sentence shares at least 20% of its content words (light stemming).
This is lexical overlap. It cannot tell that a sentence turns a source fact upside down while reusing its words. Unsupported sentences make the draft not ready."""
import re
STOP=set("a an the and or but if then so of to in on at by for with from as is are was were be been being it its this that these those they them their he she his her we you your i me my our not no do does did have has had can could will would should may might just very also than too into over under about after before while when where which who whom what why how there here more most some any each every one all out up down off again only own same such other because until against between through during again further once".split())
NUM={'one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','ten':'10','eleven':'11','twelve':'12','twenty':'20','thirty':'30','forty':'40','fifty':'50','hundred':'100','thousand':'1000','million':'1000000','billion':'1000000000','first':'1','second':'2','third':'3','half':'half'}
def sents(t):
    t=re.sub(r'\s+',' ',t.replace('\n',' '));return [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"\'])',t) if s.strip()]
def stem(w):
    for suf in('ingly','ing','edly','ed','es','s','ly'):
        if len(w)>4 and w.endswith(suf):return w[:-len(suf)]
    return w
def words(s):return [re.sub(r"['\u2019]s$","",w) for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9'\u2019\-]*",s)]
def content(s):return {stem(w.lower()) for w in words(s) if w.lower() not in STOP and len(w)>2}
UNITS={w:i for i,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
TENS={w:(i+2)*10 for i,w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split())}
ORD={w:i+1 for i,w in enumerate('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split())}
ORD.update({'twenty-first':21,'twenty-second':22,'twenty-third':23,'twenty-fourth':24,'twenty-fifth':25,'twenty-sixth':26,'twenty-seventh':27,'twenty-eighth':28,'twenty-ninth':29,'thirtieth':30,'thirty-first':31})
MONTHS='january february march april may june july august september october november december'.split()
def spelled(s):
    """Numbers written as words, as the script spells them for the voice: 'fifty four' 54, 'nineteen fifty five' 1955, 'twenty twenty five' 2025, 'December third' 3."""
    t=re.sub(r'(?<=[a-z])-(?=[a-z])',' ',s.lower());tk=re.findall(r"[a-z]+",t);out=set();i=0
    while i<len(tk):
        w=tk[i]
        if w in UNITS and 11<=UNITS[w]<=19 and i+1<len(tk) and (tk[i+1] in TENS or (tk[i+1]=='oh' and i+2<len(tk) and tk[i+2] in UNITS)):   # year: nineteen fifty five
            if tk[i+1]=='oh':out.add(str(UNITS[w]*100+UNITS[tk[i+2]]));i+=3;continue
            v=UNITS[w]*100+TENS[tk[i+1]];j=i+2
            if j<len(tk) and tk[j] in UNITS and 1<=UNITS[tk[j]]<=9:v+=UNITS[tk[j]];j+=1
            out.add(str(v));i=j;continue
        if w=='twenty' and i+1<len(tk) and tk[i+1] in UNITS and 10<=UNITS[tk[i+1]]<=19:   # twenty ten, twenty sixteen
            out.add(str(2000+UNITS[tk[i+1]]));i+=2;continue
        if w=='two' and i+1<len(tk) and tk[i+1]=='thousand':   # two thousand six, two thousand twenty one
            v=2000;j=i+2
            if j<len(tk) and tk[j] in TENS:
                v+=TENS[tk[j]];j+=1
                if j<len(tk) and tk[j] in UNITS and 1<=UNITS[tk[j]]<=9:v+=UNITS[tk[j]];j+=1
            elif j<len(tk) and tk[j] in UNITS and UNITS[tk[j]]>=1:v+=UNITS[tk[j]];j+=1
            out.add(str(v));i=j;continue
        if w in UNITS and 11<=UNITS[w]<=19 and i+1<len(tk) and tk[i+1]=='hundred':   # thirteen hundred
            out.add(str(UNITS[w]*100));i+=2;continue
        if w=='twenty' and i+1<len(tk) and tk[i+1] in TENS:   # twenty twenty five
            v=2000+TENS[tk[i+1]];j=i+2
            if j<len(tk) and tk[j] in UNITS and 1<=UNITS[tk[j]]<=9:v+=UNITS[tk[j]];j+=1
            out.add(str(v));i=j;continue
        if w in TENS:
            v=TENS[w];j=i+1
            if j<len(tk) and tk[j] in UNITS and 1<=UNITS[tk[j]]<=9:v+=UNITS[tk[j]];j+=1
            elif j<len(tk) and tk[j] in ORD and 1<=ORD[tk[j]]<=9:v+=ORD[tk[j]];j+=1   # twenty third
            out.add(str(v));i=j;continue
        if w in UNITS and w not in('zero','one') and i+1<len(tk) and tk[i+1] in('hundred',):out.add(str(UNITS[w]*100));i+=2;continue
        if w in UNITS and w not in('zero','one'):out.add(str(UNITS[w]));i+=1;continue
        if w in ORD and ((i>0 and tk[i-1] in MONTHS) or (i+1<len(tk) and tk[i+1] in MONTHS)):out.add(str(ORD[w]))
        i+=1
    return out
MULT={'thousand':10**3,'million':10**6,'billion':10**9}
def compound(s):
    """'fifty thousand' 50000, 'three hundred fifty' 350, 'two million' 2000000: the voice spells long numbers the source writes in digits."""
    t=re.sub(r'(?<=[a-z])-(?=[a-z])',' ',s.lower());out=set();rest=s
    for m in re.finditer(r"\b((?:[a-z]+ )?(?:hundred ?)?(?:[a-z]+ ){0,2}?[a-z]+) (thousand|million|billion)\b",t):
        pre=spelled(m.group(1))
        if len(pre)==1:out.add(str(int(next(iter(pre)))*MULT[m.group(2)]));rest=re.sub(re.escape(m.group(0)).replace('\\ ','[ -]'),' X ',rest,flags=re.I)
    for m in re.finditer(r"\b([a-z]+) hundred (?:and )?((?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?: [a-z]+)?|[a-z]+)\b",t):
        a_=UNITS.get(m.group(1));r=spelled(m.group(2))
        if a_ and len(r)==1:out.add(str(a_*100+int(next(iter(r)))));rest=re.sub(re.escape(m.group(0)).replace('\\ ','[ -]'),' X ',rest,flags=re.I)
    return out,rest
def nums(s):
    cv,s=compound(s);out=set(spelled(s))|cv
    prev=''
    for w in words(s):
        lw=w.lower().strip("'-");pv,prev=prev,lw
        if (lw=='hundred' and (pv in UNITS or pv in TENS)) or (lw=='thousand' and pv=='two'):continue   # 'two hundred' is already 200 in spelled()
        if re.search(r'\d',lw):out.add(re.sub(r'[^\d.]','',lw).strip('.') or lw)
        elif lw in NUM and lw not in UNITS and lw not in TENS and lw not in('first','second','third','half'):out.add(NUM[lw])   # 'one'/'first' are too often plain words
    return out
def src_nums(t):
    out=nums(t)
    for m in re.findall(r'\d[\d,]*\.?\d*',t):out.add(m.replace(',','').strip('.'))
    R={'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8,'IX':9,'X':10}   # 'Phase III' in the source is 'phase three' or '3' in a script
    for m in re.finditer(r'\b(?:Phase|Stage|Type|Part|Step|Level|Class|Grade|Group|Tier|Mark|Mk|Chapter|Act|Series)\s+(I{1,3}|IV|VI{0,3}|IX|X)\b',t):out.add(str(R[m.group(1)]))
    # Wikipedia's text extract drops the en dash in ranges ('40-60%' arrives as '4060%', '90-230 minutes' as '90230 minutes'): read such a token as a range, both ends allowed
    for m in re.finditer(r'(?<![\d.,])(\d{3,6})(?=\s?(?:%|percent|minutes?|seconds?|hours?|days?|weeks?|months?|ms|mm|cm|km|kg|mph|Hz)\b|%)',t):
        d=m.group(1)
        for i in range(1,len(d)):
            if d[i]!='0' and d[0]!='0':out.add(d[:i]);out.add(d[i:])
    return out|{x.replace(',','') for x in out}
def names(s):
    w=words(s);return [x for i,x in enumerate(w) if i>0 and x[0].isupper() and not x.isupper() or (i>0 and x.isupper() and len(x)>2 and x not in('I',))]
def fold(t):
    import unicodedata;return unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode()
def polarity(sen,low):
    """Direction checks the word-overlap test cannot do. Returns a reason string when a sentence reverses a source relation, else ''.
    1) 'lower/less/drop' tied to an exclusion cue (birds kept away, excluded, absent) but never to presence: the source says the loss happens when they are PRESENT.
    2) a bare assertion that the followers help or benefit the hosts, with no attribution (thought, suggested, once, 1978), when the source calls the relation parasitic."""
    t=sen.lower()
    excl=re.search(r"\b(kept away|excluded|exclusion|absent|absence|removed|without (?:the )?(?:birds|followers)|no birds)\b",t)
    low_=re.search(r"\b(lower|less|drop|dropped|declin\w*|fell|fall|reduc\w*|worse|poorer)\b",t)
    pres=re.search(r"\b(present|with (?:the )?(?:birds|followers)|when (?:the )?(?:birds|followers)|attend\w*|following)\b",t)
    if excl and low_ and not pres and 'present' in low:return 'direction reversed: lower success is tied to exclusion, source ties it to presence'
    help_=re.search(r"\b(help|helps|helped|helpful|benefit|benefits|benefited|mutualistic|mutualism)\b",t)
    attrib=re.search(r"\b(thought|suggested|once|assumed|believed|idea|view|theory|1978|earlier|claimed|proposed|may|might)\b",t)
    if help_ and re.search(r"\b(birds?|followers?)\b",t) and not attrib and 'parasit' in low:return 'direction reversed: source calls the relation parasitic, sentence states help as fact'
    return ''
def check(lines,src):
    src=fold(src);lines=[fold(x) for x in lines]   # Politecnica vs Politécnica is not an invented name
    S=sents(src);SC=[content(x) for x in S];SN=src_nums(src);low=src.lower();notes=[];bad=[]
    for li,line in enumerate(lines):
        for sen in sents(line):
            cw=content(sen);n=nums(sen);nm=[x for x in names(sen) if x.lower() not in STOP]
            hedge=bool(re.search(r"\b(might|may|could|seems?|sounds?|feels?|imagine|picture|think|maybe|perhaps|probably|wonder|ask yourself|looks like|simple|let us|let's|did you know|here are|here is)\b",sen,re.I))
            teaser=bool(re.match(r'\s*next video\b',sen,re.I))   # the closing pointer to the next video is framing, not a claim about the source
            factual=False if teaser else bool(n or nm or (len(words(sen))>=9 and not sen.rstrip().endswith('?') and not hedge))
            if sen.rstrip().endswith('?') or len(words(sen))<=5:factual=bool(n)   # questions and short lines are framing unless they state a number
            if teaser:factual=False
            best=(0.0,'')
            for x,xc in zip(S,SC):
                if cw:
                    o=len(cw&xc)/len(cw)
                    if o>best[0]:best=(o,x)
            miss_n=sorted(x for x in n if x not in SN and x.lstrip('0') not in SN)
            miss_nm=[x for x in nm if x.lower() not in low]
            ok_nm=(len(nm)-len(miss_nm))/len(nm)>=0.7 if nm else True
            sup=(not factual) or (not miss_n and ok_nm and best[0]>=0.20)
            pol=polarity(sen,low)
            if pol:sup=False;factual=True   # a sentence that reuses the source's words but turns its direction around
            note={'line':li,'sentence':sen,'kind':'factual' if factual else 'framing','status':'supported' if sup else 'UNSUPPORTED' if factual else 'framing','overlap':round(best[0],2),'source_sentence':best[1] if factual else '','missing_numbers':miss_n,'missing_names':miss_nm}
            notes.append(note)
            if not sup:bad.append(note)
    return notes,bad
def report(notes):
    out=[]
    for n in notes:
        out.append('[%s] line %d: %s'%(n['status'],n['line'],n['sentence']))
        if n['kind']=='factual':out.append('    source (overlap %.2f): %s'%(n['overlap'],n['source_sentence'][:240]))
        if n['missing_numbers'] or n['missing_names']:out.append('    not found in source: numbers %s names %s'%(n['missing_numbers'],n['missing_names']))
    return '\n'.join(out)
if __name__=='__main__':
    import sys,json
    d=sys.argv[1];L=json.load(open(d+'/lines.json'));src=open(d+'/source.txt',encoding='utf8').read().split('\n\n',1)[-1]
    notes,bad=check(L,src);print(report(notes));print('factual %d, supported %d, unsupported %d'%(sum(n['kind']=='factual' for n in notes),sum(n['status']=='supported' for n in notes),len(bad)))

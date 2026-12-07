"""Simulated-failure tests for router.py (no network). Run: python3 scripts/test_router.py"""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from router import Router,AllFailed
CFG={'cooldown':{'base_s':5,'max_s':300,'auth_s':900},'providers':[
 {'name':'gemini:g1','kind':'gemini','model':'g1','key_env':'GK'},{'name':'nvidia:n1','kind':'openai','url':'http://n1','model':'n1','key_env':'NK'},
 {'name':'q1','kind':'openai','url':'http://q1','model':'q1','key_env':'QK','enabled':False}]}
ENV={'GK':'a','NK':'b','QK':'c'}
class Clock:
    t=1000.0
    def __call__(s):return s.t
    def sleep(s,x):s.t+=x
def gem(txt):return json.dumps({'candidates':[{'content':{'parts':[{'text':txt}]}}]})
def oai(txt):return json.dumps({'choices':[{'message':{'content':txt}}]})
def mk(script,**kw):
    c=Clock();seen=[]
    def tr(url,body,hdr,to):
        seen.append((url,json.loads(body)));s=script(url,len(seen))
        if isinstance(s,Exception):raise s
        return s
    return Router(CFG,ENV,tr,c.sleep,c,log=lambda m:print('   ',m),budget=kw.get('budget',200)),seen,c
G=lambda u:'generativelanguage' in u
MSG=[{'role':'system','content':'S'},{'role':'user','content':'first'},{'role':'assistant','content':'mid'},{'role':'user','content':'second'}]
def t1():   # 429 on gemini -> nvidia answers with the FULL history
    r,seen,_=mk(lambda u,n:(429,'',{'Retry-After':'30'}) if G(u) else (200,oai('{"a":1}'),{}))
    txt,who=r.chat(MSG);assert who=='nvidia:n1',who
    nv=[b for u,b in seen if 'n1' in u][0]['messages'];assert nv==MSG,nv
    g=[b for u,b in seen if G(u)][0];assert len(g['contents'])==3 and g['systemInstruction'],g
def t2():   # timeout -> next; cooldown skips gemini on the next call
    r,seen,c=mk(lambda u,n:TimeoutError() if G(u) else (200,oai('{"a":1}'),{}),budget=5000)
    assert r.chat(MSG)[1]=='nvidia:n1';k=len(seen);assert r.chat(MSG)[1]=='nvidia:n1';assert sum(1 for u,_ in seen[k:] if G(u))==0,'gemini retried inside cooldown'
    c.t+=400;assert r.chat(MSG)[1]=='nvidia:n1' and any(G(u) for u,_ in seen[k+1:]),'gemini not retried after cooldown'
def t3():   # 503 and non-JSON answer both fall through
    r,_,_=mk(lambda u,n:(503,'x',{}) if G(u) else (200,oai('{"a":1}'),{}));assert r.chat(MSG)[1]=='nvidia:n1'
    r,_,_=mk(lambda u,n:(200,gem('sorry no json'),{}) if G(u) else (200,oai('{"a":1}'),{}));assert r.chat(MSG)[1]=='nvidia:n1'
def t4():   # validate() rejection moves on, same history
    r,seen,_=mk(lambda u,n:(200,gem('{"v":1}'),{}) if G(u) else (200,oai('{"v":2}'),{}))
    def v(t):
        if '"v": 1' in t or '"v":1' in t:raise ValueError('bad')
    assert r.chat(MSG,validate=v)[1]=='nvidia:n1'
def t5():   # all down -> waits for cooldown, recovers
    r,seen,c=mk(lambda u,n:(429,'',{'Retry-After':'20'}) if n<=2 else (200,gem('{"ok":1}') if G(u) else oai('{"ok":1}'),{}))
    t0=c.t;txt,who=r.chat(MSG);assert who=='gemini:g1' and c.t-t0>=19,(who,c.t-t0)
def t6():   # budget exhausted -> AllFailed
    r,_,_=mk(lambda u,n:(500,'',{}),budget=60)
    try:r.chat(MSG);assert 0
    except AllFailed:pass
def t7():   # disabled provider and missing key are skipped; no keys -> error
    r,_,_=mk(lambda u,n:(200,gem('{}'),{}));assert [p['name'] for p in r.providers]==['gemini:g1','nvidia:n1']
    try:Router(CFG,{},lambda *a:None);assert 0
    except AllFailed:pass
def t8():   # 401 puts provider away for the long auth cooldown
    r,seen,c=mk(lambda u,n:(401,'',{}) if G(u) else (200,oai('{"a":1}'),{}),budget=5000)
    r.chat(MSG);c.t+=600;k=len(seen);r.chat(MSG);assert not any(G(u) for u,_ in seen[k:])
def t9():   # env override of model ids
    c=Clock();r=Router(CFG,dict(ENV,GEMINI_TEXT_MODELS='x1,x2'),lambda *a:None,c.sleep,c,log=lambda m:None)
    assert [p['name'] for p in r.providers]==['gemini:x1','gemini:x2','nvidia:n1'],[p['name'] for p in r.providers]
n=0
for k,f in sorted(globals().items()):
    if k.startswith('t') and k[1:].isdigit():
        print(k,(f.__doc__ or '').strip());f();n+=1;print('  PASS')
print('ALL %d TESTS PASSED'%n)

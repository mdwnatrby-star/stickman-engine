"""Stage-1 tests with a fake model (no key needed). Real Wikipedia articles, fake Router."""
import sys,os,json,types
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vet_topic as V
HOOK='is 37 degrees really your normal body temperature, or is normal a whole range?'
title,full=V.fetch('Human body temperature');d,body=V.det(title,HOOK,full)
real=[s for s in V.sentences(body) if 'temperature' in s][:6]
def fake(resp):
    m=types.ModuleType('router')
    class Router:
        def __init__(s,budget=0):pass
        def chat(s,msgs,json_mode=False,validate=None):return json.dumps(resp),'fake:strong'
    m.Router=Router;sys.modules['router']=m
fake({'answerable':True,'quotes':real,'reason':'ok'});r=V.llm(title,HOOK,body);assert r['pass'] and len(r['spine'])==6,r
fake({'answerable':True,'quotes':['A made up sentence about the human body that is not in the article at all.']*6,'reason':'x'});r=V.llm(title,HOOK,body);assert not r['pass'] and 'verbatim' in r['why'][0],r
fake({'answerable':False,'quotes':[],'reason':'history only'});r=V.llm(title,HOOK,body);assert not r['pass'] and 'cannot answer' in r['why'][0],r
sys.modules.pop('router');os.environ.pop('GEMINI_API_KEY',None);os.environ.pop('NVIDIA_API_KEY',None)
r=V.llm(title,HOOK,body);assert not r['pass'] and not r['ran'],r
print('ALL VET TESTS PASSED (good quotes pass; invented quotes fail; unanswerable fails; no model fails closed)')

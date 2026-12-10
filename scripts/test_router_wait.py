"""Exercises the router's wait path with a simulated 429 and a fake clock.

The 2026-12-10 incident: a 45s provider probe slept 900s because the TOPIC_BUDGET env
overrode the caller's explicit budget, so the draw stage expired one answer short of recovery.
These tests fail if a router ever sleeps past the deadline it was given.
"""
import os,sys,unittest
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import router

CFG={'cooldown':{'base_s':5,'max_s':300,'auth_s':900},
     'providers':[{'name':'fake:one','kind':'nvidia','model':'m','url':'http://127.0.0.1/x','key_env':'FAKE_KEY','enabled':True}]}

class Clock:
    def __init__(self):self.t=1000.0
    def __call__(self):return self.t
    def sleep(self,s):self.t+=max(0.0,s)

def rate_limited(url,body,headers,timeout):
    return 429,'{"error":"RESOURCE_EXHAUSTED"}',{'Retry-After':'600'}

def build(budget=None,deadline=None,max_wait=None,clock=None,env=None):
    c=clock or Clock()
    r=router.Router(cfg=CFG,env=env or {'FAKE_KEY':'k','TOPIC_BUDGET':'900'},transport=rate_limited,
                    sleep=c.sleep,clock=c,log=lambda m:None,budget=budget,deadline=deadline,max_wait=max_wait)
    return r,c

class WaitPath(unittest.TestCase):
    def test_explicit_budget_beats_topic_budget_env(self):
        r,c=build(budget=30)                      # env says 900; the caller says 30
        with self.assertRaises(router.AllFailed):r.chat([{'role':'user','content':'hi'}])
        self.assertLessEqual(c.t-1000.0,31.0,'slept %ss past a 30s budget'%(c.t-1000.0))

    def test_absolute_deadline_is_respected(self):
        r,c=build(deadline=1000.0+20)
        with self.assertRaises(router.AllFailed):r.chat([{'role':'user','content':'hi'}])
        self.assertLessEqual(c.t-1000.0,20.5)

    def test_cooldown_cannot_outlast_remaining_budget(self):
        r,c=build(budget=30)                      # provider sends Retry-After 600
        with self.assertRaises(router.AllFailed):r.chat([{'role':'user','content':'hi'}])
        self.assertLessEqual(max(r.dead.values())-1000.0,30.0,'cooldown %.0fs outlasted the 30s budget'%(max(r.dead.values())-1000.0))

    def test_max_wait_still_gives_up_instead_of_sleeping(self):
        r,c=build(budget=600,max_wait=20)         # 600s cooldown vs a 20s wait cap
        with self.assertRaises(router.AllFailed) as e:r.chat([{'role':'user','content':'hi'}])
        self.assertIn('wait cap',str(e.exception))
        self.assertLessEqual(c.t-1000.0,1.0,'should give up at once, not sleep')

    def test_probes_leave_the_stage_its_time(self):
        """The incident shape: two 45s probes inside a 900s stage must not eat the stage."""
        c=Clock();stage_end=1000.0+900
        for _ in range(2):
            r,_c=build(budget=max(1.0,min(45.0,stage_end-c.t)),clock=c)
            try:r.chat([{'role':'user','content':'probe'}])
            except router.AllFailed:pass
        self.assertLessEqual(c.t-1000.0,91.0,'probes ate %ss of a 900s stage'%(c.t-1000.0))
        self.assertGreaterEqual(stage_end-c.t,800.0,'no time left for the look call')

if __name__=='__main__':unittest.main(verbosity=2)

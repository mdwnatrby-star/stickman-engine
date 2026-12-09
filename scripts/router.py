"""Provider router: every LLM call goes through Router.chat(messages).
- Ordered provider list from config/providers.json (plus env overrides GEMINI_TEXT_MODELS / NVIDIA_TEXT_MODELS for model ids).
- The whole message history is sent on every attempt, so switching provider loses no context.
- Failover on 429, 408, 5xx, timeouts, network errors, empty or non-JSON answers (when json_mode). 400/401/403/404 = misconfigured provider: long cooldown.
- Per-provider cooldown: Retry-After when sent, else exponential 5*2^n s (cap 300), reset on success.
- Logs which provider answered. Plain stdlib code, no dependency.
The caller keeps its own quality gates; the router only decides who answers."""
import json,os,re,time,random,urllib.request,urllib.error
HERE=os.path.dirname(os.path.abspath(__file__))
def _default_transport(url,body,headers,timeout):
    r=urllib.request.Request(url,body,headers)
    try:
        with urllib.request.urlopen(r,timeout=timeout) as f:return f.status,f.read().decode(),dict(f.headers)
    except urllib.error.HTTPError as e:
        try:t=e.read().decode('utf8','ignore')
        except Exception:t=''
        return e.code,t,dict(e.headers or {})
def _ts():return time.strftime('%Y-%m-%d %H:%M:%S')
def load_config(path=None):
    return json.load(open(path or os.path.join(HERE,'..','config','providers.json')))
class AllFailed(RuntimeError):pass
class Router:
    def __init__(self,cfg=None,env=None,transport=None,sleep=time.sleep,clock=time.time,log=None,budget=1200,timeout=None,seed=None):
        cfg=cfg or load_config();self.env=os.environ if env is None else env
        self.cd=cfg.get('cooldown',{});self.tr=transport or _default_transport;self.sleep=sleep;self.clock=clock
        self.log=log or (lambda m:print('%s router: %s'%(_ts(),m),flush=True));self.timeout=timeout or int(self.env.get('HTTP_TIMEOUT',120))
        self.deadline=clock()+float(self.env.get('TOPIC_BUDGET',budget));self.dead={};self.fails={};self.calls=[];self.rnd=random.Random(seed)
        ov={'gemini':self.env.get('GEMINI_TEXT_MODELS'),'nvidia':self.env.get('NVIDIA_TEXT_MODELS')}
        self.providers=[]
        for p in cfg['providers']:
            if not p.get('enabled',True):continue
            if p.get('critique_only') and len(cfg['providers'])>1:continue   # vision-critique models are used only when asked for by name (paint.py passes a one-provider config)
            if not self.env.get(p['key_env']):self.log('%s skipped, %s not set'%(p['name'],p['key_env']));continue
            self.providers.append(p)
        for fam,v in ov.items():   # an env override replaces that family's model ids, same order
            if v:
                tmpl=[p for p in self.providers if p['name'].startswith(fam+':')]
                if tmpl:
                    first=self.providers.index(tmpl[0]);self.providers=[p for p in self.providers if p not in tmpl]
                    self.providers[first:first]=[dict(tmpl[0],model=m,name=fam+':'+m) for m in v.split(',')]
        if not self.providers:raise AllFailed('no provider has a key set (%s)'%', '.join(sorted({p['key_env'] for p in cfg['providers'] if p.get('enabled',True)})))
    def _request(self,p,messages,json_mode):
        key=self.env[p['key_env']]
        if p['kind']=='gemini':
            contents=[{'role':'model' if m['role']=='assistant' else 'user','parts':[{'text':m['content']}]+([{'inline_data':{'mime_type':'image/png','data':m['image']}}] if m.get('image') else [])} for m in messages if m['role']!='system']   # optional base64 png on a message: only the gemini kind sends it
            body={'contents':contents}
            sysm=[m['content'] for m in messages if m['role']=='system']
            if sysm:body['systemInstruction']={'parts':[{'text':'\n'.join(sysm)}]}
            if json_mode:body['generationConfig']={'responseMimeType':'application/json'}
            url=p.get('url') or 'https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent'%p['model']
            return url,json.dumps(body).encode(),{'Content-Type':'application/json','x-goog-api-key':key}
        msgs=[({'role':m['role'],'content':[{'type':'text','text':m['content']},{'type':'image_url','image_url':{'url':'data:image/png;base64,'+m['image']}}]} if m.get('image') else m) for m in messages]   # openai-style vision: image as a data URI part
        body={'model':p['model'],'messages':msgs,'max_tokens':p.get('max_tokens',8192),'temperature':p.get('temperature',0.7)}
        return p['url'],json.dumps(body).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+key}
    @staticmethod
    def _text(p,raw):
        j=json.loads(raw)
        return j['candidates'][0]['content']['parts'][0]['text'] if p['kind']=='gemini' else j['choices'][0]['message']['content']
    def _fail(self,p,why,retry_after=None,auth=False):
        n=self.fails.get(p['name'],0);self.fails[p['name']]=n+1
        if retry_after is not None:d=float(retry_after)
        elif auth:d=self.cd.get('auth_s',900)
        else:d=min(self.cd.get('max_s',300),self.cd.get('base_s',5)*2**n)+self.rnd.random()*2
        self.dead[p['name']]=self.clock()+d;self.log('%s failed (%s), cooldown %.0fs'%(p['name'],why,d))
    def chat(self,messages,json_mode=True,validate=None):
        """messages: [{'role':'system'|'user'|'assistant','content':...}], the full conversation. Returns (text, provider_name).
        validate(text) may raise to reject an answer (counts as that provider failing); the next provider gets the same history."""
        last=''
        while self.clock()<self.deadline:
            now=self.clock();live=[p for p in self.providers if self.dead.get(p['name'],0)<=now]
            if not live:
                w=min(max(1,min(self.dead.values())-now),60,self.deadline-now)
                if w<=0:break   # hard cap: never wait past the budget
                self.log('all providers cooling down, waiting %ds'%w);self.sleep(max(w,1));continue
            p=live[0];t0=self.clock()
            try:url,body,hdr=self._request(p,messages,json_mode)
            except Exception as e:self._fail(p,'request build %s'%e,auth=True);continue
            try:status,raw,rh=self.tr(url,body,hdr,self.timeout)
            except (TimeoutError,OSError,urllib.error.URLError) as e:
                last='%s %s'%(p['name'],type(e).__name__);self._fail(p,type(e).__name__);continue
            if status!=200:
                ra=None
                for k,v in (rh or {}).items():
                    if k.lower()=='retry-after':
                        try:ra=max(0,int(float(v)))
                        except Exception:pass
                m=re.search(r'retry in (\d+(?:\.\d+)?) ?s',raw or '')
                if ra is None and m:ra=int(float(m.group(1)))+1
                last='%s HTTP %s %s'%(p['name'],status,re.sub(r'\s+',' ',(raw or '')[:220]))
                if len(self.providers)==1 and status in(400,404,422):raise AllFailed('request rejected: '+last)   # a single-provider caller gets the real error at once instead of waiting out the budget
                self._fail(p,'HTTP %s'%status,ra,auth=status in(400,401,403,404));continue
            try:
                text=self._text(p,raw)
                if not text or not text.strip():raise ValueError('empty answer')
                if json_mode and not re.search(r'\{.*\}',text,re.S):raise ValueError('no JSON in answer')
                if validate:validate(text)
            except Exception as e:
                last='%s bad answer: %s'%(p['name'],str(e)[:80]);self._fail(p,last);continue
            self.fails.pop(p['name'],None);self.calls.append(p['name'])
            self.log('%s answered in %.1fs (model %s, %d messages resent in full)'%(p['name'],self.clock()-t0,p['model'],len(messages)))
            return text,p['name']
        raise AllFailed('LLM unavailable after budget: '+last)

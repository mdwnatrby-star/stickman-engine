"""Provider health probe: one tiny call to every provider we hold a key for, straight at the provider's API with no router,
no cooldown state and no retries. It answers "is the provider down, or is our router failing to reach it".
Prints one line per provider: name, status, latency, a short answer/error excerpt, and a summary.
Keys come from the environment only; nothing is printed that could identify a key.
usage: python3 scripts/health_probe.py"""
import json,os,time,urllib.request,urllib.error
HERE=os.path.dirname(os.path.abspath(__file__))
ASK='Reply with {"ok":true} and nothing else.'
def call(p,timeout):
    key=os.environ.get(p['key_env'],'')
    if not key:return None,None,'no key: %s is not set'%p['key_env']
    if p['kind']=='gemini':
        url=p.get('url') or 'https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent'%p['model']
        body={'contents':[{'role':'user','parts':[{'text':ASK}]}],'generationConfig':{'responseMimeType':'application/json'}}
        hdr={'Content-Type':'application/json','x-goog-api-key':key}
    else:
        url=p['url'];body={'model':p['model'],'messages':[{'role':'user','content':ASK}],'max_tokens':int(os.environ.get('PROBE_MAX_TOKENS','512')),'temperature':0}
        hdr={'Content-Type':'application/json','Authorization':'Bearer '+key}
    try:
        r=urllib.request.Request(url,json.dumps(body).encode(),hdr)
        with urllib.request.urlopen(r,timeout=timeout) as f:return f.status,f.read().decode('utf8','ignore'),None
    except urllib.error.HTTPError as e:
        try:raw=e.read().decode('utf8','ignore')
        except Exception:raw=''
        return e.code,raw,None
    except Exception as e:return None,None,'%s: %s'%(type(e).__name__,str(e)[:160])
def main():
    cfg=json.load(open(os.path.join(HERE,'..','config','providers.json')))
    timeout=int(os.environ.get('PROBE_TIMEOUT','90'))
    print('provider health probe, one call each, timeout %ds'%timeout,flush=True)
    ok=0;total=0
    for p in cfg['providers']:
        if not p.get('enabled',True):print('%-36s skipped (disabled in config/providers.json)'%p['name'],flush=True);continue
        total+=1;t=time.time();status,raw,err=call(p,timeout);dt=time.time()-t
        if err:
            print('%-36s %-10s %5.1fs  %s'%(p['name'],'NO CALL',dt,err),flush=True);continue
        body=' '.join((raw or '').split())[:200]
        flag=''
        if 'RESOURCE_EXHAUSTED' in body or 'quota' in body.lower():flag=' [quota]'
        # what actually came back: finish reason and where the text sits. A reasoning model can answer with content:null.
        detail=''
        good=False
        try:
            j=json.loads(raw or '{}')
            if p['kind']=='gemini':
                txt=''.join(x.get('text','') for c in j.get('candidates',[]) for x in c.get('content',{}).get('parts',[]))
                good=bool(txt.strip())
                detail='finish=%s text_len=%d'%([c.get('finishReason') for c in j.get('candidates',[])],len(txt))
            else:
                ch=(j.get('choices') or [{}])[0];msg=ch.get('message') or {}
                txt=msg.get('content') or ''
                rsn=msg.get('reasoning_content') or msg.get('reasoning') or ''
                good=bool(str(txt).strip())
                detail='finish=%s content_len=%d reasoning_len=%d'%(ch.get('finish_reason'),len(str(txt)),len(str(rsn)))
        except Exception as e:detail='unparsed: %s'%type(e).__name__
        ok+=1 if good else 0
        print('%-36s %-10s %5.1fs  %-14s%s  %s  %s'%(p['name'],'HTTP %s'%status,dt,'ANSWERED' if good else 'no content',flag,detail,body[:110]),flush=True)
    print('summary: %d of %d enabled providers answered'%(ok,total),flush=True)
if __name__=='__main__':main()

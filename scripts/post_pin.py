"""Pin a blog post to a video: the post's text hash and the one sentence the video must carry.

The blog-fed videos quote the post's day-7 message word for word, so the post is the source of
truth. Two things must therefore fail loudly rather than drift:

  pin    record the post URL, the sha256 of its text and the exact sentences to quote
  check  re-fetch the post at build time; fail if the text hash moved (the post was edited)
         or if the quoted sentence is no longer in it. A video quoting a sentence the article
         no longer contains is a dead end for the viewer.
  link   fail if the description does not carry the post URL, or if that URL does not resolve.

Every failure names what it compared and prints both values, so a red build says which one moved.
Usage:
  python3 scripts/post_pin.py pin   --url URL --day7 "sentence" [--out post.json] [--post-file F]
  python3 scripts/post_pin.py check --pin post.json [--post-file F]
  python3 scripts/post_pin.py link  --publish publish.txt --url URL [--probe-file F]
"""
import argparse,hashlib,html,json,os,re,sys,urllib.request

def text_of(raw):
    """Readable text from an HTML page (or from already-plain text)."""
    if '<' not in raw:
        return raw
    raw=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',raw)
    raw=re.sub(r'(?s)<[^>]+>',' ',raw)
    return html.unescape(raw)

def norm(s):
    return re.sub(r'\s+',' ',s or '').strip()

def digest(s):
    return hashlib.sha256(norm(s).encode('utf8')).hexdigest()

def load(url=None,post_file=None,timeout=30):
    if post_file:
        return open(post_file,encoding='utf8').read()
    req=urllib.request.Request(url,headers={'User-Agent':'stickman-engine post pin'})
    with urllib.request.urlopen(req,timeout=timeout) as f:
        return f.read().decode('utf8','replace')

def die(msg):
    print('POST PIN FAILED: '+msg,flush=True)
    sys.exit(1)

def cmd_pin(a):
    raw=load(a.url,a.post_file); body=text_of(raw)
    wants=[norm(x) for x in (a.day7 or []) if norm(x)]
    for want in wants:
        if want not in norm(body):
            die('a sentence to quote is not in the post as fetched (%d chars), so nothing can be pinned to it: %s'%(len(norm(body)),want[:160]))
    out={'url':a.url,'sha256':digest(body),'chars':len(norm(body)),'day7':wants}
    json.dump(out,open(a.out,'w',encoding='utf8'),indent=1,ensure_ascii=False)
    print('pinned %s sha256=%s chars=%d -> %s'%(a.url,out['sha256'][:16],out['chars'],a.out),flush=True)

def cmd_check(a):
    pin=json.load(open(a.pin,encoding='utf8'))
    body=text_of(load(pin.get('url'),a.post_file)); got=digest(body)
    if got!=pin['sha256']:
        die('the post changed since the art was pinned, so the video would quote text the article no longer has.\n  pinned: %s\n  now:    %s\n  url:    %s\nRe-pin and rebuild.'%(pin['sha256'],got,pin.get('url')))
    quoted=pin.get('day7') or ([pin['day7']] if isinstance(pin.get('day7'),str) else [])
    for q in quoted:
        if q not in norm(body):
            die('a pinned sentence is no longer verbatim in the post, even though the text hash matches (whitespace-normalised): %s'%q[:160])
    print('post pin ok: sha256=%s, %d quoted sentence(s) still verbatim'%(got[:16],len(quoted)),flush=True)

def cmd_link(a):
    if not os.path.exists(a.publish):die('no %s to check'%a.publish)
    txt=open(a.publish,encoding='utf8').read()
    if a.url not in txt:
        die('the description does not carry the post link %s, so the video lands nowhere'%a.url)
    frag=a.url.split('#',1)[1] if '#' in a.url else ''
    if frag:
        # Blogspot gives these headings no id, so a # link lands at the top of a long post and the
        # viewer never sees the step the video handed them to. The anchor has to exist in the page.
        page=text_of(load(a.url.split('#',1)[0],a.post_file))
        raw=load(a.url.split('#',1)[0],a.post_file)
        if not re.search(r'id=["\']%s["\']'%re.escape(frag),raw) and not re.search(r'name=["\']%s["\']'%re.escape(frag),raw):
            die('the post link names the anchor #%s but the page has no element with that id, so the link would drop the viewer at the top of the post'%frag)
    if a.probe_file:
        code=int(open(a.probe_file).read().strip() or 0)
    else:
        req=urllib.request.Request(a.url,method='GET',headers={'User-Agent':'stickman-engine post pin'})
        try:
            with urllib.request.urlopen(req,timeout=30) as f:code=f.status
        except Exception as e:code=getattr(e,'code',0) or 0
    if code!=200:die('the post link %s does not resolve (HTTP %s)'%(a.url,code))
    print('description link ok: %s resolves (200) and is in the description'%a.url,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    a1=sub.add_parser('pin');a1.add_argument('--url',required=True);a1.add_argument('--day7',action='append',default=[]);a1.add_argument('--out',default='post.json');a1.add_argument('--post-file');a1.set_defaults(fn=cmd_pin)
    a2=sub.add_parser('check');a2.add_argument('--pin',default='post.json');a2.add_argument('--post-file');a2.set_defaults(fn=cmd_check)
    a3=sub.add_parser('link');a3.add_argument('--publish',default='publish.txt');a3.add_argument('--url',required=True);a3.add_argument('--probe-file');a3.add_argument('--post-file');a3.set_defaults(fn=cmd_link)
    args=p.parse_args();args.fn(args)

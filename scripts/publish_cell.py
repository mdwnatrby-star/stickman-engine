"""Publish cell (creative agent): playlist and tags for one video, written by a model from the approved script. Output: <approvals dir>/publish.json.
usage: python3 scripts/publish_cell.py <video dir> <approvals dir>
The factory only copies publish.json into publish.txt. If no model answers, publish.json says so and nothing is guessed."""
import sys,os,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
d,A=sys.argv[1:3]
L=json.load(open(d+'/lines.json'));m=json.load(open(d+'/meta.json'))
PL=['History Short','How It Works','Wild Facts','Brains and Habits']
P=("You write the upload metadata for a 60 to 80 second English explainer short.\nTITLE: %s\nSCRIPT:\n%s\nReturn ONLY JSON: {\"playlist\": one of %s, \"tags\": exactly 10 short lowercase search tags that describe this video's subject (no hashtags symbol, no tag that is not about the script), \"title_ok\": true or false (does the title honestly match what the script says), \"title_fix\": \"a better honest title, or empty\"}")%(m.get('display') or m.get('title'),'\n'.join(L),json.dumps(PL))
out={'ok':False}
try:
    import router;R=router.Router(budget=300)
    def v(t):
        j=json.loads(re.search(r'\{.*\}',t,re.S).group(0));assert j['playlist'] in PL and len(j['tags'])==10
    text,who=R.chat([{'role':'user','content':P}],json_mode=True,validate=v)
    j=json.loads(re.search(r'\{.*\}',text,re.S).group(0));out={'ok':True,'playlist':j['playlist'],'tags':[str(t).lower().lstrip('#') for t in j['tags']],'title_ok':bool(j.get('title_ok')),'title_fix':str(j.get('title_fix',''))[:100],'model':who}
except Exception as e:out={'ok':False,'why':repr(e)[:160]}
json.dump(out,open(A+'/publish.json','w'),indent=1);print('PUBLISH CELL',json.dumps(out)[:300])

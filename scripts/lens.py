"""Single source of the duration window and word target. Profile comes from env LEN_PROFILE (default in config/lengths.json)."""
import json,os
_c=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','config','lengths.json')))
NAME=os.environ.get('LEN_PROFILE') or _c['default']
P=_c['profiles'][NAME]
MIN,MAX,WORDS=P['min'],P['max'],int(os.environ.get('TARGET_WORDS') or P['words'])
ALL_MIN=min(p['min'] for p in _c['profiles'].values())
SECS=(MIN+MAX)//2
SCENES=tuple(P.get('scenes',[9,12]))

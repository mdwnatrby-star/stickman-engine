"""Regression pairs for the claim gate: a reversed claim must be rejected, the corrected one accepted. Run: python3 scripts/test_claims.py"""
import sys,os;sys.path.insert(0,os.path.dirname(__file__));import claims
SRC=("In 1978, Willis and Oniki suggested that the relationship between the ant followers and the army ants was mutualistic, with the ants benefiting by having the birds chase prey back down towards them. "
"However, experiments where ant followers were excluded have shown that the foraging success of the army ants was 30% lower when the birds were present, suggesting that the birds' relationship was in fact parasitic.")
REJECT=["Experiments where the birds were kept away showed the ants' foraging success was 30% lower.",
"Without the birds, the army ants had 30% less foraging success.",
"The birds help the army ants catch more prey.",
"Ant followers benefit the army ants by chasing prey back towards them."]
ACCEPT=["Experiments excluding the birds found the ants' foraging success was 30% lower when the birds were present.",
"In 1978, Willis and Oniki suggested the birds helped the ants by chasing prey back towards them.",
"The ants had been thought to benefit from the birds."]
bad=0
for s_ in REJECT:
    n,b=claims.check([s_],SRC)
    if not b:print('FAIL (should reject):',s_);bad+=1
for s_ in ACCEPT:
    n,b=claims.check([s_],SRC)
    if b:print('FAIL (should accept):',s_,[x['status'] for x in b]);bad+=1
RS="Phase I is a prolonged period of quiescence (4060% of total time). The cycle occurs every 90230 minutes between meals."   # the text extract drops the en dash in ranges
for sen,should in(("Phase I is a prolonged period of quiescence taking forty to sixty percent of total time.",True),("Phase I is a prolonged period of quiescence taking seventy percent of total time.",False)):
    n,b=claims.check([sen],RS)
    if bool(b)==should:print('FAIL (range token):',sen);bad+=1
RS2="Phase III A few minutes of peak electrical and mechanical activity."   # Roman numeral in the source, number word in the script
for sen,should in(("Phase three has a few minutes of peak electrical and mechanical activity.",True),("Phase four has a few minutes of peak electrical and mechanical activity.",False)):
    n,b=claims.check([sen],RS2)
    if bool(b)==should:print('FAIL (roman numeral):',sen);bad+=1
print('claim gate regression:','FAILED %d'%bad if bad else 'ok');sys.exit(1 if bad else 0)

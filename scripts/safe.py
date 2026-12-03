"""Advertiser-friendliness steering, plain code, zero LLM tokens. Used silently by the topic engine (skip the topic) and by gen.py (regenerate the wording).
It never shows a warning or refusal to the person running the tool: a flagged topic is simply not picked, a flagged script is simply rewritten.
HARD terms alone rule a topic out. SOFT terms rule it out when 2 or more different ones appear in the title or the article summary."""
import re
HARD=['genocide','massacre','holocaust','war crime','terroris','assassinat','lynch','rape','suicide','slavery','enslave','ethnic cleansing','nazi','concentration camp','death toll','torture','murder','mass shooting','hostage','sexual','pedophil','child abuse','self-harm','overdose']
SOFT=['islam','muslim','christian','jewish','judaism','catholic','protestant','hindu','buddhis','sikh','mosque','church','religio','jihad','antisemit','racis','ethnic','caste','apartheid','election','political','politician','president','prime minister','parliament','senator','referendum','communis','fascis','regime','dictator','invasion','war','battle','army','military','killed','killing','executed','massacred','bomb','shooting','coup','riot','protest','crime','prison','drug','cocaine','heroin','cannabis','gambling','weapon','gun','famine','epidemic','disease','cancer','death','died','dead']
def _find(words,s):
    s=s.lower();return {w for w in words if re.search(r'\b'+re.escape(w),s)}
def risky(title,text=''):
    """True when a topic looks advertiser-unfriendly (limited-ads risk)."""
    t=title+' . '+text
    if _find(HARD,t):return True
    return len(_find(SOFT,t))>=2 or bool(_find(SOFT,title))
def risky_script(lines):
    return sorted(_find(HARD,' '.join(lines)))

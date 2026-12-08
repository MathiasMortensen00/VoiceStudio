# Tidsmapping v1-VO -> nuværende VO: manuskriptord parres med difflib (tåler ændret tekst), ankre interpoleres
import json,re,difflib,numpy as np
B='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02/build'
_o=[w for w in json.load(open(B+'/align_v1.json'))['words'] if not w['head']]
_n=[w for w in json.load(open(B+'/align.json'))['words'] if not w['head']]
_k=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
_sm=difflib.SequenceMatcher(None,[_k(w['w']) for w in _o],[_k(w['w']) for w in _n],autojunk=False)
_x=[0.0];_y=[0.0]
for a,b,n in _sm.get_matching_blocks():
    for k in range(n):
        p,q=_o[a+k]['s'],_n[b+k]['s']
        if p>_x[-1]+0.05 and q>_y[-1]+0.02: _x.append(p); _y.append(q)
_x=np.array(_x);_y=np.array(_y)
def W(t):
    if t>=_x[-1]: return float(_y[-1]+(t-_x[-1]))
    return float(np.interp(t,_x,_y))

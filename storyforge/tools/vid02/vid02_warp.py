# Tidsmapping v1-VO -> nuværende VO via manuskriptets ord (samme ordindeks i align_v1.json og align.json)
import json,numpy as np
B='/tmp/claude-0/-home-user-VoiceStudio/4172e61d-a76f-5fb8-8415-162b3012cd4d/scratchpad/vid02/build'
_o=json.load(open(B+'/align_v1.json'))['words']; _n=json.load(open(B+'/align.json'))['words']
assert len(_o)==len(_n)
_x=[0.0];_y=[0.0]
for a,b in zip(_o,_n):
    if a['s']>_x[-1]+0.05 and b['s']>_y[-1]+0.02: _x.append(a['s']); _y.append(b['s'])
_x=np.array(_x);_y=np.array(_y)
def W(t):
    if t>=_x[-1]: return float(_y[-1]+(t-_x[-1]))
    return float(np.interp(t,_x,_y))

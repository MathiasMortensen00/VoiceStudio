# Kapitelkort der vises MENS overskriften læses op (ingen pause), med glidende overgange
import json, pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
tl = pd.read_csv('timeline_ai.csv')
W = json.load(open('../audio_ai/transcript_fixed.json'))['words']
CH = [(4,'THE LAST PLANE',''),(8,'THE STATION','THIRTEEN PEOPLE'),(14,'DAY 35','FOURTEEN PAIRS OF BOOTS'),(20,'DAY 48','MINUS SIXTY'),
      (23,'DAY 55','WHITEOUT'),(31,'DAY 71','FIRE'),(36,'DAY 104','THE DOCTOR'),(41,'DAY 126','MIDWINTER'),(47,'DAY 140','WATER'),
      (51,'DAY 150','THE THIRD QUARTER'),(56,'DAY 163','WET BOOTS'),(60,'DAY 188','THE FOURTEENTH BUNK'),(65,'DAY 200','HEADCOUNT'),
      (68,'DAY 219','THE COOK'),(75,'DAY 240','THE FIRST PLANE')]
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def card(img_path, a, b, out):
    im = Image.open(img_path).convert('RGB').resize((1920, 1080))
    im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(18))).enhance(0.35)
    d = ImageDraw.Draw(im)
    d.text((960, 470 if b else 540), a, font=ImageFont.truetype(F, 170), anchor='mm', fill=(255, 214, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    if b:
        d.line([(760, 560), (1160, 560)], fill=(255, 214, 0), width=5)
        d.text((960, 650), b, font=ImageFont.truetype(F, 80), anchor='mm', fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    im.save(out)
def heading(idx, t, a):
    """Find hvornår overskriften siges: 'Day N' (op til 25 s før stikordet) ellers stikordet selv."""
    if a.startswith('DAY'):
        num = a.split()[1]
        cand = [k for k, w in enumerate(W) if t - 25 <= w['s'] <= t + 0.3 and w['w'].lower().startswith('day')
                and k + 1 < len(W) and W[k + 1]['w'].strip('.,').startswith(num)]
        if cand:
            k = cand[-1]; s = W[k]['s'] - (0.35 if k and W[k-1]['w'].lower() == 'by' else 0.1)
            return s, W[k + 1]['e'] + 0.5
    nxt = [w for w in W if w['s'] >= t - 0.05][:3]
    return t, (nxt[1]['e'] if len(nxt) > 1 else t + 1.2) + 0.4
rows = tl.to_dict('records'); cards = []
for n, (s, a, b) in enumerate(CH, 1):
    i = next(k for k, r in enumerate(rows) if r['billede'] == s)
    h, he = heading(i, rows[i]['start'], a)
    ce = min(max(he, h + 1.6), h + 3.0)
    f = f'VID01_CARD_{n:02d}.png'; card(f"final/{rows[i]['fil']}", a, b, f'final/{f}')
    cards.append(dict(klip=0, billede=-n, fil=f, start=h, slut=ce, tekst=f'[{a} {b}]', next=rows[i]['fil']))
    print(f'{a:8s} kort {h:7.2f}-{ce:7.2f} ({ce-h:.1f}s)  stikord {rows[i]["start"]:.2f}')
# sæt kortene ind: alt der overlapper kortet klippes til
out = []
for r in rows:
    segs = [(r['start'], r['slut'])]
    for c in cards:
        new = []
        for a0, b0 in segs:
            if b0 <= c['start'] or a0 >= c['slut']: new.append((a0, b0)); continue
            if a0 < c['start']: new.append((a0, c['start']))
            if b0 > c['slut']: new.append((c['slut'], b0))
        segs = new
    for a0, b0 in segs:
        if b0 - a0 > 0.15: out.append(dict(r, start=a0, slut=b0))
# efter kortet kommer kapitlets første billede med det samme (frem til det oprindelige stikord droppes andre billeder)
for c, (sh, a, b) in zip(cards, CH):
    i = next(k for k, r in enumerate(rows) if r['billede'] == sh)
    cue = rows[i]['start']
    out = [o for o in out if not (o['start'] >= c['slut'] - 0.01 and o['start'] < cue - 0.01)]
    for o in out:
        if o['billede'] == sh and abs(o['start'] - cue) < 0.01: o['start'] = c['slut']
out += cards
nt = pd.DataFrame(out).sort_values('start').reset_index(drop=True)
for j in range(len(nt) - 1): nt.loc[j, 'slut'] = nt.loc[j + 1, 'start']
nt.to_csv('timeline_ai_v2.csv', index=False)
# undertekster skjules mens et kort vises
Wc = [w for w in W if not any(c['start'] - 0.05 <= w['s'] and w['e'] <= c['slut'] + 0.3 for c in cards)]
json.dump(dict(words=Wc), open('../audio_ai/transcript_fixed_v2.json', 'w'))
ch = [(0, 'Cold open: thirteen of us')] + [(c['start'], (CH[k][1].title() + (': ' + CH[k][2].capitalize() if CH[k][2] else ''))) for k, c in enumerate(cards)]
open('chapters_ai_v2.txt', 'w').write('\n'.join(f"{int(t//60)}:{int(t%60):02d} {n}" for t, n in ch))
print(open('chapters_ai_v2.txt').read())

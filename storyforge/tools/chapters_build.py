import json, subprocess, pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
GAP = 2.4
A = '../audio_ai'
tl = pd.read_csv('timeline_ai.csv')
W = json.load(open(A + '/transcript_fixed.json'))['words']
CH = [(4,'THE LAST PLANE',''),(8,'THE STATION','THREE RULES'),(14,'DAY 35','FOURTEEN PAIRS OF BOOTS'),(20,'DAY 48','MINUS SIXTY'),
      (23,'DAY 55','WHITEOUT'),(31,'DAY 71','FIRE'),(36,'DAY 104','THE DOCTOR'),(41,'DAY 126','MIDWINTER'),(47,'DAY 140','WATER'),
      (51,'DAY 150','THE THIRD QUARTER'),(56,'DAY 163','WET BOOTS'),(60,'DAY 188','THE FOURTEENTH BUNK'),(65,'DAY 200','HEADCOUNT'),
      (68,'DAY 219','THE COOK'),(75,'DAY 240','THE FIRST PLANE')]
first = lambda s: int(tl.index[tl.billede == s][0])
cuts = [(first(s), float(tl.loc[first(s), 'start']), a, b) for s, a, b in CH]
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def card(img_path, a, b, out):
    im = Image.open(img_path).convert('RGB').resize((1920, 1080))
    im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(18))).enhance(0.35)
    d = ImageDraw.Draw(im)
    d.text((960, 470 if b else 540), a, font=ImageFont.truetype(F, 170), anchor='mm', fill=(255, 214, 0), stroke_width=10, stroke_fill=(0, 0, 0))
    if b: d.text((960, 650), b, font=ImageFont.truetype(F, 80), anchor='mm', fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    d.line([(760, 560), (1160, 560)], fill=(255, 214, 0), width=5) if b else None
    im.save(out)
# ny timeline med kort
rows = []; k = 0; ci = {c[0]: c for c in cuts}
for i, r in tl.iterrows():
    if i in ci:
        k += 1; _, t, a, b = ci[i]
        f = f'VID01_CARD_{k:02d}.png'; card(f'final/{r.fil}', a, b, f'final/{f}')
        rows.append(dict(klip=0, billede=-k, fil=f, start=t + (k - 1) * GAP, slut=t + k * GAP, tekst=f'[{a} {b}]'))
    rows.append(dict(klip=r.klip, billede=r.billede, fil=r.fil, start=r.start + k * GAP, slut=r.slut + k * GAP, tekst=r.tekst))
for j in range(len(rows) - 1): rows[j]['slut'] = rows[j + 1]['start']
nt = pd.DataFrame(rows); nt.to_csv('timeline_ai_ch.csv', index=False)
# ord flyttes
ts = [c[1] for c in cuts]
for w in W:
    n = sum(1 for t in ts if w['s'] >= t); w['s'] += n * GAP; w['e'] += n * GAP
json.dump(dict(words=W), open(A + '/transcript_fixed_ch.json', 'w'))
# lyd: indsæt stilhed ved hvert kapitel
pts = [0] + ts
parts = []; filt = []
for i in range(len(pts)):
    s = pts[i]; e = pts[i + 1] if i + 1 < len(pts) else None
    trim = f"atrim=start={s}" + (f":end={e}" if e else "")
    filt.append(f"[0:a]{trim},asetpts=PTS-STARTPTS,aresample=48000" + (f",apad=pad_dur={GAP}" if e else "") + f"[s{i}]")
filt.append("".join(f"[s{i}]" for i in range(len(pts))) + f"concat=n={len(pts)}:v=0:a=1[out]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/ai.mp3', '-filter_complex', ";".join(filt), '-map', '[out]', A + '/ai_ch.wav'], check=True)
ch_list = [(0, 'Cold open: thirteen of us')] + [(c[1] + i * GAP, (c[2].title() + (': ' + c[3].capitalize() if c[3] else ''))) for i, c in enumerate(cuts)]
open('chapters_ai_ch.txt', 'w').write("\n".join(f"{int(t//60)}:{int(t%60):02d} {n}" for t, n in ch_list))
print(open('chapters_ai_ch.txt').read())

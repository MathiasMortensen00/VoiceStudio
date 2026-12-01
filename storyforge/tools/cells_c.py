from cells_b import CELLS, md, code

md(r'''
## 12. Hvornår siger du hvad? (synk)
Hvert billede har et stikord fra manuskriptet (`say` i celle 5). Notebooken finder stikordet ordret i din indtaling og skifter billede lige før. Har du sagt det lidt anderledes, placeres billedet efter betydning i stedet (flersproget sprogmodel), og rækkefølgen holdes altid.

**Står der "ikke fundet" ved et klip**, så skriv de ord, du faktisk sagde, i `CUES` med klip-nummeret. Resultatet gemmes som `timeline.csv` i Drive, hvor du også kan rette tider eller vælge en anden variant i hånden og så sætte `USE_EDITED_TIMELINE = True`.
''')
code(r'''
CUES = {
    # Stikordene fra manuskriptet står allerede i celle 5. Her kan du overstyre et klip,
    # hvis du har sagt det anderledes i optagelsen. Nøglen er klip-nummeret i tabellen:
    # 57: "one pair was wet",
}
PICK = {}          # vælg variant pr. billede, fx {25: 2, 33: 2}. Standard er v1
USE_EDITED_TIMELINE = False
TIMELINE = f"{ROOT}/timeline.csv"

import re, unicodedata

NUMS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
def norm(t):
    t = re.sub(r"[^\wæøå ]", "", unicodedata.normalize("NFC", t.lower().replace("-", " ")))
    return " ".join(NUMS[int(w)] if w.isdigit() and int(w) <= 20 else w for w in t.split())   # Whisper skriver tit 13 i stedet for thirteen

def make_units(words, max_words=7, gap=0.55, breaks=()):
    """Del ordene op i korte stykker: ved punktum/komma, pauser, maks. antal ord og altid lige før et stikord."""
    units, cur = [], []
    for i, w in enumerate(words):
        if i in breaks and cur:
            units.append(cur); cur = []
        cur.append(i)
        nxt_gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        if len(cur) >= max_words or w["w"][-1:] in ".!?,;:" or nxt_gap > gap:
            units.append(cur); cur = []
    if cur: units.append(cur)
    return units

def find_cue(words, phrase, after=0, window=320):
    """Find stikordet ordret i indtalingen, men kun i de næste ~2 minutter efter det forrige stikord."""
    target = norm(phrase).split()
    toks = " ".join(norm(w["w"]) for w in words).split()
    owner = [i for i, w in enumerate(words) for _ in norm(w["w"]).split()]   # token -> ord-indeks
    start = next((k for k, o in enumerate(owner) if o >= after), len(owner))
    for i in range(start, min(len(toks) - len(target) + 1, start + window)):
        if all(toks[i + k][:5] == t[:5] if len(t) >= 5 else toks[i + k] == t for k, t in enumerate(target)):
            return owner[i]
    return None

def align(sim, anchors, prior=0.8):
    """Monoton tildeling: hvert stykke tale -> et klip, i rækkefølge, alle klip mindst ét stykke.
    anchors = {unit_idx: seq_idx} tvinger klippet til at starte netop dér."""
    n, m = sim.shape
    pos = np.abs(np.arange(n)[:, None] / max(n - 1, 1) - (np.arange(m)[None, :] + 0.5) / m)
    score = sim - prior * pos
    allowed = np.ones((n, m), bool)
    for u, j in anchors.items():
        allowed[:u, j:] = False; allowed[u:, :j] = False
    NEG = -1e9
    dp = np.full((n, m), NEG); bp = np.zeros((n, m), np.int8)
    dp[0, 0] = score[0, 0] if allowed[0, 0] else NEG
    for i in range(1, n):
        stay = dp[i - 1]
        move = np.concatenate([[NEG], dp[i - 1, :-1]])
        best = np.where(move > stay, move, stay); bp[i] = move > stay
        dp[i] = np.where(allowed[i], best + score[i], NEG)
    assert dp[-1, -1] > NEG / 2, "Kan ikke opfylde CUES i den rækkefølge - tjek dem"
    starts = [0] * m; j = m - 1
    for i in range(n - 1, 0, -1):
        if bp[i, j]:
            starts[j] = i; j -= 1
    return starts

def shot_text(s):
    sh = SHOTS[s]
    return f"{sh['say']}. {sh['bg']}. " + " ".join(f"{n.lower()} {p}" for n, p, *_ in sh["chars"])

def keyword_bonus(units_txt, seq):
    B = np.zeros((len(units_txt), len(seq)))
    for j, s in enumerate(seq):
        keys = {k[:5] for k in norm(SHOTS[s]["say"]).split() if len(k) >= 4}
        for i, t in enumerate(units_txt):
            toks = {w[:5] for w in t.split()}
            B[i, j] = 0.22 * len(keys & toks)
    return B
''')
code(r'''
import pandas as pd

def build_timeline():
    # 1) find stikordene i rækkefølge
    cue_word, missed, after = {}, [], 0
    for seq_i, (s, cue) in enumerate(SCRIPT):
        cue = CUES.get(seq_i + 1, cue)            # CUES er pr. klip-nummer og overstyrer manuskriptet
        if not cue:
            continue
        w = find_cue(WORDS, cue, after)
        if w is None:
            missed.append((seq_i + 1, s, cue)); continue
        cue_word[seq_i] = w; after = w + 1
    if missed:
        print(f"{len(missed)} stikord blev ikke fundet ordret (de placeres efter betydning i stedet):")
        for k, s, cue in missed: print(f"  klip {k} (billede {s}): '{cue}'")
    print(f"{len(cue_word)} af {len(SCRIPT)} klip låst til et stikord")
    # 2) del talen op, altid med et skift lige før hvert stikord
    units = make_units(WORDS, breaks=set(cue_word.values()))
    if len(units) < len(SEQUENCE):                         # meget kort indtaling: ét ord pr. stykke
        units = [[i] for i in range(len(WORDS))]
    unit_of = {i: k for k, u in enumerate(units) for i in u}
    anchors = {unit_of[w]: j for j, w in cue_word.items()}
    txt = [norm(" ".join(WORDS[i]["w"] for i in u)) for u in units]
    from sentence_transformers import SentenceTransformer
    st = SentenceTransformer("sentence-transformers/paraphrase-multilingual-mpnet-base-v2", device="cuda")
    E = st.encode(txt, normalize_embeddings=True)
    E = E + 0.5 * (np.roll(E, 1, 0) + np.roll(E, -1, 0))   # lidt kontekst fra nabosætningerne
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    S = st.encode([shot_text(s) for s in SEQUENCE], normalize_embeddings=True)
    sim = E @ S.T
    sim = (sim - sim.mean(1, keepdims=True)) / (sim.std(1, keepdims=True) + 1e-6) * 0.15
    sim += keyword_bonus(txt, SEQUENCE)
    starts = align(sim, anchors)
    end_audio = WORDS[-1]["e"] + 0.8
    rows = []
    for j, s in enumerate(SEQUENCE):
        u0 = starts[j]; u1 = starts[j + 1] if j + 1 < len(SEQUENCE) else len(units)
        t0 = 0.0 if j == 0 else WORDS[units[u0][0]]["s"] - 0.12          # skift lige før ordet
        said = " ".join(WORDS[i]["w"] for u in units[u0:u1] for i in u)
        rows.append(dict(klip=j + 1, billede=s, fil=f"VID01_S{s:02d}_v{PICK.get(s, 1)}.png", start=round(max(t0, 0), 2), tekst=said))
    for j in range(len(rows)):
        rows[j]["slut"] = rows[j + 1]["start"] if j + 1 < len(rows) else round(end_audio, 2)
    return pd.DataFrame(rows)[["klip", "billede", "fil", "start", "slut", "tekst"]]

if USE_EDITED_TIMELINE and os.path.exists(TIMELINE):
    tl = pd.read_csv(TIMELINE); print("Bruger din rettede timeline.csv")
else:
    tl = build_timeline(); tl.to_csv(TIMELINE, index=False)
pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_rows", 200)
display(tl)
''')

md(r'''
## 13. Klip videoen sammen
Hvert billede vises præcis så længe, du taler om det, med langsom kamerabevægelse, hurtigt zoom-ind på de dramatiske øjeblikke (`PUNCH`), svag whoosh ved skift, din stemme som lyd og store undertekster ord for ord med nøgleord i gult. Resultat: `Storyforge/VID01/VID01_v3_final.mp4`.
''')
code(r'''
import subprocess, shutil, matplotlib

CAPTIONS = True         # store undertekster, 1-3 ord ad gangen, nøgleord i gult
WHOOSH = True           # svag lyd ved billedskift
MAX_SHOT = 6.0          # længste tid ét billede står uden ny vinkel (sek.)
FPS = 30
TMP = "/content/render"; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")   # DejaVu Sans Bold følger med

MOVES = ["in", "right", "out", "left"]
PUNCH = {1, 23, 25, 27, 28, 32, 44, 56, 62, 63, 75}    # dramatiske øjeblikke: hurtigt zoom ind
def kenburns(i, frames, shot=None):
    if shot in PUNCH:
        return f"z='1.0+0.22*(1-pow(1-min(on/{min(frames, 18)},1),3))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    z_in  = f"1.0+0.10*on/{frames}"; z_out = f"1.10-0.10*on/{frames}"
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    m = MOVES[i % 4]
    if m == "in":    return f"z='{z_in}':x='{cx}':y='{cy}'"
    if m == "out":   return f"z='{z_out}':x='{cx}':y='{cy}'"
    if m == "right": return f"z='1.08':x='(iw-iw/zoom)*on/{frames}':y='{cy}'"
    return f"z='1.08':x='(iw-iw/zoom)*(1-on/{frames})':y='{cy}'"

def render_clip(i, img, dur, out, shot=None):
    frames = max(1, round(dur * FPS))
    vf = (f"scale={OUT_W*2}:{OUT_H*2}:flags=lanczos,zoompan={kenburns(i, frames, shot)}:d={frames}:s={OUT_W}x{OUT_H}:fps={FPS},"
          f"format=yuv420p")
    if CINEMA_BARS and FORMAT == "16:9":
        bar = int((OUT_H - OUT_W / 2.39) / 2)
        vf += f",drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", img, "-vf", vf, "-frames:v", str(frames),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", str(FPS), out], check=True)

def ass_time(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def write_ass(words, path):
    size = int(OUT_H * (0.075 if FORMAT == "16:9" else 0.06))
    margin = int(OUT_H * (0.17 if FORMAT == "16:9" else 0.28))
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {OUT_W}\nPlayResY: {OUT_H}\nWrapStyle: 2\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,{max(4, size//12)},2,2,40,40,{margin},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    groups, cur = [], []
    for k, w in enumerate(words):
        cur.append(w)
        gap = words[k + 1]["s"] - w["e"] if k + 1 < len(words) else 9
        if len(cur) >= 3 or len(" ".join(x["w"] for x in cur)) > 16 or w["w"][-1:] in ".!?,;:" or gap > 0.35:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    lines = []
    for g_i, g in enumerate(groups):
        start = g[0]["s"]; end = min(g[-1]["e"] + 0.25, groups[g_i + 1][0]["s"] if g_i + 1 < len(groups) else 1e9)
        text = " ".join((f"{{\\c&H00D7FF&}}{x['w']}{{\\c&HFFFFFF&}}" if norm(x["w"])[:5] in HILITE else x["w"]) for x in g).strip(" ,;:")
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Cap,,0,0,0,,{{\\fad(40,40)\\t(0,90,\\fscx112\\fscy112)\\t(90,180,\\fscx100\\fscy100)}}{text}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")

# Nøgleordene i HILITE_WORDS (celle 3) lyser gult i underteksterne (fanger øjet, øger fastholdelse)
HILITE = {norm(w)[:5] for w in HILITE_WORDS}

def sfx_track(tl, dur, path, sr=48000):
    """Svag 'whoosh' ved hvert billedskift (lavet af filtreret støj, ingen licens nødvendig)."""
    import wave
    out = np.zeros(int(sr * dur), np.float32); n = int(sr * 0.35); rng = np.random.default_rng(1)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    for t in tl["start"].tolist()[1:]:
        noise = np.convolve(rng.normal(0, 1, n + 64), np.ones(64) / 64, "valid")[:n]
        i = int(max(t - 0.18, 0) * sr); seg = (noise * env * 0.05)[: len(out) - i]
        out[i:i + len(seg)] += seg
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())

def render_video(tl, final):
    parts = []
    move = 0
    for i, r in tl.reset_index(drop=True).iterrows():
        shot = int(r["billede"])
        img = os.path.join(OUT, r["fil"])
        variants = sorted(glob.glob(os.path.join(OUT, f"VID01_S{shot:02d}_v*.png")))
        if not os.path.exists(img):
            assert variants, f"Mangler billede {r['fil']} - lav det i Del A først"
            img = variants[0]
        dur = float(r["slut"]) - float(r["start"])
        n = max(1, int(np.ceil(dur / MAX_SHOT)))           # lange klip deles op: ny vinkel/variant hvert ~MAX_SHOT sek.
        for k in range(n):
            pic = img if k == 0 or len(variants) < 2 else variants[(variants.index(img) + k) % len(variants)] if img in variants else img
            out = f"{TMP}/c{i:03d}_{k}.mp4"
            render_clip(move, pic, dur / n, out, shot if k == 0 else None); parts.append(out); move += 1
        if i % 10 == 0: print(f"klip {i+1}/{len(tl)}")
    open(f"{TMP}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/video.mp4"], check=True)
    vf = []
    if CAPTIONS:
        write_ass(WORDS, f"{TMP}/caps.ass"); vf = ["-vf", f"subtitles={TMP}/caps.ass:fontsdir={FONT_DIR}"]
    sfx_track(tl, float(tl["slut"].iloc[-1]) + 1, f"{TMP}/sfx.wav")
    mix = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[v];[2:a]aformat=channel_layouts=stereo,volume=%s[s];[v][s]amix=inputs=2:duration=first:normalize=0[a]" % (1 if WHOOSH else 0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/video.mp4", "-i", VOICE, "-i", f"{TMP}/sfx.wav", *vf,
                    "-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)

FINAL = f"{ROOT}/VID01_v3_final.mp4"
render_video(tl, FINAL)
print("Færdig:", FINAL)
''')

md(r'''
## 14. Kapitler til YouTube-beskrivelsen
Kapitler ud fra hvornår akt 2 og 3 starter i din indtaling. Kopiér dem ind i beskrivelsen (titel, beskrivelse og tags står i `VID01_metadata.md`).
''')
code(r'''
def ts(t): return f"{int(t//60)}:{int(t%60):02d}"
first = lambda shot: float(tl.loc[tl["billede"] == shot, "start"].iloc[0])
chapters = [(0, "Cold open"), (first(4), "The last plane"), (first(8), "The station"), (first(14), "Day 35: The boots"),
            (first(20), "Day 48: The cold"), (first(23), "Day 55: Whiteout"), (first(31), "Day 71: Fire"),
            (first(36), "Day 104: The doctor"), (first(41), "Day 126: Midwinter"), (first(47), "Day 140: Water"),
            (first(51), "Day 150: The third quarter"), (first(56), "Day 163: Wet boots"), (first(60), "Day 188: The fourteenth bunk"),
            (first(65), "Day 200: Headcount"), (first(68), "Day 219: The cook"), (first(75), "Day 240: The first plane")]
txt = "\\n".join(f"{ts(t)} {name}" for t, name in chapters)
open(f"{ROOT}/chapters.txt", "w").write(txt); print(txt)
''')

md(r'''
## 15. Se et udsnit
Viser de første 60 sekunder direkte her. Hele filmen ligger i Drive.
''')
code(r'''
from IPython.display import Video
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", FINAL, "-t", "60", "-vf", "scale=960:-2", "-c:v", "libx264", "-crf", "26", "-c:a", "aac", "/content/preview.mp4"], check=True)
Video("/content/preview.mp4", embed=True, width=720)
''')

md(r'''
## Tips hvis noget går galt
- **FLUX-fejl "GatedRepoError"/"401"**: følg 3b. Celle 6 skifter selv til SDXL.
- **"CUDA out of memory"**: Runtime → Restart session, kør celle 1-4 og så den celle, du var nået til. Alt færdigt arbejde ligger i Drive.
- **En figur ligner ikke sig selv**: vælg et andet modelark i `CAST_PICK`, eller hæv `scale=0.55` til 0.7 i celle 9. Slet de dårlige filer i `images_v3_parts/chars` og `images_v3`.
- **Figur står forkert**: ret `x`/`højde` i celle 5, slet kun billedet i `images_v3`, kør celle 9.
- **Et billede kommer for tidligt/sent**: tilføj en `CUES`-linje i celle 12, eller ret `start` i `timeline.csv` og sæt `USE_EDITED_TIMELINE = True`.
- **Whisper har hørt et ord forkert** (kun underteksterne): ret ordet i `audio/transcript.json` og kør celle 13 igen.
''')

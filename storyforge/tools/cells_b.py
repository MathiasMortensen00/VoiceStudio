from cells_a import CELLS, md, code

md(r'''
# Del A · Billeder
## 6. Pas 1: baggrunde i filmkvalitet (FLUX)
Laver alle baggrunde først (ca. 40-70 sek. stk. på T4), uden mennesker. Falder FLUX ud, bruges SDXL automatisk.
''')
code(r'''
import torch, gc, csv, datetime, time, glob
import numpy as np
from PIL import Image
gc.collect(); torch.cuda.empty_cache()

def bg_prompt(shot):
    return f"{SHOTS[shot]['bg']}, {mood(shot)}, {BG_STYLE}"

def load_flux():
    from diffusers import FluxPipeline, FluxTransformer2DModel, BitsAndBytesConfig as DBnb
    from transformers import T5EncoderModel, BitsAndBytesConfig as TBnb
    repo, dt = "black-forest-labs/FLUX.1-schnell", torch.bfloat16
    q = dict(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=dt)
    tr = FluxTransformer2DModel.from_pretrained(repo, subfolder="transformer", torch_dtype=dt, quantization_config=DBnb(**q))
    te = T5EncoderModel.from_pretrained(repo, subfolder="text_encoder_2", torch_dtype=dt, quantization_config=TBnb(**q))
    p = FluxPipeline.from_pretrained(repo, transformer=tr, text_encoder_2=te, torch_dtype=dt)
    p.enable_model_cpu_offload()
    return p, "FLUX.1-schnell (Apache-2.0)"

def load_sdxl_bg():
    from diffusers import StableDiffusionXLPipeline
    p = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0",
        torch_dtype=torch.float16, variant="fp16", use_safetensors=True).to("cuda")
    return p, "SDXL base 1.0 (CreativeML Open RAIL++-M)"

shots = sorted(SHOTS) if SHOTS_TO_RUN == "all" else [s for s in SHOTS_TO_RUN if s in SHOTS]
todo = [(s, v) for s in shots for v in range(1, VARIANTS + 1)
        if not os.path.exists(f"{WORK}/bg/VID01_S{s:02d}_v{v}.png")]
print(len(todo), "baggrunde mangler")
BG_LICENSE = {}
if todo:
    try:
        bgpipe, lic = load_flux() if BG_MODEL == "flux" else load_sdxl_bg()
    except Exception as e:
        print("FLUX kunne ikke indlæses (", str(e)[:120], ") -> bruger SDXL"); gc.collect(); torch.cuda.empty_cache()
        bgpipe, lic = load_sdxl_bg()
    is_flux = lic.startswith("FLUX")
    for s, v in todo:
        t = time.time(); g = torch.Generator("cpu").manual_seed(s * 1000 + v)
        if is_flux:
            img = bgpipe(bg_prompt(s), width=GEN_W, height=GEN_H, num_inference_steps=4, guidance_scale=0.0,
                         max_sequence_length=256, generator=g).images[0]
        else:
            img = bgpipe(bg_prompt(s), negative_prompt=BG_NEGATIVE, width=GEN_W, height=GEN_H,
                         num_inference_steps=30, guidance_scale=6.0, generator=g).images[0]
        img.resize((OUT_W, OUT_H), Image.LANCZOS).save(f"{WORK}/bg/VID01_S{s:02d}_v{v}.png")
        with open(f"{WORK}/bg/licenses.csv", "a") as f:
            f.write(f"VID01_S{s:02d}_v{v}.png,{lic}\n")
        print(f"baggrund S{s:02d} v{v} ({time.time()-t:.0f} sek.)")
    del bgpipe; gc.collect(); torch.cuda.empty_cache()
print("Baggrunde klar")
''')

md("## 7. Pas 2: indlæs figur-modellen (SDXL + IP-Adapter)")
code(r'''
from diffusers import StableDiffusionXLPipeline
pipe = StableDiffusionXLPipeline.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0", torch_dtype=torch.float16, variant="fp16", use_safetensors=True)
# IP-Adapter: holder figurerne ens ved at bruge modelarket som reference
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models",
                     weight_name="ip-adapter-plus_sdxl_vit-h.safetensors",
                     image_encoder_folder="models/image_encoder")
pipe.to("cuda")

from rembg import new_session, remove
try:
    CUT = new_session("isnet-anime")      # god til tegneseriefigurer
except Exception:
    CUT = new_session("isnet-general-use")
WHITE = Image.new("RGB", (224, 224), "white")
CHAR_LICENSE = "SDXL base 1.0 (CreativeML Open RAIL++-M) + IP-Adapter Plus SDXL (Apache-2.0) + rembg isnet"
print("Klar")
''')

md(r'''
## 8. Modelark: vælg hvordan figurerne ser ud
Laver 4 udgaver af hver figur. Skriv nummeret på den bedste i `CAST_PICK` i cellen under. (Slet en fil i `images_v3_parts/cast` for at lave den om.)
''')
code(r'''
import matplotlib.pyplot as plt

def gen(prompt, negative, seed, w, h, ref=None, scale=0.0, steps=30):
    pipe.set_ip_adapter_scale(scale if ref is not None else 0.0)
    g = torch.Generator("cpu").manual_seed(seed)
    return pipe(prompt, negative_prompt=negative, width=w, height=h, num_inference_steps=steps,
                guidance_scale=6.0, generator=g, ip_adapter_image=ref if ref is not None else WHITE).images[0]

def cast_path(name, v): return f"{WORK}/cast/{name}_v{v}.png"

for i, (name, desc) in enumerate(CAST.items()):
    if desc is None:
        continue
    for v in range(1, 5):
        p = cast_path(name, v)
        if not os.path.exists(p):
            gen(f"{desc}, standing, neutral friendly expression, front view, {CHAR_STYLE}",
                CHAR_NEGATIVE + ", multiple characters", 900000 + i * 10 + v, 832, 1216).save(p)
            print("lavet", os.path.basename(p))

names = [n for n, d in CAST.items() if d]
fig, axes = plt.subplots(len(names), 4, figsize=(10, 3.4 * len(names)))
for r, n in enumerate(names):
    for c in range(4):
        axes[r][c].imshow(Image.open(cast_path(n, c + 1))); axes[r][c].axis("off")
        axes[r][c].set_title(f"{n} v{c+1}", fontsize=9)
plt.tight_layout(); plt.show()
''')
code(r'''
# Skriv nummeret (1-4) på den bedste udgave af hver figur
CAST_PICK = {"NARRATOR": 1, "COOK": 1, "DOCTOR": 1, "MECHANIC": 1, "RADIO": 1, "PILOT": 1, "TECH": 1, "CREW": 1}
REFS = {n: Image.open(cast_path(n, v)).convert("RGB") for n, v in CAST_PICK.items()}
print("Referencer valgt:", CAST_PICK)
''')

md(r'''
## 9. Figurer + VFX-kompositing
Hver figur laves for sig, skæres fri og sættes ind i scenens lys: kontaktskygge og kastet skygge væk fra lyskilden, rim-light og light-wrap fra baggrunden, bloom på lamper, farvegradering, vignet og filmkorn. Filmbjælkerne lægges på i videoen.
''')
code(r'''
from PIL import ImageFilter, ImageDraw, ImageOps, ImageChops

def char_prompt(name, pose):
    desc = GROUP_DESC if name == "CREW_GROUP" else CAST[name]
    return f"{desc}, {pose}, {CHAR_STYLE}"

def cutout(img):
    rgba = remove(img, session=CUT).convert("RGBA")
    box = rgba.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    return rgba.crop(box) if box else rgba

def light_dir(bg):
    """Hvor kommer lyset fra? Tyngdepunkt af de lyseste 1,5 % af billedet (x, y i 0-1) og lysets farve."""
    a = np.asarray(bg.resize((192, 108)).convert("RGB")).astype(np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    m = lum >= np.percentile(lum, 98.5)
    ys, xs = np.nonzero(m); wt = lum[m] ** 3 + 1e-6             # de allerlyseste punkter vejer mest
    col = tuple(int(c) for c in (a[m] * wt[:, None]).sum(0) / wt.sum())
    return float((xs * wt).sum() / wt.sum() / 192), float((ys * wt).sum() / wt.sum() / 108), col

def fx_character(fig, bg_crop, light_from_left, light_col):
    """Rim-light på kanten mod lyset + light-wrap fra baggrunden + lidt af scenens farve."""
    A = fig.getchannel("A")
    rgb = Image.blend(fig.convert("RGB"), Image.new("RGB", fig.size, bg_crop.resize((1, 1), Image.BOX).getpixel((0, 0))), 0.10)
    r = max(2, fig.height // 140)
    edge = ImageChops.subtract(A, A.filter(ImageFilter.MinFilter(r * 2 + 1)))
    ramp = Image.linear_gradient("L").rotate(90 if light_from_left else -90).resize(fig.size)
    rim = ImageChops.multiply(edge, ramp).filter(ImageFilter.GaussianBlur(r * 0.5)).point(lambda v: v * 0.7)
    rgb = Image.composite(Image.blend(rgb, Image.new("RGB", fig.size, light_col), 0.8), rgb, rim)
    wrap = ImageChops.subtract(A, A.filter(ImageFilter.MinFilter(r * 4 + 1))).filter(ImageFilter.GaussianBlur(r * 2))
    rgb = Image.composite(Image.blend(rgb, bg_crop.filter(ImageFilter.GaussianBlur(r * 4)), 0.6), rgb, wrap.point(lambda v: v * 0.22))
    return Image.merge("RGBA", (*rgb.split(), A))

def place(canvas, fig, x, h, light, floor=None):
    W, H = canvas.size
    if floor is None:                       # fødderne over filmbjælken
        floor = 0.85 if (CINEMA_BARS and FORMAT == "16:9") else 0.94
    h = min(h, floor - 0.04) if (CINEMA_BARS and FORMAT == "16:9") else h
    th = int(H * h); tw = max(1, int(fig.width * th / fig.height))
    if tw > W * 0.95:
        tw = int(W * 0.95); th = int(fig.height * tw / fig.width)
    fig = fig.resize((tw, th), Image.LANCZOS)
    left = min(max(int(W * x - tw / 2), 0), W - tw); top = int(H * floor - th)
    lx, ly, lcol = light
    if FILM_FX:
        fig = fx_character(fig, canvas.crop((left, top, left + tw, top + th)), lx < x, lcol)
    # kastet skygge: figurens silhuet lagt ned på gulvet, væk fra lyset
    sil = Image.new("L", (W, H), 0); A = fig.getchannel("A").resize((tw, max(1, int(th * 0.22))))
    shift = int((x - lx) * tw * 1.2)
    sil.paste(A, (left + shift, int(H * floor - th * 0.11)))
    sil = sil.filter(ImageFilter.GaussianBlur(th * 0.025)).point(lambda v: v * 0.55)
    # kontaktskygge under fødderne
    d = ImageDraw.Draw(sil)
    d.ellipse([left + tw * 0.2, H * floor - th * 0.02, left + tw * 0.8, H * floor + th * 0.02], fill=170)
    sil = sil.filter(ImageFilter.GaussianBlur(th * 0.012))
    canvas.paste(Image.new("RGB", (W, H), (6, 8, 14)), (0, 0), sil)
    canvas.paste(fig, (left, top), fig)
    return canvas

def film_finish(img, shot):
    a = np.asarray(img).astype(np.float32) / 255
    if FILM_FX:
        lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
        bright = np.clip((lum - 0.72) / 0.28, 0, 1)[..., None] * a                       # bloom
        bl = np.asarray(Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(img.width / 90))).astype(np.float32) / 255
        a = 1 - (1 - a) * (1 - bl * 0.55)
        a = a + (a - 0.5) * 0.12                                                           # kontrast
        lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
        a = a + (1 - lum) * np.array([-0.015, 0.01, 0.03]) + lum * np.array([0.03, 0.01, -0.02])   # kølige skygger, varme højlys
        h, w = lum.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
        a *= (1 - 0.38 * (((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2) ** 1.4)[..., None]  # vignet
        a += np.random.default_rng(shot).normal(0, 0.012, a.shape[:2])[..., None]            # filmkorn
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if shot in GREY_SHOTS:
        img = Image.blend(img, ImageOps.grayscale(img).convert("RGB"), 0.8)
    if shot in SEPIA_SHOTS:
        img = Image.blend(img, ImageOps.colorize(ImageOps.grayscale(img), "#2b1d0e", "#f3e1c0"), 0.85)
    return img        # filmbjælker lægges på i videoen (Del B), så de står stille under kamerabevægelsen

log_path = os.path.join(OUT, "prompt_log.csv")
new_log = not os.path.exists(log_path)
logf = open(log_path, "a", newline=""); log = csv.writer(logf)
if new_log:
    log.writerow(["file", "shot", "variant", "seed", "model_license", "prompt", "created_utc"])
bg_lic = dict(l.strip().split(",", 1) for l in open(f"{WORK}/bg/licenses.csv")) if os.path.exists(f"{WORK}/bg/licenses.csv") else {}

for shot in shots:
    for v in range(1, VARIANTS + 1):
        fname = f"VID01_S{shot:02d}_v{v}.png"; path = os.path.join(OUT, fname)
        if os.path.exists(path):
            continue
        t = time.time(); seed = shot * 1000 + v
        bg = Image.open(f"{WORK}/bg/{fname}").convert("RGB")
        light = light_dir(bg)
        prompts = [bg_prompt(shot)]
        chars = sorted(enumerate(SHOTS[shot]["chars"]), key=lambda c: -c[1][3])   # store/bagerste først
        for i, (name, pose, x, h) in chars:
            cp = f"{WORK}/chars/VID01_S{shot:02d}_v{v}_{i}_{name}.png"
            if os.path.exists(cp):
                fig = Image.open(cp)
            else:
                wide = name == "CREW_GROUP"
                raw = gen(char_prompt(name, pose), CHAR_NEGATIVE, seed * 10 + i,
                          1216 if wide else 832, 832 if wide else 1216, ref=REFS.get(name), scale=0.55)
                fig = cutout(raw); fig.save(cp)
            bg = place(bg, fig, x, h, light)
            prompts.append(char_prompt(name, pose))
        film_finish(bg, shot).save(path)
        lic = bg_lic.get(fname, "") + (" + " + CHAR_LICENSE if SHOTS[shot]["chars"] else "")
        log.writerow([fname, shot, v, seed, lic, " || ".join(prompts), datetime.datetime.utcnow().isoformat(timespec="seconds")])
        logf.flush()
        print(f"{fname}  ({time.time() - t:.0f} sek.)")
logf.close(); print("Færdig.")
''')

md(r'''
## 10. Status og oversigt
Er en figur placeret forkert: ret `x`/`højde` i celle 5, slet kun det færdige billede i `images_v3`, og kør celle 9 igen. Baggrund og figur genbruges, kun kompositingen laves om (få sekunder).
''')
code(r'''
done = sorted(glob.glob(os.path.join(OUT, "VID01_S*_v*.png")))
missing = [s for s in shots if not glob.glob(os.path.join(OUT, f"VID01_S{s:02d}_v*.png"))]
print(f"Færdige billeder: {len(done)}  ·  mangler: {missing or 'ingen'}")
cols = 3 if FORMAT == "16:9" else 4; rows = (len(done) + cols - 1) // cols
if done:
    fig, axes = plt.subplots(rows, cols, figsize=(18, 3.4 * rows) if FORMAT == "16:9" else (14, 6.2 * rows), squeeze=False)
    for ax in axes.flat: ax.axis("off")
    for ax, f in zip(axes.flat, done):
        ax.imshow(Image.open(f).resize((OUT_W // 4, OUT_H // 4))); ax.set_title(os.path.basename(f)[6:-4], fontsize=9)
    plt.tight_layout(); plt.show()
''')

md(r'''
# Del B · Din stemme + billederne = videoen
## 11. Lyt til indtalingen
Finder dine lydfiler i `Storyforge/VID01/audio/` (fx `akt1`, `akt2`, `akt3`), sætter dem sammen i nummer-rækkefølge og skriver alt ned med tidsstempel pr. ord (Whisper large-v3). Gemmes i `audio/transcript.json`, så det kun sker én gang.
''')
code(r'''
import json, gc, glob, torch, numpy as np      # virker også efter "Restart session"
for _n in ("pipe", "CUT"):
    if _n in globals(): del globals()[_n]
gc.collect(); torch.cuda.empty_cache()

import subprocess, re as _re
audio_files = sorted((f for f in glob.glob(f"{AUDIO}/*")
                      if f.lower().endswith((".wav", ".mp3", ".m4a", ".flac", ".aac", ".ogg", ".aif", ".aiff")) and "VOICE_SAMLET" not in f),
                     key=lambda f: [int(t) if t.isdigit() else t.lower() for t in _re.split(r"(\d+)", os.path.basename(f))])
assert audio_files, f"Læg din indtaling i {AUDIO}"
# Ligger der en samlet optagelse (navnet indeholder "full", "fuld" eller "samlet"), bruges KUN den.
# Ellers sættes akterne sammen i nummer-rækkefølge (AKT 1, AKT 2, AKT 3).
full = [f for f in audio_files if _re.search(r"full|fuld|samlet|komplet", os.path.basename(f), _re.I)]
if full:
    print("Bruger den fulde optagelse:", os.path.basename(full[0]), "(akt-filerne ignoreres)")
    audio_files = full[:1]
print("Indtaling(er) i denne rækkefølge:", *[os.path.basename(f) for f in audio_files], sep="\n  ")
# Flere filer (fx akt1, akt2, akt3) sættes sammen med 0,8 sek. pause imellem
VOICE = f"{AUDIO}/VOICE_SAMLET.wav"
inputs, parts = [], []
for k, f in enumerate(audio_files):
    inputs += ["-i", f]; parts.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur=0.8[a{k}]")
filt = ";".join(parts) + ";" + "".join(f"[a{k}]" for k in range(len(audio_files))) + f"concat=n={len(audio_files)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-c:a", "pcm_s16le", VOICE], check=True)
SOURCE_ID = "|".join(f"{os.path.basename(f)}:{os.path.getsize(f)}" for f in audio_files)

TRANSCRIPT = f"{AUDIO}/transcript.json"
if os.path.exists(TRANSCRIPT) and json.load(open(TRANSCRIPT)).get("source") == SOURCE_ID:
    WORDS = json.load(open(TRANSCRIPT))["words"]
else:
    from faster_whisper import WhisperModel
    wm = WhisperModel("large-v3", device="cuda", compute_type="float16")
    segs, info = wm.transcribe(VOICE, language=VOICE_LANG, word_timestamps=True, vad_filter=True)
    WORDS = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for seg in segs for w in seg.words]
    json.dump(dict(source=SOURCE_ID, words=WORDS), open(TRANSCRIPT, "w"), ensure_ascii=False)
    del wm; gc.collect(); torch.cuda.empty_cache()
print(len(WORDS), "ord ·", f"{WORDS[-1]['e']/60:.1f} min")
print(" ".join(w["w"] for w in WORDS[:60]), "...")
''')

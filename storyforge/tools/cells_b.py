from cells_a import CELLS, md, code

md(r'''
# Del A · Billeder
## 6. Pas 1: baggrunde i filmkvalitet
Laver alle baggrunde først (ca. 25-40 sek. stk. med SDXL på T4), uden mennesker.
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
        if not os.path.exists(f"{WORK}/bg/VID01_S{s:02d}_v{v}_{BG_VERSION}.png")]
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
                         num_inference_steps=35, guidance_scale=6.5, generator=g).images[0]
        img.resize((OUT_W, OUT_H), Image.LANCZOS).save(f"{WORK}/bg/VID01_S{s:02d}_v{v}_{BG_VERSION}.png")
        with open(f"{WORK}/bg/licenses.csv", "a") as f:
            f.write(f"VID01_S{s:02d}_v{v}_{BG_VERSION}.png,{lic}\n")
        print(f"baggrund S{s:02d} v{v} ({time.time()-t:.0f} sek.)")
    del bgpipe; gc.collect(); torch.cuda.empty_cache()
print("Baggrunde klar")
''')

md(r'''
## 7-8. Figurerne tegnes
Figurerne er tegnet i kode (rundt hoved, store øjne, tykke konturer), så de er ens i alle billeder og altid skåret perfekt fri. Cellen viser et prøveark. Farver og kendetegn ændres i `CAST_RIG`.
''')
code(r'''
# ---------- Storyforge figur-rig: tegnede figurer i kode (samme figur hver gang) ----------
# Kun PIL + numpy (ingen ImageFilter), tegnet i 3x opløsning og skaleret ned for bløde kanter.
from PIL import Image, ImageDraw
import numpy as np

S = 3                      # supersampling
CW, CH, OX = 1000, 1080, 200   # lærred i basis-enheder; figurens x=0..600 ligger fra OX
INK = (22, 20, 26)
OUTL = 9                   # konturtykkelse (basis-enheder)
SKIN = (250, 248, 242)     # hvidt ansigt
GLOVE = (58, 60, 68)

def _sh(c, f):  # lysere/mørkere farve
    return tuple(int(max(0, min(255, v * f))) for v in c[:3])

def _soft(mask, k=6):
    w, h = mask.size
    return mask.resize((max(1, w // k), max(1, h // k)), Image.BILINEAR).resize((w, h), Image.BILINEAR)

class Canvas:
    def __init__(self):
        self.im = Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
    def P(self, x, y): return ((x + OX) * S, y * S)
    def box(self, cx, cy, rx, ry): return [(cx - rx + OX) * S, (cy - ry) * S, (cx + rx + OX) * S, (cy + ry) * S]

    def shaded(self, draw_fn, color, light=(-1, -1), shade=0.72, hi=1.18):
        """Tegn en form (draw_fn(draw, grow)) med sort kontur, toon-skygge og højlys."""
        draw_fn(self.d, OUTL, INK)                       # kontur = samme form, større, sort
        m = Image.new("L", self.im.size, 0); draw_fn(ImageDraw.Draw(m), 0, 255)
        sh = Image.new("L", self.im.size, 0); dx, dy = int(-light[0] * 26 * S), int(-light[1] * 26 * S)
        draw_fn(ImageDraw.Draw(sh), 0, 255)
        sh = Image.fromarray(np.roll(np.roll(np.asarray(sh), -dy, 0), -dx, 1))
        shadow = np.clip(np.asarray(m, np.int16) - np.asarray(sh, np.int16), 0, 255).astype(np.uint8)
        shadow = _soft(Image.fromarray(shadow), 5)
        base = Image.new("RGBA", self.im.size, color + (255,))
        dark = Image.new("RGBA", self.im.size, _sh(color, shade) + (255,))
        layer = Image.composite(dark, base, shadow)
        self.im.paste(layer, (0, 0), m)
        return m

    def ellipse(self, cx, cy, rx, ry, color, **kw):
        def f(d, g, fill):
            d.ellipse(self.box(cx, cy, rx + g, ry + g), fill=fill)
        m = self.shaded(f, color, **kw)
        # lille glans
        hl = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(hl).ellipse(self.box(cx - rx * 0.38, cy - ry * 0.45, rx * 0.28, ry * 0.18), fill=70)
        hl = _soft(hl, 8)
        hl = Image.fromarray(np.minimum(np.asarray(hl), np.asarray(m)))
        self.im.paste(Image.new("RGBA", self.im.size, (255, 255, 255, 255)), (0, 0), hl)

    def poly(self, pts, color, **kw):
        def f(d, g, fill):
            pp = [self.P(*p) for p in pts]
            d.polygon(pp, fill=fill)
            if g: d.line(pp + [pp[0]], fill=fill, width=int(2 * g * S), joint="curve")
            if g:
                for p in pp: d.ellipse([p[0] - g * S, p[1] - g * S, p[0] + g * S, p[1] + g * S], fill=fill)
        self.shaded(f, color, **kw)

    def limb(self, pts, width, color):
        pp = [self.P(*p) for p in pts]
        for w, c in ((width + 2 * OUTL, INK), (width, color)):
            self.d.line(pp, fill=c, width=int(w * S), joint="curve")
            for p in (pp[0], pp[-1]):
                r = w * S / 2; self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c)
        # skygge-stribe langs undersiden
        sp = [(x + width * 0.22 * S, y + width * 0.12 * S) for x, y in pp]
        self.d.line(sp, fill=_sh(color, 0.78), width=int(width * 0.38 * S), joint="curve")

    def line(self, pts, width, color=INK):
        pp = [self.P(*p) for p in pts]
        self.d.line(pp, fill=color, width=int(width * S), joint="curve")
        for p in (pp[0], pp[-1]):
            r = width * S / 2; self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)

    def dot(self, cx, cy, r, color):
        self.d.ellipse(self.box(cx, cy, r, r), fill=color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color=INK):
        self.d.arc(self.box(cx, cy, rx, ry), a0, a1, fill=color, width=int(width * S))

    def done(self):
        im = self.im.resize((CW, CH), Image.LANCZOS)
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        return im.crop(box) if box else im

# ---------- figurerne (egne farver og kendetegn) ----------
CAST_RIG = {
    "NARRATOR": dict(coat=(206, 48, 56), hair=(34, 30, 36), hair_style="curl", collar="fur", body=(118, 150)),
    "COOK":     dict(coat=(236, 236, 232), hair=(150, 150, 156), hair_style="beanie", hat=(222, 168, 40), beard=(176, 176, 182),
                     apron=True, body=(150, 158), shirt=(118, 124, 136)),
    "DOCTOR":   dict(coat=(246, 246, 246), hair=(30, 26, 32), hair_style="bun", glasses=True, shirt=(34, 150, 150), labcoat=True, body=(112, 148)),
    "MECHANIC": dict(coat=(70, 140, 82), hair=(36, 30, 30), hair_style="beanie", hat=(236, 196, 40), stubble=True, overalls=True, body=(128, 150)),
    "RADIO":    dict(coat=(118, 74, 168), hair=None, hair_style="bald", headset=True, hood=True, body=(112, 146)),
    "PILOT":    dict(coat=(110, 118, 70), hair=(120, 80, 44), hair_style="aviator", body=(116, 150)),
    "TECH":     dict(coat=(130, 136, 146), hair=(236, 200, 96), hair_style="swoop", collar="fur", body=(112, 148)),
    "CREW":     dict(coat=(64, 120, 168), hair=(70, 46, 30), hair_style="short", collar="fur", body=(116, 150)),
}
GROUP = [
    dict(coat=(214, 160, 40), hair=(40, 32, 28), hair_style="short", collar="fur", body=(116, 150)),
    dict(coat=(40, 150, 150), hair=(160, 70, 40), hair_style="swoop", collar="fur", body=(112, 146)),
    dict(coat=(120, 84, 170), hair=(30, 26, 30), hair_style="bun", collar="fur", body=(110, 146)),
    dict(coat=(110, 116, 126), hair=(200, 170, 90), hair_style="short", collar="fur", body=(120, 152)),
    dict(coat=(70, 140, 82), hair=(60, 40, 30), hair_style="beanie", hat=(200, 60, 60), collar="fur", body=(118, 150)),
]

# Arm-positurer: (venstre albue, venstre hånd, højre albue, højre hånd) i basis-koordinater (figur 0..600)
ARMS = {
    "down":   ((172, 612), (160, 696), (428, 612), (440, 696)),
    "hold":   ((186, 632), (268, 636), (414, 632), (332, 636)),
    "up":     ((150, 430), (126, 330), (450, 430), (474, 330)),
    "clap":   ((190, 612), (292, 566), (410, 612), (308, 566)),
    "wave":   ((172, 612), (160, 696), (474, 452), (500, 350)),
    "shield": ((172, 612), (160, 696), (440, 430), (372, 208)),
    "mouth":  ((172, 612), (160, 696), (430, 520), (346, 372)),
    "shrug":  ((168, 600), (112, 520), (432, 600), (488, 520)),
    "reach":  ((172, 612), (160, 696), (460, 560), (548, 586)),
    "cross":  ((204, 640), (366, 600), (396, 640), (234, 600)),
    "belly":  ((188, 622), (280, 656), (412, 622), (322, 664)),
    "touch":  ((172, 612), (160, 696), (450, 640), (520, 740)),
    "light":  ((172, 612), (160, 696), (450, 574), (536, 560)),
    "spray":  ((246, 622), (384, 604), (432, 600), (512, 584)),
    "rope":   ((196, 560), (262, 496), (404, 600), (340, 560)),
    "valve":  ((196, 560), (258, 512), (404, 560), (342, 512)),
    "mic":    ((172, 612), (160, 696), (432, 560), (352, 406)),
    "place":  ((204, 652), (262, 770), (396, 652), (338, 770)),
    "board":  ((186, 632), (268, 620), (432, 600), (420, 540)),
}

EXPR_WORDS = [("shock", "shocked"), ("scared", "scared"), ("afraid", "scared"), ("fear", "scared"), ("worried", "worried"),
              ("concerned", "worried"), ("sad", "sadsmile"), ("pain", "pain"), ("exhausted", "tired"), ("tired", "tired"),
              ("dazed", "tired"), ("determined", "determined"), ("focused", "determined"), ("serious", "serious"),
              ("grumpy", "grumpy"), ("cough", "pain"), ("happy", "happy"), ("cheer", "happy"), ("applaud", "happy"),
              ("cheerful", "happy"), ("proud", "happy"), ("friendly", "happy"), ("relieved", "happy"), ("smil", "happy"),
              ("embarrass", "shy"), ("listening", "neutral"), ("telling", "serious"), ("unbothered", "smug"), ("shrug", "smug")]
ARM_WORDS = [("extinguisher", "spray"), ("flashlight", "light"), ("penlight", "light"), ("rope", "rope"), ("valve", "valve"),
             ("wrench", "hold"), ("ladle", "hold"), ("clipboard", "board"), ("plate", "hold"), ("pliers", "hold"),
             ("microphone", "mic"), ("talking into", "mic"), ("placing", "place"), ("wav", "wave"),
             ("applaud", "clap"), ("cheer", "up"), ("shield", "shield"), ("cough", "mouth"), ("shrug", "shrug"),
             ("reaching", "reach"), ("arms crossed", "cross"), ("stomach", "belly"), ("doubled", "belly"),
             ("touching", "touch"), ("eating", "hold"), ("repair", "hold"), ("holding", "hold")]
PROP_WORDS = ["extinguisher", "flashlight", "penlight", "rope", "valve", "wrench", "ladle", "clipboard", "plate", "pliers",
              "microphone", "boots", "party hat"]

def parse(pose):
    p = pose.lower()
    expr = next((e for k, e in EXPR_WORDS if k in p), "neutral")
    arms = next((a for k, a in ARM_WORDS if k in p), "down")
    if "boots" in p and "staring" in p: arms = "down"
    props = [w for w in PROP_WORDS if w in p and not (w == "boots" and "placing" not in p)]
    if "talking into" in p: props.append("microphone")
    view = "back" if ("from behind" in p or "back turned" in p) else "front"
    legs = "sit" if "sitting" in p else ("walk" if "walking" in p or "leaning into" in p else "stand")
    lean = 22 if "doubled" in p else (-14 if "leaning into" in p else 0)
    return dict(expr=expr, arms=arms, props=props, view=view, legs=legs, lean=lean)

# ---------- tegning af dele ----------
HX, HY, HR = 300, 300, 176          # hoved
BX, BY = 300, 600                   # krop

def _legs(c, legs):
    if legs == "sit":
        L = [((266, 726), (232, 800), (210, 838)), ((334, 726), (368, 800), (390, 838))]
    elif legs == "walk":
        L = [((268, 728), (236, 846), (196, 948)), ((332, 728), (358, 846), (392, 952))]
    else:
        L = [((268, 728), (262, 846), (252, 956)), ((332, 728), (338, 846), (348, 956))]
    for pts in L:
        c.line(pts, 15)
    for (x, y), s in ((L[0][-1], -1), (L[1][-1], 1)):
        c.ellipse(x + s * 18, y + 6, 40, 22, (52, 50, 58))

def _hair_back(c, a):
    st = a["hair_style"]
    if a.get("hood"):
        c.ellipse(HX, HY + 30, HR + 34, HR + 22, _sh(a["coat"], 0.9))
    if st in ("curl", "short", "swoop", "bun"):
        c.ellipse(HX, HY - 26, HR + 16, HR + 2, a["hair"])          # hår i siderne, bag hovedet
    if st == "bun":
        c.ellipse(HX, HY - HR - 22, 56, 50, a["hair"])

def _face(c, a, expr, look=(0, 0)):
    ex, ey, er = 76, -8, 50
    big = expr in ("scared", "shocked")
    if big: er = 58
    for sx in (-1, 1):
        cx, cy = HX + sx * ex, HY + ey
        c.ellipse(cx, cy, er, er + 4, (255, 255, 255), shade=0.9)
        pr = 11 if big else 17
        c.dot(cx + look[0] * 14 + (0 if big else sx * -3), cy + look[1] * 12 + (-6 if expr != "shy" else 8), pr, INK)
        c.dot(cx + look[0] * 14 - 5, cy - 14, 5, (255, 255, 255))
        if expr in ("tired", "sadsmile", "smug"):       # halvt lukkede øjenlåg
            c.d.chord(c.box(cx, cy, er + 1, er + 5), 180, 360, fill=_sh(SKIN, 0.86))
            c.line([(cx - er, cy), (cx + er, cy)], 7)
        # bryn
        b = {"scared": (-26, 12), "shocked": (-34, 0), "worried": (-20, 14), "sadsmile": (-16, 14), "pain": (-18, 16),
             "determined": (-6, -16), "grumpy": (-4, -18), "serious": (-10, -4)}.get(expr, (-12, 0))
        y0 = cy - er - 16 + b[0] // 2
        inner, outer = (cx - sx * 18, y0 - b[1] // 2 + 6), (cx + sx * 34, y0 + b[1] // 2)
        if expr in ("determined", "grumpy"): inner, outer = (cx - sx * 18, y0 + 14), (cx + sx * 34, y0 - 6)
        c.line([outer, inner], 9)
    my = HY + 96
    if expr in ("happy", "shy"):
        c.d.chord(c.box(HX, my - 14, 58, 52), 0, 180, fill=(120, 30, 40))
        c.arc(HX, my - 14, 58, 52, 0, 180, 8)
        c.line([(HX - 58, my - 14), (HX + 58, my - 14)], 8)
        c.d.chord(c.box(HX + 6, my + 30, 26, 14), 180, 360, fill=(236, 110, 120))
    elif expr in ("scared", "shocked", "pain"):
        r = 30 if expr == "shocked" else 20
        c.ellipse(HX, my, r * 0.8, r, (120, 30, 40), shade=0.9)
        if expr == "scared":
            c.ellipse(HX + HR * 0.78, HY - 60, 12, 18, (150, 210, 250), shade=0.9)   # svedperle
    elif expr in ("sadsmile", "smug"):
        c.arc(HX, my - 40, 46, 30, 30, 150, 8)
    elif expr in ("worried",):
        c.line([(HX - 34, my), (HX - 12, my - 8), (HX + 12, my), (HX + 34, my - 8)], 8)
    elif expr in ("determined", "serious", "grumpy", "tired"):
        c.line([(HX - 30, my), (HX + 30, my + (6 if expr == "grumpy" else 0))], 9)
    else:
        c.arc(HX, my - 30, 34, 24, 30, 150, 8)

def _hair_front(c, a, view):
    st, hc = a["hair_style"], a.get("hair")
    if view == "back" and st not in ("bald", "beanie", "aviator"):
        c.d.chord(c.box(HX, HY, HR + 3, HR + 3), 150, 390, fill=hc)            # baghovedet: hår, nakke fri
        for k in (-1, 0, 1):
            c.arc(HX + k * 50, HY - 20, 60, 110, 200, 300, 6, _sh(hc, 0.7))     # lidt hårstruktur
    if st == "curl":
        if view == "front":
            c.d.chord(c.box(HX, HY - 6, HR + 3, HR + 3), 192, 348, fill=hc)
        c.poly([(HX - 16, HY - HR + 6), (HX + 4, HY - HR - 64), (HX + 44, HY - HR - 84), (HX + 22, HY - HR - 40), (HX + 26, HY - HR + 8)], hc)
    elif st == "short" and view == "front":
        c.d.chord(c.box(HX, HY - 4, HR + 3, HR + 3), 194, 346, fill=hc)
    elif st == "swoop" and view == "front":
        c.poly([(HX - HR + 10, HY - 40), (HX - 60, HY - HR - 30), (HX + HR - 10, HY - HR + 20), (HX + HR - 4, HY - 50), (HX + 20, HY - 96)], hc)
    elif st == "bun" and view == "front":
        c.d.chord(c.box(HX, HY - 2, HR + 3, HR + 3), 192, 348, fill=hc)
    elif st == "beanie":
        hat = a["hat"]
        c.poly([(HX - HR + 4, HY - 70), (HX - HR + 30, HY - HR + 10), (HX, HY - HR - 34), (HX + HR - 30, HY - HR + 10), (HX + HR - 4, HY - 70)], hat)
        c.poly([(HX - HR - 6, HY - 92), (HX + HR + 6, HY - 92), (HX + HR + 2, HY - 52), (HX - HR - 2, HY - 52)], _sh(hat, 0.9))
        c.ellipse(HX, HY - HR - 40, 24, 24, _sh(hat, 1.1))
    elif st == "aviator":
        cap = a["hair"]
        c.d.chord(c.box(HX, HY - 4, HR + 10, HR + 10), 180, 360, fill=INK)
        c.d.chord(c.box(HX, HY - 4, HR + 2, HR + 2), 182, 358, fill=cap)
        for sx in (-1, 1):
            c.ellipse(HX + sx * 64, HY - 118, 40, 30, (150, 200, 220), shade=0.8)
        c.line([(HX - 104, HY - 118), (HX + 104, HY - 118)], 9)
    if a.get("headset"):
        c.arc(HX, HY - 10, HR + 18, HR + 18, 190, 350, 16, (60, 60, 66))
        for sx in (-1, 1):
            c.ellipse(HX + sx * (HR + 12), HY + 10, 30, 42, (60, 60, 66))
    if view == "front":
        if a.get("beard"):
            bc = a["beard"]
            c.ellipse(HX, HY + 178, 146, 112, bc)                        # fuldskæg
            c.ellipse(HX - 50, HY + 82, 58, 26, _sh(bc, 1.05))          # overskæg
            c.ellipse(HX + 50, HY + 82, 58, 26, _sh(bc, 1.05))
            if a.get("_expr") in ("happy", "shy"):
                c.d.chord(c.box(HX, HY + 116, 36, 30), 0, 180, fill=(120, 30, 40))
            else:
                c.arc(HX, HY + 100, 30, 18, 30, 150, 8)
        if a.get("stubble"):
            for i in range(26):
                ang = np.pi * (0.15 + 0.7 * i / 25)
                c.dot(HX + np.cos(ang) * 118, HY + 40 + np.sin(ang) * 100, 4, _sh(SKIN, 0.55))
        if a.get("glasses"):
            for sx in (-1, 1):
                c.arc(HX + sx * 76, HY - 8, 66, 66, 0, 360, 8)
            c.line([(HX - 12, HY - 14), (HX + 12, HY - 14)], 8)

def _body(c, a, view):
    rx, ry = a["body"]
    if a.get("hood") and view == "front":
        pass
    c.ellipse(BX, BY, rx, ry, a["coat"])
    if view == "front":
        if a.get("apron"):
            c.poly([(BX - 70, BY - 40), (BX + 70, BY - 40), (BX + 96, BY + 120), (BX - 96, BY + 120)], (250, 250, 250))
            c.line([(BX - 70, BY - 40), (BX - 40, BY - 130)], 7); c.line([(BX + 70, BY - 40), (BX + 40, BY - 130)], 7)
        if a.get("labcoat"):
            c.poly([(BX - 40, BY - ry + 14), (BX + 40, BY - ry + 14), (BX, BY - 40)], a["shirt"])
            c.line([(BX, BY - 40), (BX, BY + ry - 10)], 6)
            c.dot(BX + 14, BY + 10, 7, INK); c.dot(BX + 14, BY + 60, 7, INK)
        if a.get("overalls"):
            c.poly([(BX - 70, BY - 10), (BX + 70, BY - 10), (BX + 76, BY + 90), (BX - 76, BY + 90)], _sh(a["coat"], 1.15))
            c.line([(BX - 60, BY - 10), (BX - 50, BY - 136)], 9); c.line([(BX + 60, BY - 10), (BX + 50, BY - 136)], 9)
        if a.get("collar") == "fur" or a.get("hood"):
            pass
        if not (a.get("apron") or a.get("labcoat") or a.get("overalls")):
            c.line([(BX, BY - ry + 40), (BX, BY + ry - 18)], 6, _sh(a["coat"], 0.6))   # lynlås
    if a.get("collar") == "fur":
        for i in range(11):
            ang = np.pi * (i / 10)
            c.ellipse(BX + np.cos(ang) * 112, BY - ry + 16 - np.sin(ang) * -14, 34, 30, (238, 232, 218), shade=0.86)

def _props(c, a, props, arms):
    L, R = ARMS[arms][1], ARMS[arms][3]
    for p in props:
        if p == "extinguisher":
            x, y = R
            c.poly([(x - 30, y - 10), (x + 30, y - 10), (x + 30, y + 150), (x - 30, y + 150)], (210, 40, 40))
            c.limb([(x, y - 10), (x + 40, y - 60), (x + 110, y - 70)], 12, INK)
            for k in range(8):
                c.ellipse(x + 150 + k * 34, y - 80 - (k % 3) * 18, 26 + k * 5, 22 + k * 4, (240, 244, 248), shade=0.9)
        elif p in ("flashlight", "penlight"):
            x, y = R; ln = 70 if p == "flashlight" else 40
            beam = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
            ImageDraw.Draw(beam).polygon([c.P(x + ln, y - 6), c.P(x + 420, y - 110), c.P(x + 420, y + 110)], fill=(255, 236, 160, 90))
            c.im.alpha_composite(beam)
            c.limb([(x - 10, y), (x + ln, y)], 22 if p == "flashlight" else 12, (120, 124, 134))
        elif p == "rope":
            c.limb([(-260, 380), (L[0], L[1]), (R[0], R[1]), (860, 720)], 13, (196, 160, 104))
        elif p == "valve":
            c.arc(300, 500, 70, 70, 0, 360, 16, (190, 196, 206))
        elif p == "wrench":
            x, y = R; c.limb([(x, y), (x + 40, y - 120)], 18, (160, 166, 176)); c.arc(x + 44, y - 136, 26, 26, 220, 500, 14, (160, 166, 176))
        elif p == "ladle":
            x, y = R; c.limb([(x, y), (x + 30, y - 140)], 10, (190, 196, 206)); c.ellipse(x - 8, y + 30, 36, 22, (190, 196, 206))
        elif p == "clipboard":
            x, y = R; c.poly([(x - 60, y - 70), (x + 40, y - 70), (x + 40, y + 70), (x - 60, y + 70)], (150, 110, 66))
            c.poly([(x - 50, y - 56), (x + 30, y - 56), (x + 30, y + 60), (x - 50, y + 60)], (250, 250, 250))
        elif p == "plate":
            c.ellipse(300, 630, 90, 30, (250, 250, 250), shade=0.85); c.ellipse(300, 620, 50, 16, (190, 120, 70))
        elif p == "pliers":
            x, y = R; c.limb([(x, y), (x + 20, y - 100)], 10, (200, 40, 40))
        elif p == "microphone":
            x, y = R; c.ellipse(x + 10, y - 26, 22, 28, (60, 60, 66))
        elif p == "boots":
            for x in (262, 338):
                c.poly([(x - 30, 700), (x + 18, 700), (x + 18, 790), (x + 50, 800), (x + 50, 830), (x - 30, 830)], (70, 62, 54))
        elif p == "party hat":
            c.poly([(HX - 50, HY - HR + 10), (HX + 50, HY - HR + 10), (HX + 6, HY - HR - 120)], (240, 90, 160))

def draw_char(a, pose):
    """a = figurens udseende (CAST_RIG[...]), pose = fritekst fra storyboardet."""
    q = parse(pose)
    c = Canvas()
    _legs(c, q["legs"])
    up = Canvas()           # overkrop tegnes for sig, så den kan vippes
    for cc in (up,):
        _hair_back(cc, a)
        _body(cc, a, q["view"])
        arms = ARMS[q["arms"]]
        over = q["arms"] in ("shield", "mouth", "mic")
        def draw_arms(cc=cc):
            for sh, el, ha in (((206, 520), arms[0], arms[1]), ((394, 520), arms[2], arms[3])):
                cc.limb([sh, el, ha], 40, _sh(a["coat"], 0.95))
                cc.ellipse(ha[0], ha[1], 24, 24, GLOVE)
        if not over and q["view"] == "front": draw_arms()
        if q["view"] == "back":
            draw_arms()
        cc.ellipse(HX, HY, HR, HR * 0.96, SKIN)
        if q["view"] == "front":
            _face(cc, a, q["expr"])
        a = dict(a, _expr=q["expr"])
        _hair_front(cc, a, q["view"])
        if over and q["view"] == "front": draw_arms()
        _props(cc, a, q["props"], q["arms"])
    if q["lean"]:
        piv = ((300 + OX) * S, 730 * S)
        up.im = up.im.rotate(-q["lean"], center=piv, resample=Image.BICUBIC)
    if q["legs"] == "sit":
        up.im = up.im.transform(up.im.size, Image.AFFINE, (1, 0, 0, 0, 1, -40 * S))
        c.im = c.im.transform(c.im.size, Image.AFFINE, (1, 0, 0, 0, 1, 70 * S))
    c.im.alpha_composite(up.im)
    return c.done()

def draw_group(pose, n=5):
    figs = [draw_char(GROUP[i % len(GROUP)], pose) for i in range(n)]
    hmax = max(f.height for f in figs)
    W = int(sum(f.width for f in figs) * 0.72) + figs[-1].width
    out = Image.new("RGBA", (W, int(hmax * 1.08)), (0, 0, 0, 0))
    x = 0
    order = list(range(n))
    for i in order:
        f = figs[i]
        s = 1.0 - 0.06 * (i % 2)
        f2 = f.resize((int(f.width * s), int(f.height * s)), Image.LANCZOS)
        out.alpha_composite(f2, (x, out.height - f2.height - (0 if i % 2 else int(hmax * 0.04))))
        x += int(f.width * 0.72)
    box = out.getchannel("A").getbbox()
    return out.crop(box)

def render_figure(name, pose):
    return draw_group(pose) if name == "CREW_GROUP" else draw_char(CAST_RIG[name], pose)


import matplotlib.pyplot as plt
_demo = [("NARRATOR", "standing, happy"), ("COOK", "holding a plate, smiling with sad eyes"), ("DOCTOR", "holding a clipboard"),
         ("MECHANIC", "holding a wrench, proud"), ("RADIO", "talking into a microphone"), ("PILOT", "holding a clipboard, cheerful"),
         ("TECH", "walking with a flashlight, seen from behind"), ("CREW_GROUP", "applauding, happy")]
fig, axes = plt.subplots(1, len(_demo), figsize=(20, 4))
for ax, (n, p) in zip(axes, _demo):
    ax.imshow(render_figure(n, p)); ax.set_title(n, fontsize=9); ax.axis("off")
plt.tight_layout(); plt.show()
CHAR_LICENSE = "Storyforge figur-rig (egen kode)"
''')

md(r'''
## 9. Figurer + VFX-kompositing
Hver figur tegnes og sættes ind i scenens lys: kontaktskygge og kastet skygge væk fra lyskilden, rim-light og light-wrap fra baggrunden, bloom på lamper, farvegradering, vignet og filmkorn. Filmbjælkerne lægges på i videoen.
''')
code(r'''
from PIL import ImageFilter, ImageDraw, ImageOps, ImageChops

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
        bg = Image.open(f"{WORK}/bg/{fname[:-4]}_{BG_VERSION}.png").convert("RGB")
        light = light_dir(bg)
        prompts = [bg_prompt(shot)]
        chars = sorted(enumerate(SHOTS[shot]["chars"]), key=lambda c: -c[1][3])   # store/bagerste først
        for i, (name, pose, x, h) in chars:
            fig = render_figure(name, pose)
            bg = place(bg, fig, x, h * CHAR_SCALE, light)
            prompts.append(f"{name}: {pose}")
        film_finish(bg, shot).save(path)
        lic = bg_lic.get(f"{fname[:-4]}_{BG_VERSION}.png", "") + (" + " + CHAR_LICENSE if SHOTS[shot]["chars"] else "")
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
for _n in ("pipe", "bgpipe"):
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

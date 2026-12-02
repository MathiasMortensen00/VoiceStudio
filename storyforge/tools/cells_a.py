CELLS = []
def md(s): CELLS.append(("markdown", s.strip("\n")))
def code(s): CELLS.append(("code", s.strip("\n")))

md(r'''
# VID-01 · Winter-Over · V3: tegneserie-figurer + synk med din stemme

**Hvad er nyt i V3**
- **Ny stil** (inspireret af korte "fortæller"-videoer, ikke kopieret): flade 2D-tegneseriefigurer med tykke sorte konturer, rundt hvidt ansigt og store runde øjne, sat ind i bløde 3D-baggrunde. Figurerne laves for sig selv og klistres ind i scenen, så de ligner sig selv i hvert billede.
- **Faste figurer**: Du vælger én "modelark"-variant af hver figur (fortælleren, kokken, lægen ...). Alle senere billeder bruger den som reference (IP-Adapter).
- **Synk med din stemme**: Del B lytter til din indtaling (Whisper), finder ud af hvornår du siger hvad, og skifter billede præcis dér. Til sidst klippes videoen sammen med store undertekster, ord for ord.

**Hvis Colab skriver "Sessionen gik ned" eller en celle siger `NameError`:** Colab har glemt opsætningen. Klik i den celle, du var nået til, og vælg menuen **Kørselstid → Kør før**. Så køres alle celler over den igen, og bagefter kører du din celle.

**Før du starter**
1. **Runtime → Change runtime type → T4 GPU → Save**.
2. Læg din indtaling (wav, mp3 eller m4a) i Drive-mappen `Storyforge/VID01/audio/`.
3. Kør cellerne oppefra. Billeder, der allerede findes i Drive, springes over, så du kan bare køre igen, hvis Colab lukker.

**Model-opsætning:** Baggrunde laves med SDXL på gratis Colab (FLUX.1 schnell, hvis du har Colab Pro med Høj RAM), figurer med SDXL + IP-Adapter, og til sidst en VFX-pas (rim-light, light-wrap, bloom, kontaktskygger, farvegradering, filmkorn), så figurerne sidder i scenens lys.

**Modeller og licenser (alle tilladt til kommerciel brug, logges i `prompt_log.csv`)**
FLUX.1 schnell (Apache-2.0) · SDXL base 1.0 (CreativeML Open RAIL++-M) · IP-Adapter Plus SDXL (Apache-2.0) · rembg isnet (MIT/Apache-2.0) · faster-whisper large-v3 (MIT) · paraphrase-multilingual-mpnet (Apache-2.0).
''')

md("## 1. Installér værktøjer (ca. 2-3 min)")
code(r'''
import subprocess, sys
def sh(cmd): return subprocess.run(cmd, shell=True, capture_output=True, text=True)

gpu = sh("nvidia-smi -L").stdout.strip()
if not gpu:
    raise SystemExit("⚠️ Der er ikke valgt et grafikkort. Klik Kørselstid → Skift kørselstidstype → T4 GPU → Gem. "
                     "Kør derefter denne celle igen. (Kan du ikke vælge T4, er dagens gratis GPU-tid brugt.)")
print("Grafikkort:", gpu)

# lås Pillow/numpy, så Colab ikke skal genstarte bagefter
sh('pip freeze | grep -iE "^(pillow|numpy)==" > /content/keep.txt')
r = sh("pip -q install -c /content/keep.txt diffusers bitsandbytes sentencepiece faster-whisper sentence-transformers")
if r.returncode: print(r.stderr[-1500:])
sh("apt-get -qq install -y ffmpeg fonts-dejavu-core")

chk = sh(f"{sys.executable} -c 'import torch; print(torch.cuda.is_available())'").stdout.strip()
if chk != "True":
    print("PyTorch mangler GPU-understøttelse. Installerer den rigtige version (2-4 min) ...")
    sh("pip -q install --force-reinstall torch torchvision --index-url https://download.pytorch.org/whl/cu126")
    chk = sh(f"{sys.executable} -c 'import torch; print(torch.cuda.is_available())'").stdout.strip()
    print("GPU virker nu:", chk)
    raise SystemExit("✅ Rettet. Klik Kørselstid → Genstart session, og brug så Kør før igen (denne celle springer det over næste gang).")
print("✅ Alt klar: PyTorch kan bruge grafikkortet")
''')

md("## 2. Forbind Google Drive")
code(r'''
from google.colab import drive
drive.mount("/content/drive")
import os
ROOT  = "/content/drive/MyDrive/Storyforge/VID01"
OUT   = f"{ROOT}/images_v3"          # færdige billeder (baggrund + figurer)
WORK  = f"{ROOT}/images_v3_parts"    # baggrunde, figur-udklip og modelark
AUDIO = f"{ROOT}/audio"              # læg din indtaling her
for d in (OUT, f"{WORK}/bg", f"{WORK}/chars", f"{WORK}/cast", AUDIO):
    os.makedirs(d, exist_ok=True)
print("Billeder gemmes i:", OUT)
''')

md(r'''
## 3. Indstillinger
Start med testbillederne i `SHOTS_TO_RUN`. Ser de godt ud, så sæt `SHOTS_TO_RUN = "all"` og gerne `VARIANTS = 1` (så tager hele filmen ca. 1,5-2 timer på en gratis T4).
''')
code(r'''
FORMAT = "16:9"         # "16:9" til YouTube, "9:16" til Shorts/TikTok
VARIANTS = 2            # varianter pr. billede
SHOTS_TO_RUN = [3, 10, 25, 33, 45, 73]   # test først, derefter "all"
VOICE_LANG = "en"       # sproget i din indtaling (manuskript v3 er engelsk)
HILITE_WORDS = ["thirteen", "fourteen", "boots", "rope", "whiteout", "fire", "alone", "plate", "plates",
                "bunk", "warm", "wet", "footprints", "tapping", "radio", "headcount", "mast", "appendix", "frostnip"]

if FORMAT == "9:16":
    GEN_W, GEN_H, OUT_W, OUT_H = 768, 1344, 1080, 1920
else:
    GEN_W, GEN_H, OUT_W, OUT_H = 1344, 768, 1920, 1080

BG_MODEL = "sdxl"       # "sdxl" virker på gratis Colab. "flux" er flottere, men kræver Colab Pro med "Høj RAM" (ellers går sessionen ned)
CINEMA_BARS = True      # sorte filmbjælker (2.39:1) i 16:9
CHAR_SCALE = 1.3        # figurernes størrelse i billedet (1.0 = lille, 1.3 = tæt på kameraet som i referencen)
BG_VERSION = "b"        # skift bogstavet for at lave alle baggrunde om (de gamle bliver liggende)
FILM_FX = True          # bloom, rim-light, farvegradering, vignet, filmkorn

# Baggrunde: blockbuster-animationsfilm-look, ALTID uden mennesker (figurerne sættes ind bagefter)
BG_STYLE = ("eye-level camera, realistic human-scale proportions, "
            "film still from a big-budget 3D animated feature film, cinematic lighting, volumetric light rays and haze, "
            "ray-traced reflections on wet and metal surfaces, soft global illumination, deep contact shadows, "
            "physically based materials, rich textures, anamorphic lens, shallow depth of field, subtle lens flare, "
            "dramatic composition with empty space in the foreground, empty scene, no people, no characters")
BG_NEGATIVE = ("ship, boat, giant objects, macro, extreme close-up, low angle, people, person, human, man, woman, character, figure, crowd, silhouette, body, face, hands, "
               "text, letters, watermark, logo, blurry, grainy, photograph, photorealistic, sketch")

# Figurer: flad 2D-tegneserie, samme opskrift for alle
CHAR_STYLE = ("2D cartoon character with a 3D-shaded look, bold thick black outlines, oversized round head, "
              "smooth white face with soft cel shading, huge round expressive eyes with small black pupils, "
              "big open expressive mouth, simple hair shape with a single curl on top, small rounded body, "
              "thin black stick legs and arms, glossy highlights, saturated playful colors, full body visible, "
              "plain pure white background")
CHAR_NEGATIVE = ("3D, render, photorealistic, realistic, scenery, background, floor, shadow, text, watermark, "
                 "cropped, cut off, extra limbs, extra fingers, deformed, blurry, gradient background")

def mood(shot):
    """Lys pr. del af historien (dag 35-219 er polarnat)."""
    if shot in (38, 39):
        return "vintage sepia tones, 1960s"
    if 15 <= shot <= 67:
        return "polar night, pitch black sky, no sun, lit only by warm lamps, muted cold blue palette"
    if 70 <= shot <= 72:
        return "desaturated grey flashback, night storm"
    if shot >= 68:
        return "low warm golden sunrise light"
    return "dim dusk light, muted cold blue palette, warm amber lamp light"

# Efterbehandling af hele billedet i tilbageblik
GREY_SHOTS, SEPIA_SHOTS = {70, 71, 72}, {38, 39}
''')

md(r'''
## 3b. Log ind på Hugging Face (kun til FLUX, én gang)
1. Gratis konto på huggingface.co → åbn huggingface.co/black-forest-labs/FLUX.1-schnell → **Agree and access repository**.
2. huggingface.co/settings/tokens → **Create new token** (Read).
3. Colab: nøgle-ikonet 🔑 → **Add new secret** → navn `HF_TOKEN`, værdi = token, slå "Notebook access" til.
''')
code(r'''
if BG_MODEL == "flux":
    from huggingface_hub import login
    try:
        from google.colab import userdata
        login(token=userdata.get("HF_TOKEN")); print("Logget ind")
    except Exception:
        from huggingface_hub import notebook_login
        notebook_login()
else:
    print("SDXL valgt: login er ikke nødvendigt")
''')

md(r'''
## 4. Figurerne (castet)
Samme beskrivelse bruges hver gang. Ret her, hvis en figur skal se anderledes ud. Kør derefter celle 5 for modelarkene.
''')
code(r'''
CAST = {
    "NARRATOR": "young man with a teal hair curl, red-orange expedition parka with a fur hood and a small headlamp strap, dark trousers",
    "COOK":     "chubby old man with a big grey beard, red knitted wool cap, white apron over a grey sweater",
    "DOCTOR":   "woman with black hair in a bun, round glasses, white doctor's coat over a teal sweater",
    "MECHANIC": "stocky man with a short black beard, green work overalls, yellow beanie",
    "RADIO":    "thin bald man with a big headset around his neck, red hoodie",
    "PILOT":    "pilot with an olive flight suit, aviator cap with goggles on the forehead",
    "TECH":     "young man with blond hair, grey parka, holding a flashlight",
    "CREW":     "crew member with short dark hair, grey parka",
    "CREW_GROUP": None,   # gruppe: laves uden modelark
}
GROUP_DESC = "group of five different cartoon crew members in colorful parkas (mustard, teal, purple, grey, green), standing close together"
''')

md(r'''
## 5. Billedlisten (storyboard)
Hvert billede har:
- `bg`: baggrunden (uden mennesker),
- `chars`: figurer som `(navn, positur/udtryk, x, højde)`. `x` = vandret midte (0 = venstre, 1 = højre), `højde` = andel af billedhøjden,
- `say`: stikordet fra manuskriptet (v3, engelsk), altså de første ord du siger, når billedet skal komme. Notebooken finder præcis dét sted i din indtaling.

`SCRIPT` nederst bestemmer rækkefølgen og genbrug (fx støvlerne igen ved "our records show fourteen"). Ret frit.
''')
code(r'''
SHOTS = {
    # ---------- Akt 1 ----------
    1:  dict(bg="dark station radio room, old radio console glowing amber, headset on the desk, frost on a small window", chars=[], say="the radio told us"),
    2:  dict(bg="long dining table in a dim station mess hall, fourteen chairs, one empty chair at the far end lit by a single lamp",
             chars=[("CREW_GROUP", "standing behind a table, nervous, looking at each other", 0.42, 0.42)], say="thirteen of us stayed behind"),
    3:  dict(bg="wide shot of a narrow entry corridor seen from eye level, along the left wall a low row of small pairs of snow boots on the floor, one warm bulb on the ceiling, the corridor fills the frame",
             chars=[("NARRATOR", "standing, seen from behind, looking down at the boots", 0.5, 0.62)], say="the station engineer"),
    4:  dict(bg="ski-equipped cargo plane taking off from a snow runway, low sun, long shadows, blowing snow",
             chars=[("CREW_GROUP", "waving goodbye, seen from behind", 0.25, 0.3)], say="the last plane left"),
    5:  dict(bg="vast white ice plain, empty pale sky, a fading contrail",
             chars=[("NARRATOR", "standing alone, looking up at the sky", 0.5, 0.28)], say="i stood on the ice"),
    6:  dict(bg="frost-covered fuel drums stacked outside a research station, ice crystals in the air", chars=[], say="jet fuel starts to thicken"),
    7:  dict(bg="hand-drawn ink map of Antarctica on worn paper on a desk, a small red cross marking a spot", chars=[], say="the continent shuts its door"),
    8:  dict(bg="research station on steel stilts with amber-lit windows at dusk, tall radio mast in the distance, snow plain", chars=[], say="thirteen people"),
    9:  dict(bg="small medical bay, examination bed, one warm lamp, medical cabinet",
             chars=[("DOCTOR", "standing, friendly wave", 0.62, 0.6)], say="a doctor"),
    10: dict(bg="cramped station galley kitchen, steam rising from a big pot on the stove, single warm light",
             chars=[("COOK", "stirring a big pot with a ladle, happy", 0.55, 0.62)], say="a cook"),
    11: dict(bg="cramped generator room, pipes, one orange work light",
             chars=[("MECHANIC", "holding a big wrench, proud", 0.45, 0.6)], say="a mechanic"),
    12: dict(bg="frozen storage room, shelves of labelled boxes, frost on everything, one bulb", chars=[], say="food for the whole winter"),
    13: dict(bg="laminated paper sign with three short handwritten lines taped on a metal wall, the first line underlined twice in red, warm lamp beside it, unreadable scribbles", chars=[], say="three rules went up"),
    14: dict(bg="last sliver of sun on a flat horizon, vast ice, orange glow fading to deep blue", chars=[], say="the sun touched the horizon"),
    15: dict(bg="dark small bedroom with a bunk bed, faint glow of a digital clock",
             chars=[("NARRATOR", "sitting on the edge of a bed, tired, wide awake eyes", 0.45, 0.5)], say="your body loses track"),
    16: dict(bg="station corridor lit by very bright white therapy lamps",
             chars=[("CREW_GROUP", "shielding their eyes from bright light", 0.5, 0.5)], say="the doctor put bright lamps"),
    17: dict(bg="medium shot of a low row of fourteen small pairs of snow boots along the base of a corridor wall, one warm bulb, seen from eye level", chars=[], say="i counted the boots"),
    18: dict(bg="galley doorway with steam behind it, warm light",
             chars=[("COOK", "shrugging, unbothered", 0.5, 0.65)], say="the cook shrugged"),
    19: dict(bg="open logbook with handwriting and a pen under a desk lamp, close-up", chars=[], say="i wrote it in the log"),
    20: dict(bg="research station on steel stilts with amber-lit windows under green aurora, cold haze", chars=[], say="the air outside"),
    21: dict(bg="frost-covered metal valve and pipes outside, breath crystals in the air",
             chars=[("NARRATOR", "turning a big valve with both hands, shivering", 0.5, 0.6)], say="bare metal can tear skin"),
    22: dict(bg="analog fuel tank gauge covered in frost, needle, small warm indicator lamp, close-up", chars=[], say="i checked the fuel level"),
    # ---------- Akt 2 ----------
    23: dict(bg="tall radio mast silhouette in darkness, a flagged rope line leading from the station door into the night", chars=[], say="the radio antenna went silent"),
    24: dict(bg="open airlock door, wind-driven snow blowing in, rope tied at the door",
             chars=[("NARRATOR", "holding a rope, leaning into the wind", 0.38, 0.55), ("MECHANIC", "holding the door open, worried", 0.74, 0.55)], say="the mechanic suited up"),
    25: dict(bg="total whiteout blizzard on a flat ice field, no horizon, no shadows, a thin guide rope on short wooden stakes disappearing into white snow, no ship, no boat",
             chars=[("NARRATOR", "clinging to a rope with both hands, scared, leaning into the wind", 0.5, 0.45)], say="the storm came out of nowhere"),
    26: dict(bg="frozen rope with little flags in blowing snow, close-up", chars=[], say="i held the line with both hands"),
    27: dict(bg="a rope pulled taut, disappearing into pure white snow, nobody at the other end", chars=[], say="the rope went tight"),
    28: dict(bg="base of a tall lattice radio mast in blowing snow, the rope ending at the mast, untouched snow without footprints", chars=[], say="when i reached the mast"),
    29: dict(bg="small medical bay, warm lamp",
             chars=[("DOCTOR", "shining a small penlight, concerned", 0.64, 0.6), ("NARRATOR", "sitting, frost on hood, dazed", 0.34, 0.5)], say="the doctor looked at my face"),
    30: dict(bg="dark window with snow outside, faint reflection, station interior",
             chars=[("NARRATOR", "standing at a window, seen from behind", 0.5, 0.6)], say="i didn't tell anyone about the rope"),
    31: dict(bg="red emergency light spinning in a dark station corridor, thin smoke", chars=[], say="the alarm went off"),
    32: dict(bg="smoke pouring from under a metal door, orange fire glow through the gap", chars=[], say="i smelled it before i saw it"),
    33: dict(bg="smoky corridor with orange fire glow at the end",
             chars=[("NARRATOR", "spraying a red fire extinguisher, determined", 0.4, 0.6)], say="i grabbed the extinguisher"),
    34: dict(bg="smoky corridor under red emergency light",
             chars=[("CREW_GROUP", "standing in a row, coughing", 0.42, 0.5), ("DOCTOR", "holding a clipboard, counting", 0.82, 0.55)], say="the doctor counted heads"),
    35: dict(bg="station corridor floor, smoke haze, an empty fire extinguisher on the floor",
             chars=[("NARRATOR", "sitting on the floor, exhausted", 0.5, 0.4)], say="i sat on the floor"),
    36: dict(bg="galley counter, warm light",
             chars=[("CREW", "doubled over holding his stomach, in pain", 0.4, 0.55), ("COOK", "reaching out, worried", 0.7, 0.6)], say="one of the scientists was doubled over"),
    37: dict(bg="small medical bay at night, one lamp, open medical kit, a radio on the shelf", chars=[], say="no evacuation"),
    38: dict(bg="snowbound 1960s Antarctic station hut, warm lamp in the window", chars=[], say="it has happened before"),
    39: dict(bg="1960s field hospital room, lamp, a round mirror on a stand, empty operating table", chars=[], say="so he removed his own appendix"),
    40: dict(bg="bedside at night, single lamp, a doorway in the background",
             chars=[("DOCTOR", "sitting on a stool, watching over someone", 0.38, 0.5), ("NARRATOR", "peeking through a doorway", 0.84, 0.6)], say="the doctor didn't sleep"),
    41: dict(bg="research station on steel stilts with amber-lit windows under the darkest night sky full of stars, tiny warm lights, festive string lights on the railing", chars=[], say="was midwinter"),
    42: dict(bg="station mess hall decorated for a feast, white tablecloths, candles, a small cake",
             chars=[("CREW_GROUP", "cheering, wearing party hats", 0.5, 0.5)], say="every station on the ice celebrates"),
    43: dict(bg="point of view down a long dinner table, plates and candles", chars=[], say="i sat down looked around the table"),
    44: dict(bg="a single untouched full plate at an empty place setting, candle beside it, warm light", chars=[], say="fourteen plates"),
    45: dict(bg="candlelit galley, warm light",
             chars=[("COOK", "smiling with his mouth but sad eyes, holding a plate", 0.5, 0.65)], say="i always set one extra"),
    46: dict(bg="empty decorated table, chairs pushed back, one full plate remaining", chars=[], say="at the end of the night"),
    # ---------- Akt 3 ----------
    47: dict(bg="industrial snow melter machine with a tank gauge showing one third in a utility room, dead indicator lights, frost", chars=[], say="the snow melter stopped"),
    48: dict(bg="vast field of snow and ice under polar night", chars=[], say="you're surrounded by more frozen water"),
    49: dict(bg="workbench with a broken heating element, wires, pliers, spare parts, work lamp",
             chars=[("MECHANIC", "repairing with pliers, focused", 0.5, 0.55)], say="a cracked heating element"),
    50: dict(bg="station galley with a doorway",
             chars=[("CREW_GROUP", "applauding, happy", 0.4, 0.5), ("NARRATOR", "standing in a doorway, embarrassed", 0.84, 0.6)], say="the crew clapped"),
    51: dict(bg="station mess hall in cold blue light, chairs far apart",
             chars=[("CREW_GROUP", "standing far apart, grumpy, arms crossed", 0.5, 0.45)], say="researchers have a name"),
    52: dict(bg="empty coffee tin on a galley counter, close-up", chars=[], say="the last of the good coffee"),
    53: dict(bg="corner of a dim mess hall, a single table",
             chars=[("CREW", "eating alone, back turned", 0.5, 0.5)], say="a man chewing too loud"),
    54: dict(bg="silent dinner table with bowls, dim light",
             chars=[("CREW_GROUP", "eating silently, looking down", 0.5, 0.45)], say="dinner went silent"),
    55: dict(bg="logbook page with handwriting, close-up, desk lamp", chars=[], say="my own handwriting"),
    56: dict(bg="medium shot of a low row of small pairs of snow boots along a corridor wall, one pair wet with a small pool of meltwater on the floor reflecting a warm bulb, seen from eye level", chars=[], say="one pair was wet"),
    57: dict(bg="airlock control panel with small green indicator lights", chars=[], say="i checked the door log"),
    58: dict(bg="wide shot of a narrow corridor seen from eye level, a low row of small pairs of snow boots along the wall, one warm bulb, the corridor fills the frame",
             chars=[("COOK", "seen from behind, staring at the boots, worried", 0.5, 0.62)], say="the cook stared at those boots"),
    59: dict(bg="dark entry corridor, one warm bulb left on above the door", chars=[], say="i left a light on"),
    60: dict(bg="dark station corridor, crossing flashlight beams",
             chars=[("NARRATOR", "searching with a flashlight, scared", 0.35, 0.6), ("MECHANIC", "searching with a flashlight", 0.7, 0.6)], say="we searched the station in pairs"),
    61: dict(bg="dusty storage room lit only by a flashlight beam, cold metal shelves", chars=[], say="dust cold metal"),
    62: dict(bg="sleeping quarters with many bunks in shadow, one extra bunk in the corner, neatly made", chars=[], say="i passed the sleeping quarters"),
    63: dict(bg="bunk with a pillow and the blanket folded back, close-up",
             chars=[("NARRATOR", "touching a pillow, shocked", 0.5, 0.55)], say="i touched the pillow"),
    64: dict(bg="metal wall panel with faint frost, close-up", chars=[], say="from behind the wall"),
    65: dict(bg="station radio room, glowing console",
             chars=[("RADIO", "wearing a headset, talking into a microphone", 0.4, 0.55), ("NARRATOR", "standing behind, listening", 0.76, 0.6)], say="routine radio call"),
    67: dict(bg="radio room door swinging shut, empty chair at the table", chars=[], say="the cook got up and left"),
    68: dict(bg="thin line of golden sunlight on the horizon over vast ice",
             chars=[("CREW_GROUP", "standing in a row wrapped in parkas, seen from behind, looking at the sunrise", 0.5, 0.35)], say="the sun came back"),
    69: dict(bg="galley table at night, one lamp",
             chars=[("COOK", "sitting, telling a story, serious", 0.34, 0.5), ("NARRATOR", "sitting, listening", 0.68, 0.5)], say="the cook told me"),
    70: dict(bg="snowstorm at night outside a research station",
             chars=[("TECH", "walking into a storm with a flashlight, seen from behind", 0.5, 0.45)], say="a young radio technician"),
    71: dict(bg="tall lattice radio mast in a storm, a small red light at the top", chars=[], say="he made it to the mast"),
    72: dict(bg="empty rope line in a storm at night",
             chars=[("CREW_GROUP", "searching with flashlights", 0.5, 0.4)], say="they searched for days"),
    73: dict(bg="wide shot of a narrow corridor seen from eye level, a low row of small pairs of snow boots along the wall, one warm bulb, the corridor fills the frame",
             chars=[("COOK", "placing an old pair of boots at the end of a row, sad", 0.62, 0.6)], say="the boots by the door are his"),
    75: dict(bg="deep footprints in fresh snow leading straight to a station door, none leading away, low morning sun", chars=[], say="there were footprints"),
    76: dict(bg="medium shot of a low row of small pairs of dry snow boots along a corridor wall, warm morning light, seen from eye level", chars=[], say="i counted the boots out loud"),
    77: dict(bg="a bunk with the blanket tucked tight, morning light", chars=[], say="the fourteenth bunk was made"),
    78: dict(bg="breakfast table with thirteen plates, golden light through the window",
             chars=[("CREW_GROUP", "eating breakfast, relieved", 0.5, 0.45)], say="the cook set thirteen plates"),
    79: dict(bg="ski-equipped cargo plane landing low over the ice, golden sunlight", chars=[], say="the plane came in low"),
    80: dict(bg="cargo plane parked on the ice, station in the distance, golden light",
             chars=[("PILOT", "holding a clipboard, cheerful", 0.34, 0.6), ("NARRATOR", "looking back over his shoulder", 0.7, 0.6)], say="the pilot climbed down"),
    81: dict(bg="research station on steel stilts in golden sunrise, footprints leading to the warm-lit door", chars=[], say="thirteen of us stayed behind i said"),
}

CUE_OF = {k: v['say'] for k, v in SHOTS.items()}
# Rækkefølgen i videoen + stikordet fra manuskriptet, hvor billedet skal komme.
# Stikordet er de første ord, du siger ved billedet (små bogstaver, uden tal og tegn).
ORDER = [2, 1] + list(range(3, 52)) + [53, 52] + list(range(54, 66))      # rækkefølgen som i manuskriptet
SCRIPT = [(2, None)] + [(s, CUE_OF[s]) for s in ORDER[1:]] + \
         [(17, "our records show fourteen")] + [(s, CUE_OF[s]) for s in range(67, 74)] + \
         [(64, "the tapping"), (27, "the rope going tight"), (13, "the rule underlined twice")] + \
         [(s, CUE_OF[s]) for s in range(75, 82)]
SEQUENCE = [s for s, _ in SCRIPT]
print(len(SHOTS), "billeder,", len(SEQUENCE), "klip i videoen")
''')

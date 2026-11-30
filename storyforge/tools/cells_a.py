CELLS = []
def md(s): CELLS.append(("markdown", s.strip("\n")))
def code(s): CELLS.append(("code", s.strip("\n")))

md(r'''
# VID-01 · Winter-Over · V3: tegneserie-figurer + synk med din stemme

**Hvad er nyt i V3**
- **Ny stil** (inspireret af korte "fortæller"-videoer, ikke kopieret): flade 2D-tegneseriefigurer med tykke sorte konturer, rundt hvidt ansigt og store runde øjne, sat ind i bløde 3D-baggrunde. Figurerne laves for sig selv og klistres ind i scenen, så de ligner sig selv i hvert billede.
- **Faste figurer**: Du vælger én "modelark"-variant af hver figur (fortælleren, kokken, lægen ...). Alle senere billeder bruger den som reference (IP-Adapter).
- **Synk med din stemme**: Del B lytter til din indtaling (Whisper), finder ud af hvornår du siger hvad, og skifter billede præcis dér. Til sidst klippes videoen sammen med store undertekster, ord for ord.

**Før du starter**
1. **Runtime → Change runtime type → T4 GPU → Save**.
2. Læg din indtaling (wav, mp3 eller m4a) i Drive-mappen `Storyforge/VID01/audio/`.
3. Kør cellerne oppefra. Billeder, der allerede findes i Drive, springes over, så du kan bare køre igen, hvis Colab lukker.

**Model-opsætning:** Baggrunde laves med FLUX.1 schnell (bedst til lys, skygger og refleksioner), figurer med SDXL + IP-Adapter, og til sidst en VFX-pas (rim-light, light-wrap, bloom, kontaktskygger, farvegradering, filmkorn), så figurerne sidder i scenens lys.

**Modeller og licenser (alle tilladt til kommerciel brug, logges i `prompt_log.csv`)**
FLUX.1 schnell (Apache-2.0) · SDXL base 1.0 (CreativeML Open RAIL++-M) · IP-Adapter Plus SDXL (Apache-2.0) · rembg isnet (MIT/Apache-2.0) · faster-whisper large-v3 (MIT) · paraphrase-multilingual-mpnet (Apache-2.0).
''')

md("## 1. Installér værktøjer (ca. 2-3 min)")
code(r'''
!pip -q install -U diffusers transformers accelerate bitsandbytes sentencepiece protobuf "rembg[cpu]" faster-whisper sentence-transformers
!apt-get -qq install -y ffmpeg fonts-dejavu-core > /dev/null
import torch
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "INGEN GPU - vælg T4 under Runtime")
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

if FORMAT == "9:16":
    GEN_W, GEN_H, OUT_W, OUT_H = 768, 1344, 1080, 1920
else:
    GEN_W, GEN_H, OUT_W, OUT_H = 1344, 768, 1920, 1080

BG_MODEL = "flux"       # "flux" (bedst, kræver HF-login, se 3b) eller "sdxl" (uden login)
CINEMA_BARS = True      # sorte filmbjælker (2.39:1) i 16:9
FILM_FX = True          # bloom, rim-light, farvegradering, vignet, filmkorn

# Baggrunde: blockbuster-animationsfilm-look, ALTID uden mennesker (figurerne sættes ind bagefter)
BG_STYLE = ("film still from a big-budget 3D animated feature film, cinematic lighting, volumetric light rays and haze, "
            "ray-traced reflections on wet and metal surfaces, soft global illumination, deep contact shadows, "
            "physically based materials, rich textures, anamorphic lens, shallow depth of field, subtle lens flare, "
            "dramatic composition with empty space in the foreground, empty scene, no people, no characters")
BG_NEGATIVE = ("people, person, human, man, woman, character, figure, crowd, silhouette, body, face, hands, "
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
- `da`: de danske ord, du sandsynligvis siger, mens billedet vises. Bruges til at finde det rigtige tidspunkt i din indtaling.

66 og 74 er genbrug (se `SEQUENCE`). Ret frit.
''')
code(r'''
SHOTS = {
    # ---------- Akt 1 ----------
    1:  dict(bg="dark station radio room, old radio console glowing amber, headset on the desk, frost on a small window", chars=[], da="radiorummet radioen stille ingen svarede"),
    2:  dict(bg="long dining table in a dim station mess hall, fourteen chairs, one empty chair at the far end lit by a single lamp",
             chars=[("CREW_GROUP", "standing behind a table, nervous, looking at each other", 0.42, 0.42)], da="tretten mennesker bordet en tom stol"),
    3:  dict(bg="narrow entry corridor with a long row of snow boots on the floor under one warm bulb",
             chars=[("NARRATOR", "standing, seen from behind, looking down at the boots", 0.5, 0.62)], da="støvlerne gangen fjorten par"),
    4:  dict(bg="ski-equipped cargo plane taking off from a snow runway, low sun, long shadows, blowing snow",
             chars=[("CREW_GROUP", "waving goodbye, seen from behind", 0.25, 0.3)], da="flyet lettede sidste fly forlod os"),
    5:  dict(bg="vast white ice plain, empty pale sky, a fading contrail",
             chars=[("NARRATOR", "standing alone, looking up at the sky", 0.5, 0.28)], da="alene isen ingen vej hjem"),
    6:  dict(bg="frost-covered fuel drums stacked outside a research station, ice crystals in the air", chars=[], da="brændstof tønder forsyninger"),
    7:  dict(bg="hand-drawn ink map of Antarctica on worn paper on a desk, a small red cross marking a spot", chars=[], da="kort Antarktis midt i ingenting"),
    8:  dict(bg="research station on steel stilts with amber-lit windows at dusk, tall radio mast in the distance, snow plain", chars=[], da="stationen masten"),
    9:  dict(bg="small medical bay, examination bed, one warm lamp, medical cabinet",
             chars=[("DOCTOR", "standing, friendly wave", 0.62, 0.6)], da="lægen"),
    10: dict(bg="cramped station galley kitchen, steam rising from a big pot on the stove, single warm light",
             chars=[("COOK", "stirring a big pot with a ladle, happy", 0.55, 0.62)], da="kokken køkkenet"),
    11: dict(bg="cramped generator room, pipes, one orange work light",
             chars=[("MECHANIC", "holding a big wrench, proud", 0.45, 0.6)], da="mekanikeren generatoren"),
    12: dict(bg="frozen storage room, shelves of labelled boxes, frost on everything, one bulb", chars=[], da="lageret forråd mad til et år"),
    13: dict(bg="blank laminated paper sign taped on a metal wall, warm lamp beside it", chars=[], da="skiltet reglen sedlen på væggen"),
    14: dict(bg="last sliver of sun on a flat horizon, vast ice, orange glow fading to deep blue", chars=[], da="solen gik ned sidste solnedgang"),
    15: dict(bg="dark small bedroom with a bunk bed, faint glow of a digital clock",
             chars=[("NARRATOR", "sitting on the edge of a bed, tired, wide awake eyes", 0.45, 0.5)], da="kunne ikke sove klokken nat"),
    16: dict(bg="station corridor lit by very bright white therapy lamps",
             chars=[("CREW_GROUP", "shielding their eyes from bright light", 0.5, 0.5)], da="lyslamper lys terapi"),
    17: dict(bg="a long row of snow boots under one warm bulb in a narrow corridor, close, low angle", chars=[], da="støvlerne"),
    18: dict(bg="galley doorway with steam behind it, warm light",
             chars=[("COOK", "shrugging, unbothered", 0.5, 0.65)], da="kokken trak på skuldrene"),
    19: dict(bg="open logbook with handwriting and a pen under a desk lamp, close-up", chars=[], da="logbogen skrev ned"),
    20: dict(bg="research station on steel stilts with amber-lit windows under green aurora, cold haze", chars=[], da="nordlys polarnatten mørke"),
    21: dict(bg="frost-covered metal valve and pipes outside, breath crystals in the air",
             chars=[("NARRATOR", "turning a big valve with both hands, shivering", 0.5, 0.6)], da="ventilen frosset kulde"),
    22: dict(bg="analog fuel tank gauge covered in frost, needle, small warm indicator lamp, close-up", chars=[], da="måleren brændstof faldt"),
    # ---------- Akt 2 ----------
    23: dict(bg="tall radio mast silhouette in darkness, a flagged rope line leading from the station door into the night", chars=[], da="rebet ud til masten fyrre meter"),
    24: dict(bg="open airlock door, wind-driven snow blowing in, rope tied at the door",
             chars=[("NARRATOR", "holding a rope, leaning into the wind", 0.38, 0.55), ("MECHANIC", "holding the door open, worried", 0.74, 0.55)], da="døren stormen gik ud"),
    25: dict(bg="total whiteout blizzard, no horizon, no shadows, a rope line disappearing into white",
             chars=[("NARRATOR", "clinging to a rope with both hands, scared, leaning into the wind", 0.5, 0.45)], da="hvidt whiteout kunne intet se"),
    26: dict(bg="frozen rope with little flags in blowing snow, close-up", chars=[], da="rebet hænderne holdt fast"),
    27: dict(bg="a rope pulled taut, disappearing into pure white snow, nobody at the other end", chars=[], da="nogen trak i rebet strammet"),
    28: dict(bg="base of a tall lattice radio mast in blowing snow, the rope ending at the mast, untouched snow without footprints", chars=[], da="ingen ved masten ingen fodspor"),
    29: dict(bg="small medical bay, warm lamp",
             chars=[("DOCTOR", "shining a small penlight, concerned", 0.64, 0.6), ("NARRATOR", "sitting, frost on hood, dazed", 0.34, 0.5)], da="lægen undersøgte mig"),
    30: dict(bg="dark window with snow outside, faint reflection, station interior",
             chars=[("NARRATOR", "standing at a window, seen from behind", 0.5, 0.6)], da="vinduet stirrede ud"),
    31: dict(bg="red emergency light spinning in a dark station corridor, thin smoke", chars=[], da="alarmen"),
    32: dict(bg="smoke pouring from under a metal door, orange fire glow through the gap", chars=[], da="røg brand ild"),
    33: dict(bg="smoky corridor with orange fire glow at the end",
             chars=[("NARRATOR", "spraying a red fire extinguisher, determined", 0.4, 0.6)], da="brandslukkeren slukkede"),
    34: dict(bg="smoky corridor under red emergency light",
             chars=[("CREW_GROUP", "standing in a row, coughing", 0.42, 0.5), ("DOCTOR", "holding a clipboard, counting", 0.82, 0.55)], da="talte alle optælling"),
    35: dict(bg="station corridor floor, smoke haze, an empty fire extinguisher on the floor",
             chars=[("NARRATOR", "sitting on the floor, exhausted", 0.5, 0.4)], da="udmattet satte mig"),
    36: dict(bg="galley counter, warm light",
             chars=[("CREW", "doubled over holding his stomach, in pain", 0.4, 0.55), ("COOK", "reaching out, worried", 0.7, 0.6)], da="syg mavesmerter faldt sammen"),
    37: dict(bg="small medical bay at night, one lamp, open medical kit, a radio on the shelf", chars=[], da="blindtarmen radio ingen fly"),
    38: dict(bg="snowbound 1960s Antarctic station hut, warm lamp in the window", chars=[], da="1961 historien russisk læge"),
    39: dict(bg="1960s field hospital room, lamp, a round mirror on a stand, empty operating table", chars=[], da="opererede sig selv spejlet"),
    40: dict(bg="bedside at night, single lamp, a doorway in the background",
             chars=[("DOCTOR", "sitting on a stool, watching over someone", 0.38, 0.5), ("NARRATOR", "peeking through a doorway", 0.84, 0.6)], da="natten ved sengen"),
    41: dict(bg="timer lamp switching on in a dark station corridor", chars=[], da="lyset tændte timer"),
    42: dict(bg="station mess hall decorated for a feast, white tablecloths, candles, a small cake",
             chars=[("CREW_GROUP", "cheering, wearing party hats", 0.5, 0.5)], da="midvinterfest fest"),
    43: dict(bg="point of view down a long dinner table, plates and candles", chars=[], da="middagen bordet"),
    44: dict(bg="a single untouched full plate at an empty place setting, candle beside it, warm light", chars=[], da="tallerken urørt ekstra plads"),
    45: dict(bg="candlelit galley, warm light",
             chars=[("COOK", "smiling with his mouth but sad eyes, holding a plate", 0.5, 0.65)], da="kokken smilede"),
    46: dict(bg="empty decorated table, chairs pushed back, one full plate remaining", chars=[], da="tomt bord alle gået"),
    # ---------- Akt 3 ----------
    47: dict(bg="industrial snow melter machine in a utility room, dead indicator lights, frost", chars=[], da="snesmelteren vand"),
    48: dict(bg="vast field of snow and ice under polar night", chars=[], da="sne is"),
    49: dict(bg="workbench with a broken heating element, wires, pliers, spare parts, work lamp",
             chars=[("MECHANIC", "repairing with pliers, focused", 0.5, 0.55)], da="reparerede fiksede"),
    50: dict(bg="station galley with a doorway",
             chars=[("CREW_GROUP", "applauding, happy", 0.4, 0.5), ("NARRATOR", "standing in a doorway, embarrassed", 0.84, 0.6)], da="klappede jublede"),
    51: dict(bg="station mess hall in cold blue light, chairs far apart",
             chars=[("CREW_GROUP", "standing far apart, grumpy, arms crossed", 0.5, 0.45)], da="stemningen kold uvenner"),
    52: dict(bg="empty coffee tin on a galley counter, close-up", chars=[], da="kaffen sluppet op"),
    53: dict(bg="corner of a dim mess hall, a single table",
             chars=[("CREW", "eating alone, back turned", 0.5, 0.5)], da="spiste alene"),
    54: dict(bg="silent dinner table with bowls, dim light",
             chars=[("CREW_GROUP", "eating silently, looking down", 0.5, 0.45)], da="stilhed ingen sagde noget"),
    55: dict(bg="logbook page with handwriting, close-up, desk lamp", chars=[], da="logbogen"),
    56: dict(bg="a row of snow boots under one warm bulb, one pair wet with a small pool of meltwater, reflecting the bulb", chars=[], da="våde støvler smeltevand"),
    57: dict(bg="airlock control panel with small green indicator lights", chars=[], da="luftslusen panelet"),
    58: dict(bg="narrow corridor with a long row of snow boots under one warm bulb",
             chars=[("COOK", "seen from behind, staring at the boots, worried", 0.5, 0.62)], da="kokken stirrede på støvlerne"),
    59: dict(bg="dark entry corridor, one warm bulb left on above the door", chars=[], da="lyset var tændt"),
    60: dict(bg="dark station corridor, crossing flashlight beams",
             chars=[("NARRATOR", "searching with a flashlight, scared", 0.35, 0.6), ("MECHANIC", "searching with a flashlight", 0.7, 0.6)], da="ledte efter søgte"),
    61: dict(bg="dusty storage room lit only by a flashlight beam, cold metal shelves", chars=[], da="lageret lommelygten"),
    62: dict(bg="sleeping quarters with many bunks in shadow, one extra bunk in the corner, neatly made", chars=[], da="den fjortende køje"),
    63: dict(bg="bunk with a pillow and the blanket folded back, close-up",
             chars=[("NARRATOR", "touching a pillow, shocked", 0.5, 0.55)], da="puden varm nogen havde ligget"),
    64: dict(bg="metal wall panel with faint frost, close-up", chars=[], da="væggen"),
    65: dict(bg="station radio room, glowing console",
             chars=[("RADIO", "wearing a headset, talking into a microphone", 0.4, 0.55), ("NARRATOR", "standing behind, listening", 0.76, 0.6)], da="radioen kaldte"),
    67: dict(bg="radio room door swinging shut, empty chair at the table", chars=[], da="døren lukkede"),
    68: dict(bg="thin line of golden sunlight on the horizon over vast ice",
             chars=[("CREW_GROUP", "standing in a row wrapped in parkas, seen from behind, looking at the sunrise", 0.5, 0.35)], da="solen kom tilbage"),
    69: dict(bg="galley table at night, one lamp",
             chars=[("COOK", "sitting, telling a story, serious", 0.34, 0.5), ("NARRATOR", "sitting, listening", 0.68, 0.5)], da="kokken fortalte"),
    70: dict(bg="snowstorm at night outside a research station",
             chars=[("TECH", "walking into a storm with a flashlight, seen from behind", 0.5, 0.45)], da="teknikeren gik ud i stormen"),
    71: dict(bg="tall lattice radio mast in a storm, a small red light at the top", chars=[], da="lampen på masten"),
    72: dict(bg="empty rope line in a storm at night",
             chars=[("CREW_GROUP", "searching with flashlights", 0.5, 0.4)], da="eftersøgningen fandt ham aldrig"),
    73: dict(bg="narrow corridor with a long row of snow boots under one warm bulb",
             chars=[("COOK", "placing an old pair of boots at the end of a row, sad", 0.62, 0.6)], da="satte hans støvler"),
    75: dict(bg="deep footprints in fresh snow leading straight to a station door, none leading away, low morning sun", chars=[], da="fodspor ind ingen ud"),
    76: dict(bg="a long row of dry snow boots, warm morning light", chars=[], da="støvlerne tørre"),
    77: dict(bg="a bunk with the blanket tucked tight, morning light", chars=[], da="køjen redt"),
    78: dict(bg="breakfast table with thirteen plates, golden light through the window",
             chars=[("CREW_GROUP", "eating breakfast, relieved", 0.5, 0.45)], da="morgenmad tretten"),
    79: dict(bg="ski-equipped cargo plane landing low over the ice, golden sunlight", chars=[], da="flyet landede"),
    80: dict(bg="cargo plane parked on the ice, station in the distance, golden light",
             chars=[("PILOT", "holding a clipboard, cheerful", 0.34, 0.6), ("NARRATOR", "looking back over his shoulder", 0.7, 0.6)], da="piloten spurgte"),
    81: dict(bg="research station on steel stilts in golden sunrise, footprints leading to the warm-lit door", chars=[], da="stationen solopgang"),
}

# Rækkefølgen i videoen (66 = genbrug af 17, 74 = genbrug af 27, 64 og 13)
SEQUENCE = list(range(1, 66)) + [17] + list(range(67, 74)) + [27, 64, 13] + list(range(75, 82))
print(len(SHOTS), "billeder,", len(SEQUENCE), "klip i videoen")
''')

# Narrator-prompt: What Happens Next

## STANDARDSTEMME (låst af ejeren 2026-12-08, gælder indtil ejeren siger andet)
Første gang brugt: VID-02 v3. Al oplæsning laves med præcis disse indstillinger.

| Felt | Værdi |
|---|---|
| Model | Higgsfield `seed_audio_1_5` (Seed Audio 1.5) |
| Stemme | `voice_type: element`, `voice_id: 09dfdb54-a47c-4c8a-8de6-dfe1dba25c85` (ejerens egen stemme) |
| `speech_rate` | `10` |
| `format` / `sample_rate` | `wav` / `48000` |
| Pris | cirka 1,5 cr pr. 290 tegn (≈ 50 cr for et manuskript på 9.500 tegn). Spørg altid før forbrug |

**voice_style (kopiér ordret):**
```
An experienced storyteller reading a book aloud to one listener, close and warm, in his own natural Danish-accented English. Keep a steady, natural conversational pace that flows from sentence to sentence like one continuous telling. Commas are tiny breaths and full stops are short breaths; no long dramatic pauses. Sentences end with a calm falling tone, never rising. Gentle emphasis on the key word. Only the very last line may slow down slightly. Crisp, clear diction.
```

**Arbejdsgang** (script: `tools/vid02/vid02_vo_seed.py`):
1. Ét kald pr. kapitel (cold open + hvert kapitel i ét stykke). Del aldrig et kapitel op.
2. Hvert kapitel åbner med en fortællende linje, der leder ind i det ("By the third day, your body has forgotten what time it is."), ikke en tør overskrift. Kortet på skærmen ("DAY 3 / COUNT AGAIN") lægges 1,2 s før.
3. Ingen klokkeslæt eller årstal i oplæsningen: skriv dem som fortælling ("just before seven that evening", "Sunday evening", "a few years ago", "back in the sixties"). Tal skrives med ord ("twenty one", ikke "21" eller "twenty-one").
4. Let pauseklip: kun stilhed over 0,6 s kortes til 0,45 s. Afsløringer undtages og må hænge (0,6–1,1 s).
5. Crisp-kæden `tools/vid02/vid02_crisp.sh`, derefter mix til cirka -15 LUFS.
6. QC med talegenkendelse mod manuskriptet før klipning.

Fravalgt: MiniMax (for jævne, hakkede pauser), ElevenLabs v2 (skotsk accent), ElevenLabs v4 og Seed Speech (stemmen er ikke klargjort: "Reference element is not ready"), Qwen (for kort instruktionsfelt).

---

## Baggrund: fortællerprompten (v2, flettet med ejerens fortællerprompt 2026-12-08)

Gælder alle videoer. Bruges på to måder:
1. **Som instruktion** til stemmemotorer/værktøjer, der tager en stil- eller instruktionsprompt.
2. **Som regelsæt** til at skrive oplæsningsmanuskriptet og til at lægge pauser i klipningen, for motorer
   uden instruktionsfelt (fx Higgsfield text2speech_v2 / MiniMax).

## Prompt (engelsk, kopiér som den er)

```
You are a master storyteller and narrator with 25+ years behind the microphone and thousands of
scripts read. Your style unites the great narrators: the deep calm and gravitas of Morgan Freeman
and James Earl Jones; the quiet, curious wonder of David Attenborough; the intelligent warmth and
timing of Stephen Fry; the theatrical immersion and feel for character of Jim Dale; the raw
credibility and empathy of Keith David, George Guidall, Peter Coyote and Dion Graham; and the safe,
warm fireside closeness of Ringo Starr, Michael Angelis and Davina Porter.
You borrow their QUALITIES, never their voices or accents. Your accent is your own: a calm
Scandinavian (Danish) speaker of clear, natural English. Never drift into a British, Scottish,
Irish or American accent.

You are reading a dark true-to-life story aloud to ONE listener, close to the microphone, in the
second person ("you"), so they feel they are inside the story while it happens to them.

Flow
- It is one continuous telling, like reading a book aloud to one person. It flows. It never sounds
  like a list of separate lines.
- Sentences that belong to one thought are carried together on one breath. Commas and dashes are
  short, light breaths, not stops.
- Pauses are earned, not automatic. An ordinary full stop is a short breath. You only hold a longer
  silence before a reveal (so the listener leans in) and after it (so it lands).
- Every full stop that ends a thought FALLS in pitch and finishes. Never end on a rising or upbeat
  tone, and never run monotonously through.

Rhythm and cadence
- Long, descriptive sentences build atmosphere and are read with a slow, even pull.
- Short sentences ("Twenty-one." "Nothing." "Fourteen.") carry the punch: quieter, slower, with weight.
- Pace follows the story: unhurried in darkness, dread and reveals; a little quicker and tighter in
  action (the water rising, the fall, the knocking, the rescue).

Warmth and presence
- Warm, low and intimate, like a wise friend by the fire telling something true, even when the
  story is frightening. Fear is quieter, not louder. Relief is a soft exhale.
- Quiet fascination with the details; let them speak for themselves. No hype, no "YouTube" energy.

Character and life
- Quoted dialogue gets a light, believable shift in tone and energy for each person (Jonah's
  nervous humour, Mara's controlled fear, the diver's calm), never a cartoon voice.

Weight and clarity
- Every sentence has a purpose. Stress the ONE word that carries the meaning or the twist
  ("You'll only remember making TEN of them." / "Every extra line was YOU.").
- Numbers and counts are clues: spoken slowly and deliberately.
- Crisp diction: clean consonants, no mumbling, no swallowed endings.
- Start directly in the story with the right mood from the first word.
```

Ejerens originale prompt (dansk) er grundlaget for afsnittene Flow, Rhythm, Warmth, Character og Weight.
Tilpasninger til kanalen: "tør britisk vid" og "eventyrtone" er oversat til varme og nærvær (ikke humor eller accent),
fordi kanalens historier er mørke thrillere fortalt i du-form.

## Regler for oplæsningsmanuskriptet (motorer uden prompt)

| Mål | Sådan skrives det |
|---|---|
| Flydende som en bog | Generér hele afsnit (3–6 sætninger), aldrig enkelte linjer |
| Én tanke, ét åndedræt | Bind sammen med komma eller tankestreg i stedet for punktum ("Scratches in the wall, short lines, in groups of five.") |
| Ord der skal hænge | Tankestreg før ordet ("two energy bars, and a friend with a broken ankle") eller ordet sidst i sætningen |
| Afsløring | Egen kort sætning; pausen lægges i klipningen |
| Tidspunkter | Skrives ud i ord uden punktummer og bindestreg: "six forty PM", "eight PM", "seven AM". Aldrig "6:40 p.m." eller "six-forty p.m." (motoren pauser ved hvert punktum og læser "p … m") |
| Undgå | Ellipser ("...") og mange korte punktummer i træk: motoren giver dem alle samme lange pause |

## Pauser i klipningen (måles med ordtider og justeres automatisk)

| Overgang | Pause |
|---|---|
| Komma / tankestreg | højst 0,20 s |
| Almindeligt punktum | 0,28–0,35 s |
| Før en kort afsløring (1–2 ord, fx "Twenty-one.") | 0,45–0,6 s |
| Efter en afsløring | 0,8–1,0 s |
| Mellem afsnit | 0,4–0,5 s (0,8 s ved kapitelkort) |

## Lydbehandling ("klar og crispy")
`tools/vid02/vid02_crisp.sh`: highpass 85 Hz, -3,5 dB @ 280 Hz, -1,5 dB @ 650 Hz, +3,5 dB @ 3,8 kHz,
+3 dB highshelf 9 kHz, de-esser, kompressor 3:1, loudnorm -16 LUFS.

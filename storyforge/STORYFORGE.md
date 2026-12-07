# PROJECT STORYFORGE: guide og hukommelse

Denne fil er projektets hukommelse. Claude starter fra den, når I fortsætter i
chatten eller i en ny chat. Den ligger to steder, og de skal være ens:
- Google Drive: `Storyforge/STORYFORGE.md`
- GitHub: `mathiasmortensen00/voicestudio`, branch `claude/storyforge-images-voice-sync-5mmzd9`, mappen `storyforge/`

## Sådan fortsætter du med Claude
Skriv for eksempel: *"Fortsæt STORYFORGE: VID01 er færdig, lav VID02"*.
Claude gør så følgende:
1. Læser denne fil fra Drive (og fra branchen).
2. Læser storyboard og manuskript for den næste video i `Storyforge/STORYBOARD`.
3. Laver `VID0X_billeder_colab_V3.ipynb` ud fra skabelonen i `storyforge/tools/`, så stil, figurer og synk er de samme som før.
4. Opdaterer **Status** nederst i denne fil.

> **Det mangler Claude:** Storyboardet og manuskripterne til serien ligger ikke i Drive.
> Claude kan ikke se filer, der kun ligger i et claude.ai-projekt. Læg dem i `Storyforge/STORYBOARD/`:
> én fil med serieoversigten (VID01, VID02 ... med titel og kort resumé) og ét manuskript pr. video.
> Google Doc, .txt eller .md virker alle.

## Mappestruktur i Google Drive
```
Storyforge/
├── STORYFORGE.md                   ← denne fil (hukommelse + guide)
├── STORYBOARD/                     ← DU lægger: serieoversigt + manuskript pr. video
│   ├── serie.md
│   └── VID01_manuskript.txt
├── VID01/
│   ├── VID01_billeder_colab_V3.ipynb  ← notebooken (åbn med Colab)
│   ├── audio/                      ← DU lægger: din indtaling (.m4a/.mp3/.wav)
│   │   └── transcript.json         ← laves automatisk (Whisper)
│   ├── images/  images_v2/         ← gamle versioner (rør dem ikke)
│   ├── images_v3/                  ← færdige billeder + prompt_log.csv (licenser)
│   ├── images_v3_parts/            ← baggrunde, figur-udklip, modelark (cast/)
│   ├── timeline.csv                ← hvilket billede hvornår (kan rettes i hånden)
│   ├── chapters.txt                ← YouTube-kapitler
│   ├── VID01_metadata.md           ← titel, beskrivelse, tags
│   └── VID01_v3_final.mp4          ← DEN FÆRDIGE VIDEO
└── VID02/ ...                      ← samme opbygning
```

## Arbejdsgang pr. video
1. **Manuskript** → `STORYBOARD/VID0X_manuskript.txt`.
2. **Indtal** manuskriptet med din telefon (Diktafon eller Voice Memos) i et stille rum med telefonen 20 cm fra munden. Upload filen til `VID0X/audio/`. VoiceStudio er ikke nødvendigt.
3. **Åbn notebooken** i Colab → Runtime → T4 GPU.
4. **Del A (billeder):** Kør cellerne. Kør først testbillederne, vælg modelark i `CAST_PICK`, og sæt så `SHOTS_TO_RUN = "all"` og `VARIANTS = 1`.
5. **Del B (video):** Celle 11-15 lytter til din stemme, synker billederne til det, du siger, og laver `VID0X_v3_final.mp4`.
6. Rammer et billede forkert i tid, så tilføj en linje i `CUES` (celle 12), og kør celle 12-13 igen.
7. Skriv til Claude: *"VID0X færdig"* (+ evt. hvad der skal være anderledes næste gang). Claude opdaterer status.

## Stil (fælles for hele serien)
- **Figurer (valgt af ejeren 2026-12-07):** Tegneseriefigurer med tykke sorte konturer, hudfarvet ansigt, rigtigt hår, lille næse og store runde udtryksfulde øjne, sat ind i filmiske 3D-baggrunde. Ikke længere runde hvide hoveder. Blandet hold af mænd og kvinder.
- **Higgsfield figurark (brug som `image_references`, nano_banana_2):**
  | Figur | Køn | Job-id |
  |---|---|---|
  | Ingeniøren (fortæller, rød parka) | mand | b3ead28c-a689-43d1-8a15-2d17cdc98db5 |
  | Kokken (gråt skæg, sennepsgul hue) | mand | 69741eaa-49a6-455d-9d7c-da6af0d79a1f |
  | Lægen (knold, runde briller, kittel) | kvinde | 47955059-f81a-4251-8ce4-12ef5bfd0098 |
  | Mekanikeren (gul hue, grøn kedeldragt) | kvinde | 4fc883bd-d7ad-4ab6-a470-ed44af17f206 |
  | Radiooperatøren (rødt hår, headset, lilla hættetrøje) | kvinde | b5aeb443-6efd-4277-9d94-1278879b2ba6 |
  | Piloten (flyverhue, overskæg) | mand | f48f7478-30e2-4d0a-a9fd-20a151403615 |
  | Den unge radiotekniker (spøgelset) | mand | 9f5f77c9-928b-4ac8-9f0d-16c018edb1c9 |
  | To forskere (orange parka m. briller ♂ / marineblå parka ♀) | par | a5543d9f-a728-4638-b5c0-78c894cfa186 |
  | Resten af holdet (gruppeark) | blandet | 68bbc16a-2884-43d0-9aa1-35ed72e93ca4 |
- **Easter eggs:** Hver video får små detaljer, der peger mod plottet og belønner dem, der ser igen (VID01: gammelt crew-foto med 14 personer, det 14. par støvler med reb, skikkelse på rebet i snestormen, silhuet med hovedtelefoner i røgen, hovedtelefoner ved den 14. tallerken, DOOR LOG OUT 0 / IN 1, tællestreger over den 14. køje). Skilte og regler, der nævnes i speaket, vises læsbart og skrives frem i takt med oplæsningen.
- **Kapitelkort:** vises mens stemmen læser overskriften, uden pause, med glidende overgang.
- **Baggrunde:** Lavet i FLUX.1 schnell i en filmisk 3D-look med volumetrisk lys, refleksioner og kontaktskygger. Altid uden mennesker, fordi figurerne sættes ind bagefter.
- **VFX-pas:** Rim-light og light-wrap i scenens lysfarve, en kastet skygge der vender væk fra lyset, bloom, varme højlys med kølige skygger, vignet, filmkorn og 2.39:1-filmbjælker.
- **Viral-greb:** Store undertekster ord for ord med nøgleord i gult, hurtigt zoom-ind på dramatiske øjeblikke (`PUNCH`) og en svag whoosh ved billedskift. Hver video starter med det mest mystiske billede og en hook-sætning inden for de første 3 sekunder (det skal stå i manuskriptet).
- **Faste figurer:** `CAST` i celle 4. Gem modelark-valget (`CAST_PICK`) under Status, så de samme figurer går igen i næste video.

## Licenser (alle må bruges kommercielt, logges i prompt_log.csv)
- FLUX.1 schnell: Apache-2.0
- SDXL base 1.0: CreativeML Open RAIL++-M
- IP-Adapter: Apache-2.0
- rembg/isnet
- faster-whisper large-v3: MIT
- paraphrase-multilingual-mpnet: Apache-2.0
- Whoosh-lyden er genereret af koden, så der er ingen musik- eller lydlicens at tage højde for.

## Status
| Video | Titel | Stadie | Næste skridt |
|---|---|---|---|
| VID01 | Winter-Over (14 par støvler) | V1/V2 billeder lavet (SDXL, 3D-stil). **V3 notebook klar** (tegneseriefigurer + FLUX + synk) | Upload indtaling til `VID01/audio/`, kør V3, vælg `CAST_PICK` |
| VID02 | ? | Mangler storyboard i `STORYBOARD/` | |

**Modelark valgt (CAST_PICK):** ikke valgt endnu.

## Ændringslog
- 2026-11-26: VID01 V1 (SDXL, 79 billeder) og V2 (polarnat-lys).
- 2026-11-30: VID01 V3 er klar. Ny figurstil, FLUX-baggrunde, VFX-kompositing, automatisk synk mellem stemme og billeder, undertekster, punch-in, whoosh og metadata.

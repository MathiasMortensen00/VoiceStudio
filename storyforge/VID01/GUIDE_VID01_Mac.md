# VID01 V3: trin for trin på din Mac, klar til upload i weekenden

**Vigtigt at vide først:** Videoen findes ikke endnu. Notebooken `VID01_billeder_colab_V3.ipynb` laver den. Den kører i Google Colab i din browser på Googles grafikkort, så din Mac skal ikke kunne noget særligt. Du skal bruge:
- Chrome eller Safari
- Din iPhone til at optage stemmen
- Ca. 4-6 timer i alt, hvor du det meste af tiden bare venter

Notebooken er testet her, men ikke på et rigtigt grafikkort endnu. Får du en rød fejl, så tag et skærmbillede eller kopiér den sidste fejltekst og send den til mig her i chatten. Så retter jeg notebooken, og du kører cellen igen.

---

## Plan for ugen
| Dag | Hvad | Tid |
|---|---|---|
| **I dag/i morgen** | Trin 1-3: manuskript, Hugging Face og optagelse | 45 min |
| **Onsdag** | Trin 4-6: testbilleder og valg af figurer | 1 time |
| **Torsdag** | Trin 7: alle billeder (kører selv) | 2-3 timer ventetid |
| **Fredag** | Trin 8-10: stemme, synk og video | 1 time |
| **Weekend** | Trin 11-12: thumbnail og upload | 45 min |

---

## Trin 1. Manuskriptet i Drive (5 min)
1. Gå til **drive.google.com** → `Storyforge` → `STORYBOARD`.
2. Læg manuskriptet til VID01 ind og kald det `VID01_manuskript`. Et Google Doc eller en .txt-fil virker begge.
3. Skriv til mig her: **"Manuskriptet ligger i Drive"**.
   Så retter jeg de danske nøgleord i notebooken (`da`), så de passer præcist til dine ord, og skriver et par faste startord (`CUES`) ind til de vigtige billeder. Det gør synken meget mere præcis.

## Trin 2. Hugging Face-adgang til FLUX (10 min, én gang)
FLUX er den model, der laver de flotte filmbaggrunde. Den er gratis, men du skal acceptere vilkårene:
1. Opret en konto på **huggingface.co**.
2. Åbn **huggingface.co/black-forest-labs/FLUX.1-schnell** og klik **Agree and access repository**.
3. Gå til **huggingface.co/settings/tokens** → **Create new token** → vælg **Read** → kopiér den (den starter med `hf_`).
4. Gem den i Noter, så du har den til trin 4.

## Trin 3. Optag din stemme på iPhone (30 min)
**Forberedelse**
- Gå til iPhone **Indstillinger → Apps → Diktafon → Lydkvalitet → Lossless**.
- Optag et stille sted med bløde ting omkring dig. Et klædeskab eller et soveværelse med dyne virker godt. Undgå køkken og badeværelse, for de giver ekko.
- Hold telefonen 15-20 cm fra munden, lidt ved siden af, så du ikke puster direkte i mikrofonen.

**Mens du optager**
- Læs roligt, lidt langsommere end du taler normalt, og hold en lille pause mellem afsnit.
- Siger du forkert, så hold 2 sekunders pause og læs **hele sætningen** igen. Bagefter klipper du den forkerte version væk: tryk på optagelsen → **⋯ → Rediger optagelse → beskær-ikonet**.
- Start gerne med den mest mystiske sætning (hook) inden for de første 3 sekunder, fx *"Vi var tretten mennesker på stationen. Hver morgen stod der fjorten par støvler."*

**Få filen over i Drive**
- På iPhone: tryk på optagelsen → **⋯ → Del → Gem i Arkiver → Google Drive → Storyforge → VID01 → audio**.
  *Eller:* AirDrop den til Mac'en, gå til drive.google.com → `Storyforge/VID01/audio`, og træk filen ind.
- Der må kun ligge **én** lydfil i `audio`-mappen.

---

## Trin 4. Åbn notebooken og gør klar (5 min)
1. På Mac: drive.google.com → `Storyforge/VID01` → dobbeltklik på **VID01_billeder_colab_V3.ipynb**. Den åbner i Colab.
2. Klik **Runtime → Change runtime type → T4 GPU → Save** i menuen øverst.
3. Klik på nøgle-ikonet 🔑 i venstre side → **Add new secret**. Navnet skal være `HF_TOKEN`, og værdien er din token fra trin 2. Slå **Notebook access** til.
4. **Hold Mac'en vågen**, ellers stopper Colab:
   - Åbn **Terminal** (Cmd + mellemrum, skriv "Terminal") og skriv `caffeinate -d`. Lad vinduet være åbent. Du stopper det med Ctrl + C, når du er færdig.
   - Sæt opladeren i, og lad Colab-fanen være åben. Du må gerne bruge andre faner imens.

**Sådan kører du en celle:** Klik på ▶ til venstre for cellen, eller klik i cellen og tryk **Shift + Enter**. Vent, til den grønne ✓ kommer, før du kører den næste.

## Trin 5. Testbilleder (30-40 min)
1. Kør celle **1** (installation) og celle **2** (Drive). Klik **Tillad/Allow**, når Google spørger.
2. Lad celle **3** stå som den er. Den laver 6 testbilleder.
3. Kør **3b** (login), **4** (figurer) og **5** (billedlisten).
4. Kør **6** (baggrunde). Den viser fremdrift.
5. Kør **7** (figur-model) og **8** (modelark). Nu ser du 4 udgaver af hver figur.

## Trin 6. Vælg dine figurer (10 min)
1. Kig på modelarkene. Vælg den udgave af hver figur, der ser bedst ud og har tydeligst ansigt.
2. I cellen under (`CAST_PICK`) skifter du tallene til dine valg, fx `"NARRATOR": 3`. Kør cellen.
3. Kør **9** (figurer og VFX) og **10** (oversigt). Nu ser du de 6 testbilleder færdige.
4. **Send mig et skærmbillede af oversigten.** Så justerer vi stil, placering eller lys, før du laver alle 79.

## Trin 7. Alle billeder (2-3 timer, kører af sig selv)
1. Ret i celle **3**: `SHOTS_TO_RUN = "all"` og `VARIANTS = 1`.
2. Kør **3**, og derefter **6**, **7**, cellen med `CAST_PICK` og **9**.
3. Lad det køre. **Lukker Colab** ("Runtime disconnected"), gør det ingenting: alt, der er lavet, ligger i Drive. Klik **Reconnect**, og kør så **1, 2, 3, 3b, 4, 5** og den celle, du var nået til. Den springer færdige billeder over.
4. Kør **10** til sidst. Står der `mangler: ingen`, er du færdig.
   - Er en figur placeret forkert: ret `x` eller højden i celle **5** for det billede, slet kun billedet i `images_v3` i Drive, og kør **9** igen. Det tager få sekunder.

---

## Trin 8. Stemmen bliver skrevet ned (5-10 min)
1. Gå til en ny session: **Runtime → Restart session**. Kør derefter **1, 2, 3, 4, 5**.
2. Kør **11**. Whisper lytter til din optagelse og skriver hvert ord ned med tidspunkt. Du ser de første 60 ord. Tjek, at de ligner det, du sagde.

## Trin 9. Billederne synkes til din stemme (5 min)
**Sådan virker det:** Hvert billede i storyboardet har nogle danske nøgleord. Notebooken finder stedet i din optagelse, hvor du siger noget, der betyder det samme. Rækkefølgen holdes, og billedet skifter lige før det ord, du siger.

1. Kør begge celler under **12**. Du får en tabel med billede, start, slut og den tekst, du siger.
2. Læs de vigtigste linjer igennem. Ligger et billede forkert, kan du rette det på to måder:
   - **Nemt:** I `CUES` skriver du de første ord, du siger, når billedet skal komme, fx `56: "støvlerne var våde",`. Kør begge celler i **12** igen.
   - **Helt præcist:** Åbn `Storyforge/VID01/timeline.csv` i Google Sheets, ret `start`-tiden, og gem. Sæt `USE_EDITED_TIMELINE = True`, og kør **12** igen.
   - Vil du bruge variant 2 af et billede, så skriv den i `PICK`, fx `PICK = {25: 2}`.

## Trin 10. Videoen klippes sammen (20-40 min)
1. Kør **13**. Den sætter hvert billede sammen med kamerabevægelse, din stemme, undertekster, whoosh-lyde og filmbjælker.
2. Kør **14** (kapitler) og **15** (de første 60 sekunder vises direkte i Colab).
3. Hent den færdige fil: Drive → `Storyforge/VID01/VID01_v3_final.mp4` → højreklik → **Download**.
4. **Se hele videoen på Mac'en** og skriv ned, hvad der skal rettes. Typisk er det et billede, der skifter for tidligt eller for sent (ret med `CUES`), eller et undertekstord, Whisper har hørt forkert. Det sidste retter du i `audio/transcript.json` og kører så **13** igen.

---

## Trin 11. Thumbnail (20 min)
1. Hent det billede, der fanger mest, fra `images_v3`. Det kan være S56 (de våde støvler), S03 eller S62.
2. Åbn det i **Keynote** eller **Canva** i formatet 1280×720.
3. Skriv **"14?"** eller **"DER VAR KUN 13"** med stort: maks. 3 ord, gul eller hvid tekst med tyk sort kant.
4. Er et ansigt med, så gør det stort og forskrækket. Ansigter med tydelige følelser får flere klik.

## Trin 12. Upload på YouTube (20 min)
1. Gå til **studio.youtube.com** → **Opret → Upload videoer** → vælg `VID01_v3_final.mp4`.
2. Åbn `Storyforge/VID01/VID01_metadata.md` i Drive:
   - **Titel:** Vælg én af de tre. Har du adgang til **Test & Compare** (A/B af titel og thumbnail), så brug den.
   - **Beskrivelse:** Kopiér den ind, og indsæt kapitlerne fra `chapters.txt` (det første kapitel skal være `0:00`).
   - **Tags** kopierer du fra filen.
3. Upload thumbnailen.
4. **Ændret eller syntetisk indhold:** Animerede, tydeligt tegnede videoer kræver normalt ikke mærkning. Sæt gerne "Ja" alligevel, hvis du er i tvivl.
5. Sæt den til **Planlæg**, fx lørdag eller søndag kl. 18-20, hvor mange ser YouTube.
6. Når den har været ude i 48 timer, så send mig visninger, gennemsnitlig visningsvarighed og CTR. Så justerer vi VID02 efter det.

---

## Hvis noget går galt
| Problem | Løsning |
|---|---|
| "GatedRepoError" eller "401" | Trin 2 mangler, eller `HF_TOKEN` er ikke sat. Notebooken skifter selv til SDXL, men FLUX er pænere. |
| "CUDA out of memory" | Runtime → Restart session, kør 1-5 og derefter cellen igen |
| "Runtime disconnected" | Reconnect, kør 1-5 og cellen igen. Intet går tabt |
| "Læg din indtaling i ..." | Lydfilen ligger ikke i `VID01/audio`, eller den har et forkert format |
| Alt andet | Skærmbillede af fejlen → send til mig her |

## Når VID01 er ude
Skriv **"Fortsæt STORYFORGE: VID01 er ude, lav VID02"**, og læg manuskriptet til VID02 i `STORYBOARD`. Så bygger jeg næste notebook med de samme figurer.

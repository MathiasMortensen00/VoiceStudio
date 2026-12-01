# 🎬 Sådan laver du din video, trin for trin

**Video:** VID01 "Thirteen of us stayed behind"
**Du skal bruge:** din Mac, din iPhone, opladeren og en kop kaffe ☕
**Mål:** en færdig video, som du kan uploade på YouTube i weekenden

---

## 📖 Læs det her først (2 minutter)

**Hvad sker der egentlig?**
Du skal ikke lave billederne eller klippe videoen selv. Det gør en **notebook** for dig.

- En notebook er en side på nettet med små kasser, der hver gør én ting. Kasserne hedder **celler**.
- Notebooken kører hos Google, i noget der hedder **Google Colab**, på en stærk computer, som Google låner dig gratis.
- Din Mac skal bare vise siden. Den skal ikke selv regne noget.

**Det eneste, du skal gøre, er:**
1. lægge filer de rigtige steder,
2. trykke på ▶ ved hver celle, én ad gangen,
3. vente og kigge på resultatet.

**Ingen panik, når noget går galt.** Ser du rød tekst, så tag et skærmbillede (**Cmd + Shift + 4**, og træk en firkant om det røde) og send det til Claude. Du kan ikke ødelægge noget, og alt, du har lavet, bliver gemt.

**Sådan bruger du guiden:** Gå trin for trin. Hvert trin slutter med **✅ Færdig, når …**. Først når det passer, går du videre til næste trin.

---

## 🗓️ Plan for ugen

| Dag | Hvad du gør | Hvor længe |
|---|---|---|
| Dag 1 | Trin 1, 2 og 3: forberedelse | 30 min |
| Dag 2 | Trin 4, 5 og 6: testbilleder | 1 time |
| Dag 3 | Trin 7: alle billederne (computeren arbejder, du venter) | 2-3 timer |
| Dag 4 | Trin 8, 9 og 10: din stemme og selve videoen | 1 time |
| Weekend | Trin 11 og 12: forsidebillede og upload | 45 min |

---

# DAG 1: Forberedelse

## Trin 1. Find din Storyforge-mappe i Google Drive (5 min)

1. Åbn **Chrome** eller **Safari** på din Mac.
2. Skriv **drive.google.com** øverst i adresselinjen, og tryk **Enter**.
3. Log ind med din Google-konto, hvis den spørger.
4. Klik på **Mit drev** i venstre side.
5. Dobbeltklik på mappen **Storyforge**, og dobbeltklik derefter på mappen **VID01**.

Du skulle nu kunne se:
- 📁 `audio` (tom mappe, til din stemme)
- 📁 `VID01 BRUG IKKE` (gamle filer, dem rører du ikke)
- 📄 `VID01_billeder_colab_V3.ipynb` (notebooken)
- 📄 denne guide og `VID01_metadata.md`

💡 **Tip:** Højreklik på mappen **Storyforge** og vælg **Organiser → Tilføj til stjernemarkeret** (eller "Stjernemarkér"). Så finder du den hurtigt under **Stjernemarkeret** i venstre side.

✅ **Færdig, når** du kan se mappen `audio` og notebooken inde i VID01.

---

## Trin 2. Læg dine 3 lydfiler i Drive (10 min)

Du har allerede optaget de 3 akter. Nu skal de over i Drive.

**A. Giv filerne de rigtige navne (på din Mac)**
1. Find de 3 lydfiler i Finder.
2. Klik én gang på den første fil, og tryk **Enter**, så navnet kan rettes.
3. Skriv **akt1** (lad endelsen, fx `.m4a`, blive stående), og tryk **Enter**.
4. Gør det samme med de næste to: **akt2** og **akt3**.

   ⚠️ Rækkefølgen er vigtig. Akt 1 er starten af historien ("Thirteen of us stayed behind…").

**B. Flyt dem over i Drive**
1. Gå tilbage til Drive i browseren, og dobbeltklik på mappen **audio** (inde i VID01).
2. Træk de 3 filer fra Finder ind i browservinduet, og slip dem.
3. Nede i højre hjørne står der "Uploader…". Vent, til der står **"3 uploads fuldført"**.

✅ **Færdig, når** du kan se `akt1`, `akt2` og `akt3` inde i mappen `audio`. Der må ikke ligge andre lydfiler i mappen.

---

## Trin 3. Lav en gratis Hugging Face-nøgle (15 min, kun én gang)

**Hvorfor?** De flotte filmbaggrunde laves af en gratis billedmodel, der hedder **FLUX**. Den ligger på en side, der hedder **Hugging Face**, og du skal have en adgangsnøgle for at bruge den. Nøglen kan du bruge til alle fremtidige videoer.

**A. Opret en konto**
1. Gå til **huggingface.co**.
2. Klik **Sign Up** øverst til højre.
3. Skriv din e-mail og en adgangskode, og følg trinene. Husk at bekræfte din e-mail: du får en mail fra Hugging Face, hvor du skal klikke på et link.

**B. Sig ja til FLUX**
1. Gå til **huggingface.co/black-forest-labs/FLUX.1-schnell**.
2. Find den store knap **Agree and access repository**, og klik på den.
3. Der står nu, at du har adgang ("You have been granted access").

**C. Lav nøglen**
1. Gå til **huggingface.co/settings/tokens**.
2. Klik **+ Create new token**.
3. Klik på fanen **Read** øverst.
4. Skriv et navn, fx **colab**, og klik **Create token**.
5. Du får vist en lang kode, der starter med **hf_**. Klik på **Copy**.
6. Åbn appen **Noter** på din Mac, lav en ny note, og sæt koden ind med **Cmd + V**. Kald noten "Hugging Face nøgle".

⚠️ Nøglen er hemmelig, så del den ikke med nogen. Claude har heller ikke brug for den.

✅ **Færdig, når** du har en note med en kode, der starter med `hf_`.

🎉 **Dag 1 er klaret!**

---

# DAG 2: Testbilleder

## Trin 4. Åbn notebooken (10 min)

**A. Åbn den**
1. Gå til Drive → **Storyforge** → **VID01**.
2. Dobbeltklik på **VID01_billeder_colab_V3.ipynb**.
3. Sker der en af disse ting:
   - **Den åbner i Colab.** Siden har et orange "CO"-logo øverst til venstre. Perfekt, du er klar.
   - **Du ser en forhåndsvisning med "Åbn med" øverst.** Klik på **Åbn med → Google Colaboratory**.
   - **"Google Colaboratory" står ikke på listen.** Klik **Åbn med → + Tilknyt flere apps**, søg efter **Colaboratory**, klik **Installér**, og prøv igen.

**B. Vælg den hurtige computer (GPU)**
1. Klik på **Runtime** i menuen øverst. Er Colab på dansk, hedder den **Kørselstid**.
2. Klik **Change runtime type** (Skift kørselstidstype).
3. Under "Hardware accelerator" vælger du **T4 GPU**.
4. Klik **Save** (Gem).

**C. Giv notebooken din Hugging Face-nøgle**
1. Find det lille **nøgle-ikon 🔑** i venstre kant af siden, og klik på det.
2. Klik **+ Add new secret** (Tilføj ny hemmelighed).
3. Under **Name** skriver du præcis: `HF_TOKEN` (store bogstaver og en bundstreg).
4. Under **Value** sætter du din nøgle ind fra Noter (den med hf_).
5. Slå kontakten **Notebook access** til, så den bliver blå.
6. Klik på 🔑 igen for at lukke panelet.

**D. Hold din Mac vågen**
Går Mac'en i dvale, stopper alt.
1. Sæt opladeren i.
2. Tryk **Cmd + mellemrum**, skriv **Terminal**, og tryk **Enter**.
3. I det sorte eller hvide vindue skriver du: `caffeinate -d` og trykker **Enter**.
4. Der sker tilsyneladende ingenting, og det er rigtigt. Lad vinduet være åbent. Når du er helt færdig for i dag, klikker du i vinduet og trykker **Ctrl + C**.

✅ **Færdig, når** notebooken er åben, der står "T4" øverst til højre (måske først efter trin 5), `HF_TOKEN` er gemt, og Terminal kører `caffeinate`.

---

## Trin 5. Lav de første testbilleder (40 min, mest ventetid)

**Sådan kører du en celle**
Hver celle har en lille **▶-knap** til venstre. Du skal måske holde musen over cellen for at se den.
- Klik på ▶.
- Mens den kører, drejer der en ring ⭕ om knappen.
- Når den er færdig, kommer der et **grønt flueben ✓** og et tal.
- **Vent altid på det grønne flueben**, før du starter næste celle.

Overskrifterne i notebooken har numre: "1. Installér værktøjer", "2. Forbind Google Drive" og så videre. Følg numrene.

**Kør disse, én ad gangen:**

1. **Celle 1 (Installér værktøjer)**. Klik ▶.
   - Kommer der en advarsel "This notebook was not authored by Google", så klik **Run anyway** (Kør alligevel).
   - Den tager 2-3 minutter. Til sidst står der `GPU: Tesla T4`. 👍
2. **Celle 2 (Forbind Google Drive)**. Klik ▶.
   - Et vindue spørger om adgang til Google Drive. Klik **Connect to Google Drive**, vælg din konto, og klik **Fortsæt/Tillad** på alt.
   - Til sidst står der `Billeder gemmes i: …`. 👍
3. **Celle 3 (Indstillinger)**. Klik ▶ uden at ændre noget. Den laver 6 testbilleder først.
4. **Celle 3b (Log ind på Hugging Face)**. Klik ▶. Der skal stå `Logget ind`. 👍
5. **Celle 4 (Figurerne)**. Klik ▶.
6. **Celle 5 (Billedlisten)**. Klik ▶. Der står `79 billeder, 83 klip i videoen`. 👍
7. **Celle 6 (Baggrunde)**. Klik ▶. ☕ **Nu skal du vente ca. 15-20 minutter.**
   - Første gang henter den FLUX (stor fil). Derefter skriver den `baggrund S03 v1 (55 sek.)` og så videre.
   - Til sidst står der `Baggrunde klar`. 👍
8. **Celle 7 (Indlæs figur-modellen)**. Klik ▶. Vent ca. 5 minutter, til der står `Klar`.
9. **Celle 8 (Modelark)**, den første af de to celler under overskriften. Klik ▶. ☕ **Ca. 15 minutter.**
   - Til sidst ser du en stor oversigt med **4 udgaver af hver figur** (fortælleren, kokken, lægen osv.).

✅ **Færdig, når** du kan se oversigten med figurerne i 4 udgaver.

---

## Trin 6. Vælg dine figurer og se testbillederne (15 min)

**A. Vælg den bedste udgave af hver figur**
1. Kig på oversigten. Hver række er én figur, og hver har nummer **v1, v2, v3 og v4**.
2. Find den, du synes er bedst, i hver række: tydeligt ansigt, flotte farver, hele kroppen med.
3. Skriv dem ned, fx: Fortæller v3, Kok v1, Læge v2 …

**B. Skriv dine valg ind**
1. Find den næste celle. Den starter med `# Skriv nummeret (1-4) på den bedste udgave af hver figur`.
2. Der står en linje som `"NARRATOR": 1, "COOK": 1, ...`.
3. Ret tallene til dine valg. Brug kun tallene 1, 2, 3 eller 4.
   - NARRATOR = fortælleren
   - COOK = kokken
   - DOCTOR = lægen
   - MECHANIC = mekanikeren
   - RADIO = radiomanden
   - PILOT = piloten
   - TECH = den unge tekniker
   - CREW = besætningsmedlem
4. Klik ▶ på cellen.

**C. Lav testbillederne færdige**
1. **Celle 9 (Figurer + VFX)**. Klik ▶. Vent ca. 10 minutter.
2. **Celle 10 (Status og oversigt)**. Klik ▶. Nu ser du dine 6 færdige testbilleder! 🎉

**D. Vis Claude resultatet**
Tag et skærmbillede af oversigten (**Cmd + Shift + 4**), og send det til Claude med en kort besked, fx "testbillederne er klar". Claude justerer det, der skal rettes, før du laver alle 79.

✅ **Færdig, når** du har sendt skærmbilledet, og Claude har sagt **"kør resten"**.

Når du er færdig for i dag, går du til Terminal og trykker **Ctrl + C**. Colab-fanen kan du bare lukke.

🎉 **Dag 2 er klaret!**

---

# DAG 3: Alle billederne

## Trin 7. Lav alle 79 billeder (2-3 timer, du venter)

1. Åbn notebooken igen (trin 4A). Start `caffeinate -d` i Terminal igen (trin 4D).
2. Find **celle 3 (Indstillinger)**, og ret to linjer:
   - `VARIANTS = 2` ændrer du til `VARIANTS = 1`
   - `SHOTS_TO_RUN = [3, 10, 25, 33, 45, 73]` ændrer du til `SHOTS_TO_RUN = "all"` (med anførselstegn)
3. Kør cellerne i denne rækkefølge, og vent på det grønne flueben hver gang:
   **1 → 2 → 3 → 3b → 4 → 5 → 6** ☕ (ca. 1-1,5 time) **→ 7 → cellen med dine figurvalg → 9** ☕ (ca. 45 min)
   - Celle 8 (den med de 4 udgaver) springer du over i dag. Du har allerede valgt.
4. Du kan sagtens lave andet imens, bare Colab-fanen er åben.

**Hvis der står "Runtime disconnected" eller "Afbrudt"**
Det sker tit på den gratis udgave og er helt i orden. Alt, der er lavet, er gemt.
1. Klik **Reconnect** (Opret forbindelse igen).
2. Kør **1 → 2 → 3 → 3b → 4 → 5** igen, og derefter den celle, du var nået til. Den springer automatisk over det, der allerede er lavet.
3. Står der "Cannot connect to GPU backend", har du brugt dagens gratis tid. Prøv igen et par timer senere eller i morgen.

5. Kør til sidst **celle 10**. Der skal stå: `Færdige billeder: 79 · mangler: ingen`. 🎉

✅ **Færdig, når** der står `mangler: ingen`.

🎉 **Dag 3 er klaret!**

---

# DAG 4: Din stemme og selve videoen

## Trin 8. Notebooken lytter til din stemme (10 min)

1. Åbn notebooken. Start `caffeinate -d`.
2. Klik **Runtime → Restart session** (Genstart session), og klik **Yes**. Det giver en frisk start.
3. Kør **1 → 2 → 3 → 4 → 5**.
4. Kør **celle 11 (Lyt til indtalingen)**. Den gør tre ting:
   - viser dine filer i rækkefølgen `akt1, akt2, akt3`. Tjek, at rækkefølgen er rigtig ✔️
   - sætter dem sammen til én lydfil
   - skriver alt, hvad du siger, ned med tidspunkter (ca. 5 minutter)
5. Til sidst står der fx `1700 ord · 10.9 min` og de første 60 ord af din tekst. Ligner det det, du sagde? 👍

✅ **Færdig, når** du kan se begyndelsen af din tekst, og den ligner det, du sagde.

---

## Trin 9. Billederne bliver sat til din stemme (10 min)

**Sådan virker det (helt enkelt):** Hvert billede har en lille sætning fra manuskriptet, fx *"one pair was wet"*. Notebooken leder efter den sætning i din stemme og skifter til billedet præcis dér.

1. Kør den **første celle under 12** (den med `CUES = {`).
2. Kør den **anden celle under 12**.
3. Du får en lang tabel. Øverst står der fx `82 af 83 klip låst til et stikord`. 👍
   - Hvert klip har et nummer (`klip`), et billede, en starttid og den tekst, du siger.

**Står der "ikke fundet" ved nogle klip?**
Så har du sagt sætningen lidt anderledes, end den står i manuskriptet. Det gør ikke så meget, for billedet bliver placeret efter betydning. Vil du have det helt præcist:
1. Se klip-nummeret og den tekst, du faktisk siger, i tabellen.
2. I den første celle under 12 skriver du en linje mellem `{` og `}`, fx:
   `57: "one pair was soaking wet",`
   (klip-nummer, kolon, dine præcise ord i anførselstegn, komma)
3. Kør begge celler under 12 igen.

✅ **Færdig, når** tabellen er der, og du har tjekket de klip, der evt. stod "ikke fundet" ved.

---

## Trin 10. Videoen bliver lavet (30-40 min) 🎬

1. Kør **celle 13 (Klip videoen sammen)**. ☕ Den skriver `klip 1/83`, `klip 11/83` og så videre.
2. Til sidst står der `Færdig: …VID01_v3_final.mp4`. 🎉
3. Kør **celle 14 (Kapitler)**. Du ser en liste med tider og kapitelnavne. Den er gemt i Drive som `chapters.txt`.
4. Kør **celle 15**. Nu kan du se de første 60 sekunder af din video direkte i notebooken! 🍿

**Se hele videoen**
1. Gå til Drive → **Storyforge** → **VID01**.
2. Højreklik på **VID01_v3_final.mp4** → **Download**.
3. Find den i **Overførsler** på din Mac, og dobbeltklik.
4. Se den hele, og skriv ned, hvad der skal rettes, fx "billedet med rebet kommer for tidligt" eller "et forkert ord i underteksten ved 4:30".
5. Send listen til Claude. Så får du præcis at vide, hvad du skal rette.

✅ **Færdig, når** du har set hele videoen og er glad for den, eller har sendt rettelser til Claude.

Husk at stoppe `caffeinate` med **Ctrl + C**.

🎉 **Dag 4 er klaret! Din video findes!**

---

# WEEKEND: Ud på YouTube

## Trin 11. Lav forsidebilledet (thumbnail) (20 min)

Forsidebilledet er det, folk ser, før de klikker. Det er næsten lige så vigtigt som videoen.

1. Gå til Drive → **VID01** → mappen **images_v3**.
2. Find **VID01_S56_v1.png** (de våde støvler). Dobbeltklik på den, klik på pilen øverst for at downloade, og gem den.
3. Gå til **canva.com** (gratis), og log ind med Google.
4. Klik **Opret design** → søg **YouTube-miniaturebillede** (1280 × 720).
5. Træk dit billede ind, og gør det så stort, at det fylder det hele.
6. Klik **Tekst** → **Tilføj en overskrift**, og skriv **14?**.
   - Gør teksten **kæmpe stor**, **gul**, og giv den en **tyk sort kant**: klik på teksten, og vælg **Effekter → Kontur**.
   - Højst 3 ord. Færre ord er bedre.
7. Klik **Del → Download → PNG**.

✅ **Færdig, når** du har en PNG-fil med billede og stor tekst.

---

## Trin 12. Upload på YouTube (25 min) 🚀

1. Gå til **studio.youtube.com**, og log ind.
2. Klik **Opret** (kamera-ikonet med + øverst til højre) → **Upload videoer**.
3. Klik **Vælg filer**, og vælg **VID01_v3_final.mp4** fra Overførsler.
4. Mens den uploader, udfylder du felterne. Åbn **VID01_metadata.md** fra Drive i en ny fane:
   - **Titel:** Kopiér titel nr. 1 (markér den, tryk **Cmd + C**, klik i feltet, tryk **Cmd + V**).
   - **Beskrivelse:** Kopiér beskrivelsen. Åbn derefter **chapters.txt** fra Drive, og kopiér kapitlerne ind lige under den.
   - **Miniaturebillede:** Klik **Upload fil**, og vælg dit billede fra trin 11.
   - **Målgruppe:** Vælg **Nej, den er ikke lavet til børn**.
   - Klik **Vis mere** → **Tags**, og kopiér tags ind fra metadata-filen.
   - **Ændret eller syntetisk indhold:** Vælg **Ja**. Det er altid det sikre valg ved AI-billeder.
5. Klik **Næste** nogle gange, til du kommer til **Synlighed**.
6. Vælg **Planlæg**, og vælg **lørdag eller søndag kl. 18.00**.
7. Klik **Planlæg**. 🎉🎉🎉

✅ **Færdig, når** YouTube siger, at videoen er planlagt.

**Efter 2 dage:** Gå til YouTube Studio → **Analyse**, og send Claude tre tal: **Visninger**, **Gennemsnitlig visningsvarighed** og **Klikrate for eksponeringer (CTR)**. Så gør vi næste video endnu bedre.

---

## 🆘 Hvis noget går galt

| Du ser … | Det betyder | Gør sådan her |
|---|---|---|
| Rød tekst med "401" eller "Gated" | Hugging Face-nøglen virker ikke | Tjek trin 3B og 4C. Notebooken fortsætter selv med en anden model, men billederne bliver lidt mindre flotte |
| "CUDA out of memory" | Computeren løb tør for plads | **Runtime → Restart session**, kør 1-5 og cellen igen |
| "Runtime disconnected" | Colab holdt pause | Klik **Reconnect**, kør 1-5 og cellen igen. Intet er tabt |
| "Cannot connect to GPU backend" | Dagens gratis tid er brugt | Prøv igen om nogle timer |
| "Læg din indtaling i …" | Lydfilerne mangler | Tjek trin 2: ligger de i **VID01/audio**? |
| Alt andet | | Skærmbillede (**Cmd + Shift + 4**) til Claude 📸 |

---

## ⭐ Næste video

Når VID01 er ude, skriver du til Claude:
**"Fortsæt STORYFORGE: VID01 er ude, lav VID02"**
og lægger manuskriptet til VID02 i mappen **Storyforge → STORYBOARD**.

Så laver Claude en ny notebook og en ny guide magen til denne, med de samme figurer. Næste gang springer du trin 3 over, for nøglen har du allerede.

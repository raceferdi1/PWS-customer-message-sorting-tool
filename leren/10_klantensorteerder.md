# Stap 10 – De klantberichten-sorteerder

## Wat is het?
Een programma voor een bedrijf. Je geeft het een stapel klantberichten en het sorteert ze in
**klacht**, **vraag** of **compliment**. Klachten komen bovenaan, berichten waarover het model twijfelt
krijgen een vinkje "nakijken", en je kunt alles downloaden voor Excel.

```powershell
streamlit run klanten_app.py
```

## Hoe gebruik je het?

| Stap | Waar | Wat doe je? |
|---|---|---|
| 1 | zijbalk | Kies waar het model van leert: de 160 voorbeeldberichten, of je eigen bestand met labels. |
| 2 | tab **Berichten sorteren** | Kies de berichten: voorbeeld (16), een CSV uploaden, of plakken (één per regel). |
| 3 | zelfde tab | Bekijk het resultaat, filter op soort of twijfel, en download de CSV. |
| – | tab **Eén bericht** | Typ één bericht en zie de kans op elke soort. |
| – | tab **Hoe betrouwbaar?** | Zie hoe goed het model is op berichten die het niet kende (kruisvalidatie). |

**Eigen trainingsbestand:** een CSV met de kolommen `tekst` en `label`. Het label is `klacht`, `vraag` of `compliment`.
Opslaan vanuit Excel mag. Eerst anonimiseren (zie `data/eigen/LEESMIJ.md`)!

## Hoe werkt het model?
Het boekenmodel uit stap 4 kent alleen positief/negatief en herkent geen vragen. Daarom is er een
**nieuw model** (`src/klanten.py`) met twee bronnen van informatie:

1. **Stukjes van woorden** (TF-IDF op 1 tot 4 letters). Met weinig data helpt dat:
   *bezorgd*, *bezorging* en *bezorger* delen het stukje *bezorg*, dus wat het model van het ene woord leert,
   helpt bij de andere. Ook het **vraagteken** telt mee.
2. **Een hint van het boekenmodel**: hoe positief of negatief klinkt het bericht? (getal van −1 tot +1).
   Zo gebruikt het model de kennis uit 20.028 boekreviews, zonder dat het die opnieuw hoeft te leren.

Daarna beslist Logistic Regression, net als eerst, maar nu tussen drie soorten.

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Kruisvalidatie** | Met weinig data kun je geen grote testset apart houden. Daarom: verdeel de 160 berichten in 5 groepjes, train op 4 en toets op het 5e, en doe dat 5 keer. Elk bericht wordt zo één keer getoetst. |
| **Transfer** (kennis overdragen) | Kennis uit één taak (boekreviews) gebruiken voor een andere taak (klantberichten). Zo doen grote AI-bedrijven het ook: eerst een algemeen model, daarna bijleren met eigen data. |
| **Twijfelgrens** | Is het model minder dan 60% zeker, dan krijgt het bericht een vinkje "nakijken". Mens en AI werken samen. |
| **Recall klacht** | Van alle echte klachten: welk deel vond het model? Voor een bedrijf de belangrijkste score. |

## De meting (`src/stap10_klantberichten_vergelijken.py`)
Vier aanpakken, getoetst op dezelfde 160 klantberichten (kruisvalidatie, 5 seeds):

| Aanpak | Goed bij 3 soorten | Goed bij klacht vs. compliment | Klachten gevonden |
|---|---|---|---|
| 1. Boekenmodel (20.028 boekreviews, geen klantdata) | n.v.t. (kent geen vragen) | 76% | 73% |
| 2. Eigen data (±128 berichten), standaardmodel | 64% | 63% | 75% |
| 3. Eigen data, model voor weinig data | 77% | 74% | 85% |
| 4. **Combinatie**: eigen data + boekenmodel | **81%** | **81%** | 81% |

En met hoeveel eigen berichten? (aanpak 4)

| Gelabelde klantberichten | 32 | 64 | 96 | 128 |
|---|---|---|---|---|
| Goed bij 3 soorten | 71% | 76% | 79% | 81% |

## Wat leer je hieruit? (voor je verslag)
1. **Algemene data alleen is niet genoeg.** Het boekenmodel kan geen vragen herkennen en mist een kwart van de klachten.
2. **Weinig eigen data alleen is ook niet genoeg.** Met ±128 berichten haalt het standaardmodel maar 64%, net als bij
   experiment A (100–250 reviews → 67–72%).
3. **De combinatie wint.** Algemene kennis + eigen data = 81%. Zo werkt het bij bedrijven ook vaak.
4. **Meer eigen data helpt nog steeds.** Elke 32 extra berichten leveren nu nog 2 à 5 procentpunt op. De lijn is nog niet plat:
   een bedrijf dat 500 berichten labelt, wordt waarschijnlijk nog beter.

## Eerlijk zijn over de grenzen
- De 160 berichten zijn **verzonnen** en door één persoon gelabeld. Ze zijn korter en "netter" dan echte berichten.
- Met maar 160 berichten is elke score onzeker (een paar procentpunt).
- Sarcasme gaat nog steeds fout: *"Geweldig, wéér te laat bezorgd."* → compliment.
- De beste test: echte, geanonimiseerde berichten van een bedrijf in de zijbalk uploaden.

---

## Controlevragen
1. Waarom gebruiken we hier kruisvalidatie en niet een vaste testset zoals bij de boekreviews?
2. Het boekenmodel scoort 76% op klacht vs. compliment, het standaardmodel op eigen data maar 63%. Betekent dit dat eigen data niet helpt?
3. Waarom kan een twijfelgrens nuttig zijn voor een bedrijf?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Met 160 berichten zou een vaste testset (bijv. 32) heel klein zijn: één bericht meer of minder goed is al 3 procentpunt.
   Met kruisvalidatie wordt elk bericht één keer getoetst, dus je meting is gebaseerd op alle 160.
2. Nee. Het standaardmodel had maar ±128 voorbeelden en is gemaakt voor veel data. Met een model voor weinig data
   (stukjes van woorden) wordt het 74%, en met de combinatie 81%: beter dan het boekenmodel. Bovendien leert alleen
   het eigen model vragen herkennen. En de leercurve laat zien dat meer eigen data het nog beter maakt.
3. Het model maakt fouten. Door twijfelgevallen door een mens te laten nakijken, gaan er minder klachten verloren,
   terwijl de medewerker de duidelijke gevallen niet hoeft te lezen. Zo bespaart het bedrijf tijd zonder dat de kwaliteit daalt.
</details>

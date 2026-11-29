# Overzicht: wat bouwen we eigenlijk?

## In één zin
We bouwen een **eigen AI-model** dat berichten automatisch sorteert (positief/negatief).
Daarna doen we een **experiment** waarin we **alleen de data** veranderen, om met
eigen metingen te bewijzen dat **data bepaalt hoe goed AI werkt**.

**Hoofdvraag:** *Welke verandering levert het gebruik van data in combinatie met
kunstmatige intelligentie op voor bedrijven, en in hoeverre is deze verandering
ook daadwerkelijk aan te tonen?*

---

## De drie eindproducten

| # | Eindproduct | Waarvoor? |
|---|---|---|
| 1 | **Een werkend AI-model** dat een tekst leest en zegt: positief of negatief | Het "bewijs" dat je zelf AI kunt bouwen |
| 2 | **Een experiment met grafieken** (hoeveelheid, kwaliteit, scheve data) | De kern van je pws, het hoofdstuk *Resultaten* |
| 3 | **Een demowebsite** waar bezoekers zelf een bericht typen | Voor de presentatieavond |

---

## Hoe werkt het model? (de "pijplijn")

```
   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
   │  1. DATA     │ ──► │ 2. TEKST →   │ ──► │ 3. MODEL     │ ──► │ 4. METEN     │
   │  reviews +   │     │   GETALLEN   │     │   TRAINEN    │     │  hoe vaak    │
   │  labels      │     │   (TF-IDF)   │     │  (Logistic   │     │  heeft het   │
   │              │     │              │     │  Regression) │     │  gelijk?     │
   └──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
     stap 2 en 3            stap 4               stap 4               stap 5
```

1. **Data:** 22.252 Nederlandse boekreviews met het label positief of negatief.
2. **Tekst → getallen:** een computer kan niet lezen, maar wel rekenen. TF-IDF zet
   elke review om in een rij getallen, één per woord, die aangeven hoe belangrijk dat woord is.
3. **Model trainen:** het model zoekt uit welke woorden bij positief horen
   (*"prachtig"*, *"aanrader"*) en welke bij negatief (*"saai"*, *"teleurstellend"*).
4. **Meten:** we testen het model op reviews die het **nog nooit gezien** heeft
   (de testset) en tellen hoe vaak het gelijk heeft.

---

## Het experiment: een eerlijke proef

Net als bij een proef bij biologie of natuurkunde verander je **één ding tegelijk**:

| Soort variabele | In ons experiment |
|---|---|
| **Wat we veranderen** (onafhankelijke variabele) | de trainingsdata |
| **Wat we meten** (afhankelijke variabele) | hoe goed het model is (accuracy, F1-score) |
| **Wat we gelijk houden** (gecontroleerde variabelen) | hetzelfde model, dezelfde instellingen, **dezelfde vaste testset** |

Elke meting doen we **5 keer** met een andere *random seed* (een ander toeval-getal), en
daarvan nemen we het gemiddelde. Zo weten we dat een verschil niet door toeval komt.

### Experiment A – Hoeveelheid
*Wordt het model beter met meer voorbeelden?*

| Trainingsvoorbeelden | 100 | 500 | 1.000 | 5.000 | 10.000 | ±20.000 |
|---|---|---|---|---|---|---|

### Experiment B – Kwaliteit (foute labels)
*Wat gebeurt er als een deel van de labels fout is?*
We draaien expres labels om (positief ↔ negatief):

| Foute labels | 0% | 10% | 20% | 30% | 40% |
|---|---|---|---|---|---|

### Experiment C – Scheve data (bias)
*Wat gebeurt er als het model veel meer van de ene soort ziet dan van de andere?*

| Verhouding positief / negatief | 50/50 | 70/30 | 90/10 | 95/5 |
|---|---|---|---|---|

### Van experiment naar bedrijf
| Experiment | Vraag voor een bedrijf |
|---|---|
| A – Hoeveelheid | Hoeveel berichten moeten we verzamelen voordat AI nuttig is? |
| B – Kwaliteit | Is het de moeite waard om mensen de labels te laten controleren? |
| C – Scheve data | Wat als bijna alle klanten tevreden zijn en klachten zeldzaam zijn, maar je juist die klachten wilt vinden? |

---

## Het stappenplan

| Stap | Wat | Wat levert het op? | Status |
|---|---|---|---|
| 1 | Opzet | Python-omgeving, mappen, `requirements.txt` | klaar |
| 2 | Data | `data/ruw/dbrd.csv`, eigen-data-functie | klaar |
| 3 | Data verkennen | Inzicht: aantallen, lengtes, sterren, uitschieters | klaar |
| 4 | Het model | Een getraind model (TF-IDF + Logistic Regression) | klaar |
| 5 | Meten | Accuracy, precisie, recall, confusion matrix | klaar |
| 6 | Het experiment (kern) | Metingen A, B en C (elk 5×) | klaar |
| 7 | Resultaten | `resultaten/*.csv` + grafieken (PNG) voor je verslag | klaar |
| 8 | Demo | Streamlit-website: typ een bericht → het model antwoordt | klaar |
| 9 | Afronding | README + samenvatting voor *Resultaten* en *Discussie* | klaar |

**Uitbreiding (als er tijd over is):** het model ook laten sorteren in
klacht / vraag / compliment, met eigen (verzonnen of geanonimiseerde) bedrijfsberichten.

---

## Hoe de map er straks uitziet

```
PWS/
├── data/
│   ├── ruw/            dbrd.csv (de dataset)
│   └── eigen/          eigen bedrijfsberichten (CSV)
├── src/                alle Python-code, per stap een script
├── resultaten/
│   ├── *.csv           alle meetresultaten
│   └── grafieken/      PNG's voor je verslag
├── leren/              uitleg per stap (dit bestand!)
├── app.py              de demowebsite (stap 8)
├── requirements.txt
└── README.md           hoe je alles draait (stap 9)
```

---

## Hoe het in je verslag past

| Hoofdstuk verslag | Komt uit stap |
|---|---|
| Theorie (wat is AI, trainingsdata, model) | uitleg in `leren/` |
| Methode (dataset, model, opzet experiment) | 2, 4, 5, 6 |
| Resultaten (grafieken + tabellen) | 7 |
| Discussie (beperkingen, wat betekent dit voor bedrijven) | 2 (sterren-labels, domeinverschil), 9 |
| Bijlage / presentatie | 8 (demo), code in `src/` |

# AI en zijn voedingsbron: DATA

Profielwerkstuk. Een eigen AI-model sorteert Nederlandse teksten in **positief** of **negatief**.
In een experiment verandert alleen de **trainingsdata**, om te meten hoeveel invloed data heeft op AI.

**Hoofdvraag:** *Welke verandering levert het gebruik van data in combinatie met kunstmatige intelligentie op
voor bedrijven, en in hoeverre is deze verandering ook daadwerkelijk aan te tonen?*

## Resultaat in één oogopslag

| Experiment | Wat verandert er? | Uitkomst |
|---|---|---|
| Nulmeting | – (alle 20.028 trainingsreviews) | **87,1%** accuracy |
| A – Hoeveelheid | 100 → 20.028 reviews | 67,1% → 87,1% |
| B – Kwaliteit | 0% → 40% foute labels | 87,1% → 69,6% |
| C – Scheve data | 50/50 → 95/5 | accuracy lijkt 95%, maar maar **2%** van de negatieve berichten gevonden |

Meer uitleg: [resultaten/samenvatting.md](resultaten/samenvatting.md) en [leren/07_resultaten.md](leren/07_resultaten.md).

## Installeren (eenmalig)
Vanuit de map `PWS` in de terminal van VS Code:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Daarna staat `(.venv)` vooraan de regel.

## Alles draaien (op volgorde)

| # | Commando | Wat gebeurt er? | Tijd |
|---|---|---|---|
| 2 | `python src/stap2_download_data.py` | dataset downloaden → `data/ruw/dbrd.csv` | ±30 s |
| 3 | `python src/stap3_verken_data.py` | data verkennen + 2 grafieken | ±10 s |
| 4 | `python src/stap4_model_trainen.py` | model trainen → `modellen/sentiment_model.joblib` | ±10 s |
| 5 | `python src/stap5_meten.py` | confusion matrix, precisie/recall + 2 grafieken | ±10 s |
| 6 | `python src/stap6_experiment.py` | experiment A, B, C → `resultaten/*.csv` | ±5 min |
| 7 | `python src/stap7_grafieken.py` | 3 grafieken van het experiment | ±5 s |
| 8 | `streamlit run app.py` | demowebsite in de browser | – |
| 10 | `python src/stap10_klantberichten_vergelijken.py` | 4 aanpakken voor klantberichten vergelijken + 2 grafieken | ±1 min |
| 10 | `streamlit run klanten_app.py` | **klantberichten-sorteerder** (klacht / vraag / compliment) | – |

## De klantberichten-sorteerder
Een praktisch programma voor een bedrijf: upload klantberichten, en het sorteert ze in klacht, vraag of
compliment. Klachten bovenaan, twijfelgevallen gemarkeerd, downloaden voor Excel. Het leert van
160 verzonnen voorbeeldberichten of van een eigen bestand met labels.
Het model combineert eigen klantdata met de kennis van het boekenmodel: **81%** goed, tegen 64% voor alleen
eigen data met het standaardmodel. Uitleg: [leren/10_klantensorteerder.md](leren/10_klantensorteerder.md).

## Mappen

```
PWS/
├── app.py                  demowebsite (stap 8)
├── klanten_app.py          klantberichten-sorteerder (stap 10)
├── requirements.txt        benodigde pakketten
├── src/
│   ├── data_laden.py       data inlezen (ook eigen CSV's)
│   ├── model.py            HET model, op één plek (TF-IDF + Logistic Regression)
│   ├── meten.py            alle scores op één plek
│   ├── klanten.py          het klantmodel (stukjes van woorden + hint van het boekenmodel)
│   ├── grafiek_stijl.py    vaste stijl en kleuren voor grafieken
│   ├── stap2_…  t/m  stap7_…   één script per stap
│   └── oefening_….py       kleine oefeningen (filteren, TF-IDF)
├── data/
│   ├── ruw/                dbrd.csv (wordt gedownload, niet zelf aanpassen)
│   └── eigen/              eigen (geanonimiseerde) berichten
├── modellen/               het opgeslagen model
├── resultaten/
│   ├── experiment_*.csv    meetresultaten (samenvatting + alle metingen)
│   ├── grafieken/          PNG's voor het verslag
│   └── samenvatting.md     tekstbouwstenen voor het verslag
└── leren/                  uitleg per stap, met controlevragen
```

## Eerlijke proef
- **Verandert:** alleen de trainingsdata.
- **Gemeten:** accuracy, F1 (macro), precisie en recall per label.
- **Gelijk:** model (`src/model.py`), instellingen, testset (2.224 reviews).
- **Herhaald:** 5× per meting met seeds 1–5; resultaat = gemiddelde ± standaardafwijking.
- **Reproduceerbaar:** vaste seeds; iedereen die de scripts draait krijgt dezelfde getallen.

## Bron en privacy
- Data: van der Burgh, B., & Verberne, S. (2019). *The merits of Universal Language Model Fine-tuning for
  Small Datasets – a case with Dutch book reviews.* arXiv:1910.00896. https://github.com/benjaminvdb/DBRD
  — licentie CC BY-NC-SA 4.0 (niet-commercieel, met naamsvermelding).
- De links naar de originele reviews worden niet gebruikt. Alle berichten in `data/eigen/` (ook de 160
  klantberichten) zijn verzonnen.
- Alles draait lokaal; er gaat geen tekst naar een online dienst.

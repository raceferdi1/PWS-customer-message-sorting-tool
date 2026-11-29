# Stap 1 – De opzet: Python, pakketten en een virtuele omgeving

## Waarom deze stap?
Voordat we een AI-model kunnen bouwen, hebben we gereedschap nodig. Python zelf
kan al veel, maar voor data en AI gebruiken we **pakketten** (ook wel *libraries*
genoemd). Dat is code die andere mensen al geschreven hebben, zodat wij niet zelf
alles hoeven uit te vinden.

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Python** | De programmeertaal. Het bestand `python.exe` voert jouw `.py`-bestanden uit. |
| **Terminal** | Een venster waarin je opdrachten typt in plaats van klikt. In VS Code: menu *Terminal → New Terminal*. |
| **Pakket / library** | Kant-en-klare code die je kunt importeren, zoals `pandas`. |
| **pip** | Het installatieprogramma voor pakketten ("app store" voor Python). |
| **requirements.txt** | Een boodschappenlijstje: welke pakketten dit project nodig heeft. |
| **Virtuele omgeving (venv)** | Een aparte map (`.venv`) met een eigen Python en eigen pakketten, alleen voor dit project. |

### Waarom een virtuele omgeving?
Stel dat project A pandas versie 2 nodig heeft en project B versie 1. Als je alles
op één plek installeert, gaat er iets mis. Met een virtuele omgeving heeft elk
project zijn eigen "doos" met pakketten. Een ander voordeel: iemand anders (bijvoorbeeld je
begeleider) kan met `requirements.txt` precies dezelfde doos nabouwen. Dat
hoort bij **reproduceerbaarheid**: een ander moet jouw resultaten kunnen herhalen.

### Onze drie pakketten
- **pandas** – werkt met tabellen (rijen en kolommen), net als Excel.
- **scikit-learn** – de AI-gereedschapskist: tekst omzetten naar getallen, modellen trainen, scores berekenen.
- **matplotlib** – maakt grafieken.

## De mappenstructuur

```
PWS/
├── data/
│   ├── ruw/          ← de gedownloade dataset (we veranderen hier niets aan)
│   └── eigen/        ← later: eigen (geanonimiseerde) berichten van een bedrijf als CSV
├── src/              ← onze Python-code ("src" = source = broncode)
├── resultaten/
│   └── grafieken/    ← de PNG-grafieken voor je verslag
├── leren/            ← deze uitlegbestanden
└── requirements.txt  ← lijst met benodigde pakketten
```

We houden de **ruwe data** apart van de rest. Zo kun je altijd terug naar het
origineel, en kun je in je verslag precies zeggen met welke data je begonnen bent.

## Simpel voorbeeld
Zonder pakket zou je zelf code moeten schrijven om een CSV-bestand te lezen.
Met pandas is dat één regel:

```python
import pandas
tabel = pandas.read_csv("reviews.csv")
```

## Python vs. JavaScript (kleine spiekbrief)

| JavaScript | Python |
|---|---|
| `let x = 5;` | `x = 5` |
| `console.log("hoi")` | `print("hoi")` |
| `// commentaar` | `# commentaar` |
| `if (x > 3) { ... }` | `if x > 3:` + ingesprongen regels |
| `` `Waarde: ${x}` `` | `f"Waarde: {x}"` |

Let op: in Python bepaalt **inspringen** (spaties aan het begin van een regel) welke
code bij een `if` of `for` hoort. Er zijn geen `{ }` voor blokken.

---

## Controlevragen
1. Wat is het verschil tussen `pip` en `requirements.txt`?
2. Noem twee redenen om een virtuele omgeving te gebruiken.
3. Waarom bewaren we de ruwe data in een aparte map?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. `pip` is het **programma** dat pakketten installeert. `requirements.txt` is de
   **lijst** met pakketten die pip moet installeren (`pip install -r requirements.txt`).
2. (a) Projecten zitten elkaar niet in de weg met verschillende versies.
   (b) Iemand anders kan precies dezelfde omgeving nabouwen. Daardoor zijn je
   resultaten reproduceerbaar.
3. Zo kun je altijd terug naar het origineel en weet je zeker dat je experiment
   begint met dezelfde data. Ook kun je in je verslag eerlijk beschrijven welke data je gebruikt hebt.
</details>

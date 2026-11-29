# Stap 6 – Het experiment

## Waarom deze stap?
Dit is de kern van je pws. Tot nu toe heb je een model gebouwd en gemeten (87,1%).
Nu laat je met een **eerlijke proef** zien wat er gebeurt als je **alleen de data** verandert.
Zo kun je je hoofdvraag met eigen metingen beantwoorden: *is de invloed van data aan te tonen?*

## De opzet

| Soort variabele | In dit experiment |
|---|---|
| **Onafhankelijk** (wat je verandert) | de trainingsdata: hoeveelheid, kwaliteit of verdeling |
| **Afhankelijk** (wat je meet) | accuracy, F1-score (macro), recall per label |
| **Gecontroleerd** (wat gelijk blijft) | hetzelfde model (`src/model.py`), dezelfde instellingen, **dezelfde testset** van 2.224 reviews |

| Experiment | Wat verandert er? | Vast |
|---|---|---|
| **A – Hoeveelheid** | 100, 250, 500, 1.000, 2.500, 5.000, 10.000, 20.028 reviews | altijd 50/50, geen foute labels |
| **B – Kwaliteit** | 0%, 10%, 20%, 30%, 40% van de labels omgedraaid | alle 20.028 reviews, 50/50 |
| **C – Scheve data** | 50/50, 70/30, 90/10, 95/5 positief/negatief | altijd 10.000 reviews |

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Seed** | Een startgetal voor het toeval. Met dezelfde seed kiest de computer precies dezelfde "willekeurige" reviews. Zo kan iedereen je experiment herhalen. |
| **Herhalen (5 seeds)** | Elke meting doen we 5 keer met een andere seed en we nemen het gemiddelde. Dan weet je dat een verschil niet door toeval komt. |
| **Standaardafwijking** | Hoeveel de 5 metingen van elkaar verschillen. Klein (bijv. 0,3 procentpunt) = betrouwbaar. In de grafieken is dit de lichte band om de lijn. |
| **Label-ruis** | Foute labels in de trainingsdata. In experiment B maken we ze expres. |
| **Klasse-onbalans** | De ene klasse komt veel vaker voor dan de andere (bijv. 95% positief). |

### Waarom bij C óók een "even scheve testset"?
Bij een bedrijf zijn niet alleen de trainingsberichten scheef verdeeld, maar ook de berichten die
binnenkomen. Daarom meten we bij C twee keer:
1. op de **eerlijke testset** (50/50), net als bij A en B;
2. op een **even scheve testset**: alle 1.112 positieve testreviews + zoveel negatieve dat de verdeling
   gelijk is aan de trainingsdata (bij 95/5: 59 negatieve).

Op die tweede testset lijkt het model het heel goed te doen. Hoe dat kan, zie je in stap 7.

## Hoe het script werkt (`src/stap6_experiment.py`)
1. `kies_gebalanceerd`: kies willekeurig N/2 positieve en N/2 negatieve reviews (A).
2. `draai_labels_om`: kies willekeurig x% van de rijen en draai hun label om (B).
3. `kies_scheef`: kies het juiste aantal positieve en negatieve reviews (C).
4. `train_en_meet`: train een **nieuw** model en meet het op de testset.
5. Alles komt in CSV-bestanden in `resultaten/`: een bestand met **alle metingen** en een **samenvatting** (gemiddelde + standaardafwijking).

Draaien duurt ongeveer 4 à 5 minuten: het model wordt 85 keer getraind.

---

## Controlevragen
1. Waarom gebruiken we bij alle metingen dezelfde testset?
2. Waarom is bij experiment C het totaal steeds 10.000 reviews?
3. Bij A met 20.028 reviews is de standaardafwijking 0. Hoe kan dat?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Dan is de testset een gecontroleerde variabele. Als de toets steeds anders was, weet je niet of een
   verschil door de trainingsdata komt of doordat de toets makkelijker of moeilijker was.
2. Anders veranderen er twee dingen tegelijk: de verdeling én de hoeveelheid. Dan weet je niet welke van
   de twee het verschil veroorzaakt.
3. Met 20.028 reviews gebruik je de hele trainingsset. Elke seed kiest dus precies dezelfde reviews, en
   het model is deterministisch (zelfde data → zelfde uitkomst). Vijf keer hetzelfde → geen spreiding.
</details>

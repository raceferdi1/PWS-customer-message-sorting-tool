# Stap 7 – De resultaten

Alle getallen zijn het **gemiddelde van 5 metingen**, gemeten op dezelfde testset van 2.224 reviews.
De grafieken staan in `resultaten/grafieken/stap7_*.png`. De ruwe getallen staan in `resultaten/experiment_*.csv`.

## A – Hoeveelheid: meer data → beter model

| Trainingsreviews | 100 | 250 | 500 | 1.000 | 2.500 | 5.000 | 10.000 | 20.028 |
|---|---|---|---|---|---|---|---|---|
| Accuracy | 67,1% | 72,0% | 75,6% | 79,4% | 82,8% | 84,5% | 86,0% | 87,1% |
| Spreiding (std) | 2,5 | 1,7 | 1,6 | 0,7 | 0,4 | 0,3 | 0,3 | 0,0 |

**Wat zie je?**
- Meer data helpt altijd, maar **steeds minder**. Van 100 naar 1.000 reviews: +12 procentpunt. Van 10.000 naar 20.028 (ook ±10.000 extra!): +1 procentpunt.
- Dit heet **afnemende meeropbrengst**. Daarom staat de x-as op een *logaritmische schaal*: elke stap is ongeveer "×2".
- Met weinig data is het model ook **onbetrouwbaarder**: de spreiding is bij 100 reviews 2,5 procentpunt, bij 10.000 nog maar 0,3. Welke 100 reviews je toevallig kiest, maakt veel uit.

## B – Kwaliteit: foute labels → slechter model

| Foute labels | 0% | 10% | 20% | 30% | 40% |
|---|---|---|---|---|---|
| Accuracy | 87,1% | 86,7% | 84,6% | 80,2% | 69,6% |

**Wat zie je?**
- Een beetje ruis kan het model aan: met 10% foute labels verliest het maar 0,4 procentpunt. Het leert van de grote meerderheid die wél klopt.
- Daarna gaat het steeds harder omlaag. Bij 40% fout zitten er nog maar net meer goede dan foute labels in, en het model zakt naar 70%.
- Bij 50% foute labels zou het model niets meer kunnen leren (gokken = 50%).

**Vergelijk A en B:** 20.028 reviews met 30% foute labels (80,2%) is *slechter* dan 2.500 goede reviews (82,8%).
**Minder, maar goede data kan beter zijn dan veel slechte data.**

## C – Scheve verdeling: hoge accuracy, maar klachten worden gemist

| Verdeling (pos/neg) | 50/50 | 70/30 | 90/10 | 95/5 |
|---|---|---|---|---|
| Accuracy op even scheve testset | 86,1% | 86,3% | 91,5% | **95,0%** |
| Accuracy op eerlijke testset (50/50) | 86,1% | 79,3% | 58,3% | 51,1% |
| **Recall negatief** (deel van de klachten gevonden) | 85,7% | 61,8% | 16,7% | **2,3%** |
| F1-score (macro) | 86,1% | 78,6% | 49,5% | 35,8% |

**Wat zie je?**
- Hoe schever de data, hoe meer het model "positief" gaat zeggen. Het heeft bijna alleen maar positieve voorbeelden gezien.
- Op een even scheve testset lijkt het model **steeds beter**: 95% bij 95/5! Maar een model dat *altijd* "positief" zegt, haalt daar óók 95%.
- De **recall negatief** laat zien wat er echt gebeurt: bij 95/5 vindt het model maar **2 van de 100 klachten**.
- **Accuracy misleidt bij scheve data.** Daarom moet je kijken naar recall per klasse of de F1-score (macro).

## Samengevat: het antwoord op je hoofdvraag
*"In hoeverre is de verandering aan te tonen?"* Met hetzelfde model en dezelfde testset liet alleen het veranderen van de data de score bewegen tussen **51% en 87%** (en de recall voor klachten tussen **2% en 86%**). De invloed van data is dus goed meetbaar, en groot.

---

## Controlevragen
1. Een bedrijf heeft 1.000 gelabelde berichten. Wat levert waarschijnlijk meer op: 1.000 extra berichten verzamelen, of de bestaande labels laten controleren? Gebruik A en B.
2. Een leverancier zegt: "Ons klachtenmodel is 95% accuraat." Welke vraag stel jij terug?
3. Waarom is de lijn in grafiek A aan het begin steil en aan het eind bijna plat?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Hangt af van hoeveel labels fout zijn. Van 1.000 naar 2.000 reviews levert volgens A ongeveer +2 à 3 procentpunt op.
   Als er veel foute labels in zitten (20% of meer), levert controleren evenveel of meer op (B: van 20% naar 0% fout is +2,5, van 30% naar 0% is +7).
   Een goed antwoord noemt dat allebei kan helpen en dat het van de kwaliteit van de huidige labels afhangt.
2. "Hoeveel procent van de klachten vindt het model?" (recall voor klachten) en "Hoe zijn klachten en
   niet-klachten verdeeld in jullie testdata?" Bij 95% niet-klachten haalt een model dat nooit een klacht vindt ook 95%.
3. Met weinig data leert elk nieuw voorbeeld het model veel nieuwe woorden en patronen. Met veel data kent het
   de meeste woorden al; extra voorbeelden voegen steeds minder nieuws toe (afnemende meeropbrengst).
</details>

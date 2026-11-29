# Samenvatting voor het verslag

Bouwstenen voor de hoofdstukken *Methode*, *Resultaten*, *Discussie* en *Conclusie*.
Herschrijf ze in je eigen woorden. Je moet alles zelf kunnen uitleggen.

**Hoofdvraag:** *Welke verandering levert het gebruik van data in combinatie met kunstmatige
intelligentie op voor bedrijven, en in hoeverre is deze verandering ook daadwerkelijk aan te tonen?*

---

## Methode (kort)
- **Data:** Dutch Book Review Dataset (van der Burgh & Verberne, 2019): 22.252 Nederlandse boekreviews van Hebban.nl,
  label afgeleid uit sterren (1–2 = negatief, 4–5 = positief, 3 weggelaten). Vaste verdeling: 20.028 train / 2.224 test, beide 50/50.
- **Model:** TF-IDF (woorden die in minder dan 2 reviews voorkomen weggelaten) + Logistic Regression (scikit-learn), voor alle metingen gelijk.
- **Nulmeting:** alle trainingsdata → accuracy 87,1% op de testset (train 92,6%).
- **Experiment:** alleen de trainingsdata verandert; model en testset blijven gelijk; elke meting 5× met een andere seed (gemiddelde ± standaardafwijking).
  - A: 100 tot 20.028 reviews (50/50);
  - B: 0–40% labels omgedraaid (alle reviews);
  - C: verdeling 50/50 tot 95/5 (steeds 10.000 reviews), gemeten op de eerlijke testset én op een even scheve testset.

## Resultaten (kerngetallen)

| | Slechtste situatie | Beste situatie |
|---|---|---|
| A – Hoeveelheid | 100 reviews: **67,1%** (± 2,5) | 20.028 reviews: **87,1%** |
| B – Kwaliteit | 40% fout: **69,6%** (± 0,6) | 0% fout: **87,1%** |
| C – Scheve data | 95/5: recall negatief **2,3%**, terwijl accuracy op scheve testset **95,0%** | 50/50: recall negatief **85,7%** |

Opvallend:
1. Meer data helpt met **afnemende meeropbrengst**: +12 procentpunt van 100 → 1.000 reviews, +1 procentpunt van 10.000 → 20.028.
2. Tot 10% foute labels heeft weinig effect (−0,4); daarna snel slechter. 20.028 reviews met 30% ruis (80,2%) scoren lager dan 2.500 schone reviews (82,8%).
3. Bij scheve data **misleidt accuracy**: bij 95/5 haalt het model 95% op een even scheve testset (net zoveel als "altijd positief zeggen"), maar vindt het 2 van de 100 negatieve berichten.

## Praktisch product: klantberichten-sorteerder (stap 10)
Sorteert klantberichten in klacht / vraag / compliment (`klanten_app.py`). Getoetst op 160 verzonnen, zelf
gelabelde webwinkelberichten met 5-voudige kruisvalidatie (5 seeds):

| Aanpak | Goed (3 soorten) | Goed (klacht vs. compliment) | Klachten gevonden |
|---|---|---|---|
| Boekenmodel, geen klantdata | n.v.t. | 76% | 73% |
| Eigen data (±128), standaardmodel | 64% | 63% | 75% |
| Eigen data, model voor weinig data | 77% | 74% | 85% |
| Eigen data + kennis boekenmodel | **81%** | **81%** | 81% |

Leercurve (combinatie): 32 → 64 → 96 → 128 eigen berichten geeft 71% → 76% → 79% → 81%.
Conclusie: algemene data alleen is niet genoeg (geen vragen, kwart van de klachten gemist), weinig eigen data
alleen ook niet; de combinatie wint, en meer eigen data helpt nog steeds.

## Discussie (beperkingen)
- **Labels uit sterren** bevatten al ruis vóór ons experiment (bijv. een 4-sterrenreview die "langdradig" en "helaas" zegt). De echte "0% fout" bestaat dus niet.
- **Geen neutrale klasse:** 3-sterrenreviews zijn weggelaten; het model kan niet "neutraal" zeggen.
- **Domeinverschil:** het model is getraind op boekreviews. Klantberichten ("Mijn pakket is nooit aangekomen") worden slecht herkend: woorden als *ontevreden* en *bestelling* hebben bijna geen gewicht. Conclusies over bedrijven zijn daarom een vertaling, geen directe meting bij een bedrijf.
- **Eenvoudig model:** TF-IDF + Logistic Regression telt woorden en begrijpt geen ontkenning ("niet slecht") of sarcasme. Grotere taalmodellen kunnen dat beter, maar zijn óók afhankelijk van data.
- **Kunstmatige ruis:** in B zijn labels willekeurig omgedraaid. In het echt zijn fouten vaak niet willekeurig (bijv. juist twijfelgevallen), wat een ander effect kan hebben.
- **Eén dataset, één taal.** Herhalen met echte bedrijfsdata (`data/eigen/`) zou de conclusie sterker maken.
- **Klantberichten verzonnen:** de 160 berichten van stap 10 zijn zelf geschreven en door één persoon gelabeld;
  echte berichten zijn langer en rommeliger. Met 160 berichten is elke score een paar procentpunt onzeker.

## Conclusie (aanzet)
Met hetzelfde model en dezelfde testset bepaalde **alleen de data** of het model 51% of 87% goed had,
en of het 2% of 86% van de negatieve berichten vond. De invloed van data op AI is dus **goed aantoonbaar en groot**.

Voor bedrijven betekent dit:
1. **Eigen data** uit het eigen domein is nodig: een model op andermans data (boeken) werkt slecht op klantberichten.
2. **Genoeg** data: onder ±1.000 voorbeelden is het model merkbaar slechter en minder betrouwbaar; daarna levert meer data steeds minder op.
3. **Goede labels** zijn soms meer waard dan méér data: controleren door mensen loont zodra een flink deel fout is.
4. **Scheve verdeling** (veel tevreden klanten, weinig klachten) vraagt om de juiste meetmaat (recall voor klachten, F1) en om extra klachtvoorbeelden. Anders lijkt een model goed terwijl het de belangrijkste berichten mist.

Het algoritme zelf is gratis te downloaden. Het verschil zit in de **data**: wie veel, goede en eigen data heeft, heeft een voorsprong.

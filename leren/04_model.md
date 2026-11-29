# Stap 4 – Het model trainen

## Waarom deze stap?
Nu bouwen we het eigenlijke AI-model. We laten het **leren van voorbeelden**:
22.000 reviews met het juiste antwoord erbij. Daarna kijken we of het ook reviews
goed kan beoordelen die het nog nooit gezien heeft.

## Het grote plaatje

```
  TRAINEN (fit)                                VOORSPELLEN (predict)
  ─────────────                                ─────────────────────
  20.028 reviews + labels                      nieuwe tekst, zónder label
          │                                            │
          ▼                                            ▼
  ┌─────────────────┐                          ┌─────────────────┐
  │ TF-IDF          │  tekst → getallen        │ TF-IDF          │
  └─────────────────┘                          └─────────────────┘
          │                                            │
          ▼                                            ▼
  ┌─────────────────┐                          ┌─────────────────┐
  │ Logistic        │  leert een gewicht       │ Logistic        │  telt gewichten op
  │ Regression      │  per woord               │ Regression      │  → kans op positief
  └─────────────────┘                          └─────────────────┘
                                                       │
                                                       ▼
                                               "positief" (93%)
```

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Feature** (kenmerk) | Eén getal dat iets over een voorbeeld zegt. Bij ons: één feature per woord. Ons model kent 53.608 woorden, dus elke review wordt een rij van 53.608 getallen (bijna allemaal 0). |
| **TF-IDF** | Manier om tekst in getallen om te zetten. Een woord krijgt een hoog getal als het vaak in déze review staat (TF), maar zeldzaam is in alle reviews samen (IDF). |
| **Logistic Regression** | Het model zelf. Het geeft elk woord een **gewicht**: positief = wijst op positief, negatief = wijst op negatief. Voor een nieuwe tekst telt het de gewichten op en zet dat om in een kans tussen 0% en 100%. |
| **Trainen** (`fit`) | Het model zoekt de gewichten die op de trainset zo vaak mogelijk het goede antwoord geven. |
| **Voorspellen** (`predict`) | Het getrainde model geeft een label aan een nieuwe tekst. |
| **Trainset / testset** | Oefenopgaven / toets. Het model leert alleen van de trainset en wordt beoordeeld op de testset. |
| **Accuracy** | Het percentage voorspellingen dat goed is. |
| **Overfitting** | Het model heeft de trainset "uit zijn hoofd geleerd". Het scoort daar veel beter dan op nieuwe data. |
| **Pipeline** | Een lopende band die TF-IDF en Logistic Regression aan elkaar koppelt: tekst erin, label eruit. |

## TF-IDF – simpel voorbeeld
Draai `python src/oefening_tfidf.py`. Met drie zinnetjes zie je:

|  | boek | mooi | saai | verhaal |
|---|---|---|---|---|
| mooi boek | 0.71 | 0.71 | 0 | 0 |
| saai boek | 0.61 | 0 | **0.80** | 0 |
| mooi mooi verhaal | 0 | 0.84 | 0 | 0.55 |

In "saai boek" krijgt **saai** een hoger getal dan **boek**, omdat "boek" ook in een
andere zin staat en dus minder bijzonder is.

## Waarom splitsen in train en test?
Stel: je leraar geeft je 100 oefenopgaven, en op de toets staan **precies dezelfde**
opgaven. Dan haal je misschien een 10, maar weet je niet of je de stof snapt. Misschien
heb je de antwoorden gewoon onthouden.

Bij AI is het hetzelfde. Daarom houden we een deel apart (de **testset**) dat het model
tijdens het trainen **nooit** te zien krijgt. Alleen de score daarop is eerlijk.

Wij gebruiken de verdeling van de makers (90% train / 10% test). Die ligt vast,
en dat is belangrijk voor het experiment: elke meting gebruikt dezelfde toets.

## Onze resultaten

| | Accuracy |
|---|---|
| Trainset | 92,6% |
| **Testset** | **87,1%** |

Het verschil van ±5 procentpunt is **overfitting**: het model doet het iets beter op
reviews die het al kent. Dat is normaal. Een heel groot verschil (bijv. 100% vs. 60%)
zou een probleem zijn.

Ter vergelijking: als het model gewoon zou **gokken**, haalt het 50% (want de data is 50/50).

## Wat heeft het model geleerd?
**Wijst op negatief:** niet, helaas, weinig, jammer, geen, ongeloofwaardig, aardig, slecht, saai, oppervlakkig, langdradig…
**Wijst op positief:** heerlijk, genoten, aanrader, prachtig, geweldig, goed, mooi, waard…

Een paar opvallende woorden. Die kun je goed gebruiken in je presentatie:
- **"aardig"** wijst op *negatief*. In boekreviews betekent "aardig" vaak "het was wel oké, maar niet meer dan dat".
- **"leggen"** wijst op *positief*. Mensen schrijven vaak "ik kon het boek niet weg**leggen**".
- **"niet"** wijst sterk op *negatief*. Daardoor denkt het model dat *"Het boek was niet slecht"* negatief is!

Het model **begrijpt** dus niets. Het telt welke woorden vaak samen voorkomen met
welk label. Het leert alleen wat **in de data** zit. Dat is precies de kern van je pws.

---

## Controlevragen
1. Waarom mag het model de testset tijdens het trainen niet zien?
2. Ons model haalt 92,6% op de trainset en 87,1% op de testset. Hoe heet dat verschil, en welke van de twee getallen noem je in je verslag als "de score van het model"?
3. Leg in je eigen woorden uit waarom het model *"Het boek was niet slecht"* als negatief ziet.

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Dan kan het de antwoorden "onthouden" en lijkt het beter dan het is. De testset moet
   nieuwe, onbekende reviews bevatten, net als bij een echte toets.
2. Overfitting. In je verslag noem je de score op de **testset** (87,1%), want alleen die
   zegt hoe goed het model is op reviews die het nog niet kent.
3. Het model kijkt naar losse woorden, niet naar zinnen. "niet" en "slecht" hebben allebei
   een negatief gewicht, dus de optelling wordt negatief. Dat "niet slecht" samen juist
   positief is, weet het model niet. Het begrijpt de betekenis niet, het telt woorden.
</details>

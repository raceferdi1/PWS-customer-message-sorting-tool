# Stap 3 – Data verkennen

## Waarom deze stap?
Een kok proeft de ingrediënten voordat hij gaat koken. Een datawetenschapper
**bekijkt de data** voordat hij een model traint. Zit er rommel in? Is de data
eerlijk verdeeld? Zijn er dubbele voorbeelden? Wat je hier niet ontdekt, merk je
later alleen nog aan een model dat raar doet, en dan weet je niet waarom.

In het Engels heet dit *Exploratory Data Analysis* (EDA).

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Verdeling** | Hoe vaak komt elke waarde voor? Bijv. hoeveel reviews per aantal sterren. |
| **Gebalanceerd** | Alle klassen komen (ongeveer) even vaak voor. Onze data: 50% / 50%. |
| **Gemiddelde** | Alles optellen en delen door het aantal. Gevoelig voor uitschieters. |
| **Mediaan** | De middelste waarde als je alles op volgorde zet. Niet gevoelig voor uitschieters. |
| **Uitschieter** | Een waarde die heel anders is dan de rest (een review van 1 of 3.500 woorden). |
| **Duplicaat** | Hetzelfde voorbeeld dat twee keer in de data staat. |
| **Datalek** (*data leakage*) | Het model heeft een testvoorbeeld tijdens het trainen al gezien, bijvoorbeeld door een duplicaat. Dan lijkt het beter dan het echt is. |

### Gemiddelde vs. mediaan – simpel voorbeeld
Vijf reviews met 10, 20, 30, 40 en **1000** woorden:
- gemiddelde = (10+20+30+40+1000) / 5 = **220** woorden
- mediaan = de middelste = **30** woorden

Die ene lange review trekt het gemiddelde omhoog. De mediaan zegt beter hoe lang een
*normale* review is. Bij onze data: gemiddelde 226, mediaan 153 (negatief).

## Wat we gevonden hebben

| Vraag | Antwoord |
|---|---|
| Hoeveel reviews? | 22.252 (train 20.028, test 2.224) |
| Gebalanceerd? | Ja: precies 50/50 in train én test. Dat hebben de makers zo gekozen. |
| Sterren | 1★ 2.493 · 2★ 8.633 · 4★ 6.762 · 5★ 4.364 |
| Lengte (mediaan) | negatief 153 woorden, positief 200 woorden |
| Leeg of dubbel? | 0 lege, 0 dubbele reviews → geen datalek door duplicaten |
| Rommel? | o.a. een review van alleen een link, één van alleen `454t654yg...`, een paar Engelstalige reviews |

**Opvallend 1:** driekwart van de negatieve reviews heeft **2** sterren, niet 1.
Ze zijn vaak "een beetje negatief". Die zijn moeilijker te herkennen dan
"dit is het slechtste boek ooit".

**Opvallend 2:** positieve reviews zijn gemiddeld langer. Mensen schrijven
blijkbaar meer als ze enthousiast zijn.

### Wat doen we met de rommel?
Wij **laten de data zoals hij is**. Waarom?
1. Het gaat om heel weinig reviews (een paar tientallen van de 22.252, minder dan 0,5%).
2. Andere onderzoekers gebruiken precies deze dataset. Als wij niets weghalen,
   kunnen we onze resultaten met de hunne vergelijken.
3. Echte bedrijfsdata is ook rommelig. Een model moet daar tegen kunnen.

Dit is een **keuze**, en die zet je in je verslag (methode + discussie).

### Let op: snelle controles zijn niet perfect
De controle "lijkt Engels" zoekt naar `" the "` én `" and "`. Die vindt 159 reviews,
maar daar zitten ook Nederlandse reviews tussen die een Engelse boektitel noemen.
Een snelle controle geeft een **indruk**, geen exact antwoord.

---

## Controlevragen
1. Waarom zeggen we voor de lengte van reviews liever de mediaan dan het gemiddelde?
2. Wat is een datalek, en waarom is het goed dat we 0 duplicaten vonden?
3. Onze data is 50/50 verdeeld. Waarom is dat in de echte wereld vaak niet zo?
   Denk aan reviews van een webwinkel.

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Er zijn een paar heel lange reviews (meer dan 3.000 woorden) die het gemiddelde omhoog trekken.
   De mediaan (de middelste waarde) heeft daar geen last van en past dus beter bij een "normale" review.
2. Een datalek betekent dat het model een testvoorbeeld al tijdens het trainen gezien heeft.
   Dan haalt het een hoge score omdat het het antwoord "kent", niet omdat het goed is.
   Bij duplicaten kan dezelfde review in train én test staan. Bij 0 duplicaten kan dat niet.
3. De meeste klanten die een review schrijven zijn tevreden, dus er zijn veel meer
   positieve dan negatieve reviews (bijv. 85/15). De makers van DBRD hebben hun data
   bewust 50/50 gemaakt. In experiment 6c onderzoeken we wat een scheve verdeling doet.
</details>

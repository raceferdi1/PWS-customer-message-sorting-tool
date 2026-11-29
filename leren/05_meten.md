# Stap 5 – Meten: hoe goed is het model precies?

## Waarom deze stap?
"87% goed" klinkt mooi, maar het zegt niet **welke** fouten het model maakt.
Voor een bedrijf maakt dat veel uit. Een klacht die gemist wordt (en dus nooit
beantwoord) is erger dan een compliment dat per ongeluk bij de klachten belandt.
En in experiment 6c gaan we zien dat accuracy je soms flink kan **misleiden**.

## De confusion matrix
Een tabel met **wat het echt was** tegenover **wat het model zei**:

|  | voorspeld positief | voorspeld negatief |
|---|---|---|
| **echt positief** | goed: 972 | fout: 140 |
| **echt negatief** | fout: 148 | goed: 964 |

- Op de **diagonaal** (goed) staan de goede antwoorden: 972 + 964 = 1.936.
- **Buiten de diagonaal** (fout) staan de fouten: 140 positieve reviews die het model negatief noemde, en 148 andersom.

## De scores

| Score | Vraag | Berekening (voor positief) | Ons model |
|---|---|---|---|
| **Accuracy** | Welk deel van álle antwoorden is goed? | (972 + 964) / 2.224 | 87,1% |
| **Precisie** | Als het model "positief" zegt, hoe vaak klopt dat? | 972 / (972 + 148) | 86,8% |
| **Recall** | Van alle échte positieve, hoeveel vond het model? | 972 / (972 + 140) | 87,4% |
| **F1-score** | Eén getal dat precisie en recall combineert | 2 × P × R / (P + R) | 87,1% |

**Ezelsbruggetje:**
- **Precisie** kijkt naar de **kolom** (alles wat het model "positief" noemde).
- **Recall** kijkt naar de **rij** (alles wat echt positief was).

### Simpel voorbeeld: een spamfilter
- **Hoge precisie, lage recall:** alles wat in je spammap belandt is echt spam, maar er komt nog veel spam in je inbox door.
- **Hoge recall, lage precisie:** alle spam wordt gevangen, maar ook belangrijke mails van school belanden in de spammap.

Wat belangrijker is, hangt af van de situatie. Daar moet een bedrijf over nadenken.

## Let op: waarom accuracy kan misleiden
Stel: een bedrijf heeft 1.000 berichten, waarvan **950 positief** en **50 klachten**.
Een "dom" model dat **altijd** "positief" zegt:
- accuracy = 950 / 1.000 = **95%**
- recall voor klachten = 0 / 50 = **0%**

95% accuracy en tóch nutteloos: het vindt geen enkele klacht! Daarom kijken we in
experiment 6c ook naar de **recall van negatief** en de **F1-score (macro)**.
Macro betekent dat het gemiddelde van F1-positief en F1-negatief wordt genomen,
zodat het kleine label even zwaar meetelt.

## Wat we ontdekt hebben

**1. Het model is even goed in positief als in negatief.**
Precisie en recall zijn allemaal ±87%. Logisch, want de trainingsdata was 50/50.

**2. "Twijfelreviews" zijn moeilijker.**

| Sterren | 1★ | 2★ | 4★ | 5★ |
|---|---|---|---|---|
| Accuracy | 93% | 85% | 84% | 93% |

Bij heel boze (1★) of heel blije (5★) reviews heeft het model het vaak goed.
Bij 2★ en 4★ zit de schrijver meer in het midden, met zinnen als "aardig, maar…",
en dan gaat het vaker mis.

**3. Korte reviews zijn níet moeilijker.**
Reviews onder de 20 woorden: 89,8% goed. Maar let op: dat zijn er maar **49**.
Bij zo'n klein groepje kan toeval een grote rol spelen. Een paar reviews meer of minder
goed, en het percentage verandert flink. **Hoe kleiner de groep, hoe minder betrouwbaar het percentage.**

**4. Soms heeft het model gelijk en het label niet!**
De "zekerste fout" is deze review met **4 sterren** (dus label: positief):
> *"Helaas waren er momenten dat ik er mijn aandacht niet meer bij kon houden,
> wellicht kwam dit doordat sommige passages iets te langdradig waren."*

Het model zegt negatief (99% zeker). Eerlijk gezegd klinkt de tekst ook negatief.
Het label komt uit de sterren, en die passen hier niet bij de tekst. Dit is **ruis
in de labels**, en die zit dus al in de originele data. In experiment 6b voegen we
er expres nog meer aan toe.

---

## Controlevragen
1. Een model voor klantenservice moet klachten vinden. Wat is belangrijker: een hoge **precisie** of een hoge **recall** voor "klacht"? Leg uit.
2. Waarom kan een model met 95% accuracy toch slecht zijn?
3. Het model scoort 89,8% op korte reviews en 85,6% op lange. Kun je concluderen dat korte reviews makkelijker zijn? Waarom wel/niet?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Meestal **recall**: je wilt zo min mogelijk klachten missen, want een gemiste klacht
   is een boze klant. Als er af en toe een compliment tussen de klachten zit (lagere
   precisie), kost dat alleen een medewerker een paar seconden.
2. Als de data scheef is (bijv. 95% positief), haalt een model dat **altijd** "positief"
   zegt al 95%. Het vindt dan geen enkele negatieve review (recall negatief = 0%).
   Daarom kijk je ook naar recall per label en de F1-score.
3. Nee, niet met zekerheid. Er zitten maar 49 korte reviews in de testset. Bij zo'n
   kleine groep kan het verschil door toeval komen. Je zou meer korte reviews moeten
   testen om het zeker te weten.
</details>

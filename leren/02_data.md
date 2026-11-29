# Stap 2 – De data: waar komt hij vandaan?

## Waarom deze stap?
Een AI-model leert **alleen** van voorbeelden. Als je wilt weten hoe goed een
model is, moet je dus eerst weten waar de voorbeelden vandaan komen, hoe ze
gemaakt zijn en wat erin kan misgaan. Dat is precies het onderwerp van je pws.

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Dataset** | Een verzameling voorbeelden, hier: reviews. |
| **Label** | Het "juiste antwoord" bij een voorbeeld, hier: `positief` of `negatief`. |
| **Gesuperviseerd leren** (*supervised learning*) | Het model leert van voorbeelden mét label: "deze tekst → positief". Net als oefenen met een antwoordenboekje. |
| **CSV** | *Comma Separated Values*: een tabel als tekstbestand, met kolommen gescheiden door komma's. Excel en pandas kunnen het allebei openen. |
| **Licentie** | De regels voor wat je met de data mag doen. |
| **Anonimiseren** | Persoonsgegevens (namen, e-mails, nummers) uit data verwijderen. |

## Onze dataset: DBRD
De **Dutch Book Review Dataset** is gemaakt door Benjamin van der Burgh en Suzan
Verberne (Universiteit Leiden). Ze hebben boekrecensies verzameld van de
Nederlandse boekensite **Hebban**.

- 118.516 reviews in totaal, waarvan **22.252 met een label**. Alleen die gebruiken wij.
- De makers hebben de reviews al verdeeld in een **trainset** (20.028) en een **testset** (2.224).
- Beide zijn precies **50% positief en 50% negatief**.
- Licentie: **CC BY-NC-SA 4.0**. Je mag de data gratis gebruiken als het niet commercieel is (een pws is dat niet) en als je de makers noemt.

**Bronvermelding (APA) voor je verslag:**
> van der Burgh, B., & Verberne, S. (2019). *The merits of Universal Language Model
> Fine-tuning for Small Datasets – a case with Dutch book reviews*. arXiv:1910.00896.
> Dataset: https://github.com/benjaminvdb/DBRD

### Hoe zijn de labels gemaakt? (belangrijk voor je pws!)
Niemand heeft alle 22.252 reviews gelezen en een label gegeven. Het label is
**automatisch afgeleid uit het aantal sterren** dat de schrijver gaf:

| Sterren | Label |
|---|---|
| ★ of ★★ | negatief |
| ★★★ | **weggelaten** (neutraal) |
| ★★★★ of ★★★★★ | positief |

Hier volgen al twee dingen uit die je in je **discussie** kunt gebruiken:
1. **De labels zijn niet perfect.** Iemand kan 2 sterren geven en toch schrijven
   *"Ik vond het boek niet slecht"*. Dat zie je echt in de testset. Zulke "ruis"
   zit dus al in de data voordat wij er iets aan doen.
2. **Het model heeft nooit neutrale reviews gezien.** Typ je straks een neutraal bericht in,
   dan móét het toch kiezen tussen positief en negatief.

### Van boeken naar bedrijven
Onze data gaat over **boeken**, maar je hoofdvraag gaat over **bedrijven**. Een
model dat op boekreviews getraind is, kent woorden als "spannend" en
"personages", maar misschien niet "levertijd" of "retour". Dat heet een
**domeinverschil**. Daarom kun je in `data/eigen/` later echte (geanonimiseerde)
bedrijfsberichten toevoegen. Daarmee kun je testen hoe groot dat verschil is.

## Hoe ziet de data eruit?
Na `stap2_download_data.py` staat alles in één tabel, `data/ruw/dbrd.csv`:

| id | tekst | label | sterren | split_origineel |
|---|---|---|---|---|
| 1 | Crime & summer staat op de cover. … | positief | 4 | train |
| 2 | Door de Hebban Zomerlezenactie … | negatief | 2 | train |

Je kunt `dbrd.csv` in VS Code openen, maar met 33 MB is hij groot. Met pandas
gaat bekijken makkelijker:
```python
tabel = pd.read_csv("data/ruw/dbrd.csv")
tabel.shape        # (aantal rijen, aantal kolommen)
tabel.head()       # de eerste 5 rijen
tabel.iloc[0]      # de rij op positie 0
```

## Privacy
- Bij de originele dataset zit ook een bestand met links naar de reviews op Hebban. Die
  **gebruiken wij bewust niet**, zodat schrijvers niet terug te vinden zijn.
- De berichten in `data/eigen/voorbeeld_eigen_berichten.csv` zijn **verzonnen**.
- Echte bedrijfsberichten eerst anonimiseren (zie `data/eigen/LEESMIJ.md`).

---

## Controlevragen
1. Wat is een label, en waarom heeft een model bij gesuperviseerd leren labels nodig?
2. De labels in DBRD komen uit het aantal sterren. Noem één nadeel daarvan.
3. Waarom werkt een model dat op boekreviews getraind is misschien minder goed op klantberichten van een webwinkel?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Een label is het juiste antwoord bij een voorbeeld (bijv. "positief"). Het model
   leert door zijn eigen voorspelling te vergelijken met het label. Zonder label weet
   het niet wat goed of fout is.
2. Sterren en tekst kloppen niet altijd met elkaar. Iemand geeft 2 sterren maar schrijft
   vrij positief. Dan staat er een "fout" label in de data (ruis). Ander nadeel:
   neutrale reviews (3 sterren) zitten er niet in.
3. Door het **domeinverschil**: in klantberichten staan andere woorden (levering,
   retour, klantenservice) dan in boekreviews. Het model heeft die woorden nooit
   gezien en weet dus niet of ze positief of negatief zijn.
</details>

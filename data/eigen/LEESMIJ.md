# Eigen berichten toevoegen

In deze map kun je later berichten of reviews van een echt bedrijf zetten, als CSV-bestand.

## Formaat
Het bestand moet minstens twee kolommen hebben:

| tekst | label |
|---|---|
| De bestelling kwam snel, top! | positief |
| Pakket nooit aangekomen. | negatief |

- `label` mag alleen `positief` of `negatief` zijn. Hoofdletters en spaties eromheen worden vanzelf netjes gemaakt.
- Opslaan vanuit Excel ("CSV (gescheiden door lijstscheidingsteken)") werkt ook: het script herkent `;` als scheidingsteken.
- Kijk naar `voorbeeld_eigen_berichten.csv`. Die berichten zijn **verzonnen**.

Inlezen in Python:
```python
from data_laden import laad_eigen_berichten
berichten = laad_eigen_berichten("mijn_bestand.csv")
```

## Let op: eerst anonimiseren!
Echte klantberichten bevatten vaak persoonsgegevens. Haal die **weg voordat** het bestand in deze map komt:
- namen van klanten en medewerkers → `[NAAM]`
- e-mailadressen en telefoonnummers → `[EMAIL]`, `[TELEFOON]`
- adressen, klant- en bestelnummers → `[ADRES]`, `[NUMMER]`

Vraag het bedrijf ook om toestemming. Leg uit dat je de berichten alleen voor je profielwerkstuk gebruikt.

## Map `bedrijven/`
Vijf Excel-bestanden met **verzonnen** klantberichten (60 per bestand: 20 klachten, 20 vragen, 20 complimenten),
op naam van bol, Coolblue, NS, Albert Heijn en KPN. Ze komen **niet** van die bedrijven en zeggen niets over hun echte
service; de naam maakt de berichten alleen herkenbaar. Vermeld dat in je verslag.
Je kunt ze uploaden in `klanten_app.py` (om van te leren of om te sorteren).

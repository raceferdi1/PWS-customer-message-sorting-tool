# ============================================================
# Stap 2 - De dataset downloaden en omzetten naar één CSV-bestand
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap2_download_data.py
#
# Wat doet dit script?
#   1. Het downloadt de Dutch Book Review Dataset (DBRD) als één
#      ingepakt bestand (.tgz, ongeveer 75 MB) naar data/ruw/.
#   2. Het leest alle reviews MET label uit dat pakket.
#   3. Het slaat ze op als één overzichtelijke tabel: data/ruw/dbrd.csv
#
# Bron:     B. van der Burgh & S. Verberne (2019), https://github.com/benjaminvdb/DBRD
# Licentie: CC BY-NC-SA 4.0 -> gratis voor niet-commercieel gebruik,
#           zolang je de makers noemt.
# ============================================================

import tarfile             # standaard Python: ingepakte .tgz-bestanden openen
import urllib.request      # standaard Python: bestanden downloaden van internet
from pathlib import Path   # standaard Python: handig werken met mappen en bestandsnamen

import pandas as pd        # "as pd" = we noemen pandas voortaan kortweg "pd" (dat doet bijna iedereen zo)


# ---- Instellingen ------------------------------------------------------
# Namen in HOOFDLETTERS gebruiken we voor vaste instellingen die niet veranderen.

# Path(__file__) is de plek van dít bestand: .../PWS/src/stap2_download_data.py
# .parent is de map daarboven (src), en nóg een .parent is de projectmap (PWS).
# Zo vindt het script de juiste mappen, vanuit welke map je het ook start.
PROJECTMAP = Path(__file__).parent.parent
RUWE_DATA_MAP = PROJECTMAP / "data" / "ruw"   # met / plak je mapnamen aan elkaar

DOWNLOAD_URL = "https://github.com/benjaminvdb/DBRD/releases/download/v3.0/DBRD_v3.tgz"
PAKKET_BESTAND = RUWE_DATA_MAP / "DBRD_v3.tgz"
CSV_BESTAND = RUWE_DATA_MAP / "dbrd.csv"


# ---- Functies ----------------------------------------------------------
# Een functie maak je in Python met "def" (in JavaScript: "function").
# Alles wat INGESPRONGEN onder de def staat, hoort bij de functie.

def download_dataset():
    """Download het pakket, maar alleen als we het nog niet hebben."""
    if PAKKET_BESTAND.exists():
        print("Het pakket is al gedownload:", PAKKET_BESTAND.name)
        return  # stop de functie hier; er hoeft niets meer te gebeuren

    print("Bezig met downloaden (ongeveer 75 MB, dit kan even duren)...")

    # We downloaden eerst naar een tijdelijke naam en hernoemen pas als het klaar is.
    # Valt je internet halverwege weg? Dan blijft er geen half (kapot) pakket
    # achter dat het script de volgende keer voor een goed pakket zou aanzien.
    tijdelijk_bestand = RUWE_DATA_MAP / "DBRD_v3.tgz.deels"
    urllib.request.urlretrieve(DOWNLOAD_URL, tijdelijk_bestand)
    tijdelijk_bestand.rename(PAKKET_BESTAND)

    print("Klaar met downloaden.")


def lees_reviews_uit_pakket():
    """Lees alle reviews met een label uit het pakket.

    We pakken het .tgz-bestand NIET uit op de schijf (dat zouden 118.000 losse
    tekstbestandjes worden), maar lezen de bestanden rechtstreeks uit het pakket.
    """
    rijen = []  # een lege lijst; hier stoppen we straks één rij per review in

    # "with ... as pakket:" opent het bestand en sluit het automatisch als we klaar zijn.
    # "r:gz" betekent: lezen (read), en het is ingepakt met gzip.
    with tarfile.open(PAKKET_BESTAND, "r:gz") as pakket:
        for bestand in pakket:
            # bestand.name ziet er bijvoorbeeld zo uit: "DBRD/train/pos/3351_4.txt"
            # .split("/") knipt de tekst op bij elke / :
            #   -> ["DBRD", "train", "pos", "3351_4.txt"]
            delen = bestand.name.split("/")

            # We willen alleen bestanden van de vorm DBRD/<train of test>/<pos of neg>/<naam>.txt
            # "continue" betekent: sla dit bestand over en ga door met het volgende.
            if len(delen) != 4:
                continue

            map_split = delen[1]     # "train" of "test" (of "unsup")
            map_label = delen[2]     # "pos" of "neg"
            bestandsnaam = delen[3]  # bijv. "3351_4.txt"

            # De map "unsup" bevat reviews ZONDER label; die kunnen we niet gebruiken.
            if map_split != "train" and map_split != "test":
                continue

            # Alleen .txt-bestanden. Bestanden die met "._" beginnen zijn
            # verborgen rommelbestandjes van een Mac; die slaan we over.
            if not bestandsnaam.endswith(".txt") or bestandsnaam.startswith("._"):
                continue

            # De bestandsnaam bevat het id en het aantal sterren: "3351_4.txt"
            naam_zonder_txt = bestandsnaam[:-4]                  # laatste 4 tekens (".txt") weg -> "3351_4"
            id_tekst, sterren_tekst = naam_zonder_txt.split("_")  # -> "3351" en "4"

            # Lees de inhoud van het bestandje. Computers slaan tekst op als bytes;
            # .decode("utf-8") zet die bytes om naar gewone tekst (incl. letters als ë en é).
            tekst = pakket.extractfile(bestand).read().decode("utf-8")

            if map_label == "pos":
                label = "positief"
            else:
                label = "negatief"

            # Een "dictionary" (in JavaScript: object) met de gegevens van één review.
            rij = {
                "id": int(id_tekst),             # int() maakt van de tekst "3351" het getal 3351
                "tekst": tekst,
                "label": label,
                "sterren": int(sterren_tekst),
                "split_origineel": map_split,    # hoe de makers de data verdeeld hebben
            }
            rijen.append(rij)  # voeg de rij toe aan de lijst (in JavaScript: push)

    return rijen


def main():
    # Maak de map data/ruw aan als die nog niet bestaat.
    RUWE_DATA_MAP.mkdir(parents=True, exist_ok=True)

    download_dataset()

    print("Reviews uitlezen uit het pakket...")
    rijen = lees_reviews_uit_pakket()

    # Van een lijst met rijen maakt pandas een tabel ("DataFrame").
    tabel = pd.DataFrame(rijen)

    # Sorteer op id, zodat de volgorde altijd hetzelfde is (reproduceerbaar!).
    # reset_index(drop=True) nummert de rijen daarna netjes opnieuw: 0, 1, 2, ...
    tabel = tabel.sort_values("id").reset_index(drop=True)

    # Opslaan als CSV. index=False: de rijnummers hoeven niet in het bestand.
    tabel.to_csv(CSV_BESTAND, index=False, encoding="utf-8")

    print()
    print("Opgeslagen als:", CSV_BESTAND)
    print("Aantal reviews:", len(tabel))
    print()
    print("Aantal per label:")
    print(tabel["label"].value_counts())  # telt hoe vaak elke waarde voorkomt


# Hier wordt de functie main() echt uitgevoerd.
# (Alles hierboven was alleen het "klaarzetten" van functies.)
main()

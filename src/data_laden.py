# ============================================================
# Hulpbestand: functies om data in te lezen.
#
# Dit bestand draai je niet zelf. Andere scripts gebruiken het, zo:
#     from data_laden import laad_dbrd
#
# Door het inlezen op één plek te zetten, hoeven we die code niet
# in elk script opnieuw te schrijven.
# ============================================================

import io
from pathlib import Path

import pandas as pd

PROJECTMAP = Path(__file__).parent.parent
DBRD_CSV = PROJECTMAP / "data" / "ruw" / "dbrd.csv"
EIGEN_MAP = PROJECTMAP / "data" / "eigen"

# De labels die ons model kent. Andere labels in een eigen bestand geven een foutmelding.
TOEGESTANE_LABELS = ["positief", "negatief"]


def laad_dbrd():
    """Lees de Dutch Book Review Dataset in als tabel (DataFrame)."""
    if not DBRD_CSV.exists():
        # "raise" stopt het programma met een duidelijke foutmelding.
        raise FileNotFoundError(
            "data/ruw/dbrd.csv bestaat nog niet. Draai eerst: python src/stap2_download_data.py"
        )
    return pd.read_csv(DBRD_CSV, encoding="utf-8")


def lees_csv_flexibel(bron):
    """Lees een CSV-bestand in, ook als het uit een Nederlandse Excel komt.

    'bron' mag een pad zijn, of een bestand dat iemand in de website heeft geüpload.
    """
    # Als je een CSV opslaat vanuit een Nederlandse Excel, gebeuren er vaak twee dingen:
    #   - de kolommen worden gescheiden met ; in plaats van ,
    #   - de tekst wordt opgeslagen in de "Windows"-codering (cp1252) in plaats van utf-8.

    # Stap 1: lees het bestand als ruwe bytes.
    if hasattr(bron, "read"):            # een geüpload bestand
        ruwe_bytes = bron.read()
    else:                                # een pad op de computer
        ruwe_bytes = Path(bron).read_bytes()

    # Stap 2: bytes -> tekst. Eerst utf-8 proberen ("-sig" haalt een onzichtbaar
    # Excel-tekentje aan het begin weg); lukt dat niet, dan de Windows-codering.
    try:
        tekst = ruwe_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        tekst = ruwe_bytes.decode("cp1252")

    # Stap 3: kijk in de eerste regel (de kolomnamen) welk scheidingsteken er is.
    eerste_regel = tekst.split("\n", 1)[0].strip()
    if ";" in eerste_regel:
        scheidingsteken = ";"
    elif "," in eerste_regel:
        scheidingsteken = ","
    else:
        # Maar één kolom (bijv. alleen "tekst"): elke regel is dan één bericht.
        # Zo worden komma's IN een bericht niet als scheidingsteken gezien.
        regels = [regel.strip().strip('"') for regel in tekst.splitlines()[1:] if regel.strip()]
        return pd.DataFrame({eerste_regel.strip('"'): regels})

    # io.StringIO laat een gewone tekst eruitzien als een bestand, zodat pandas hem kan lezen.
    return pd.read_csv(io.StringIO(tekst), sep=scheidingsteken)


def lees_bestand(bron):
    """Lees een CSV- of Excel-bestand in (pad of geüpload bestand).

    Bij Excel gebruiken we het tabblad 'berichten' als dat bestaat, anders het eerste tabblad.
    """
    naam = str(getattr(bron, "name", bron)).lower()
    if naam.endswith((".xlsx", ".xlsm")):
        excel = pd.ExcelFile(bron)   # hiervoor is het pakket openpyxl nodig
        if "berichten" in excel.sheet_names:
            tabblad = "berichten"
        else:
            tabblad = excel.sheet_names[0]
        return excel.parse(tabblad)
    return lees_csv_flexibel(bron)


def laad_eigen_berichten(bestandsnaam, toegestane_labels=TOEGESTANE_LABELS):
    """Lees een eigen CSV-bestand uit data/eigen/ in.

    Het bestand moet minstens deze twee kolommen hebben:
        tekst  -> het bericht
        label  -> een van de toegestane labels (standaard: positief of negatief)
    """
    tabel = lees_bestand(EIGEN_MAP / bestandsnaam)
    return controleer_berichten(tabel, toegestane_labels, bestandsnaam)


def controleer_berichten(tabel, toegestane_labels, bestandsnaam="het bestand"):
    """Controleer of een tabel met berichten de juiste kolommen en labels heeft."""
    # Controle 1: zijn de verplichte kolommen er?
    for kolom in ["tekst", "label"]:
        if kolom not in tabel.columns:
            raise ValueError(
                f"Het bestand {bestandsnaam} mist de kolom '{kolom}'. "
                f"Gevonden kolommen: {list(tabel.columns)}"
            )

    # Maak de labels netjes: spaties eromheen weg en alles in kleine letters.
    # (" Positief" wordt dan "positief".)
    tabel["label"] = tabel["label"].str.strip().str.lower()

    # Controle 2: komen er labels in voor die we niet kennen?
    # .isin(...) geeft per rij True (label is goed) of False (label is fout).
    label_is_goed = tabel["label"].isin(toegestane_labels)
    foute_rijen = tabel[label_is_goed == False]
    if len(foute_rijen) > 0:
        raise ValueError(
            f"In {bestandsnaam} staan onbekende labels: {list(foute_rijen['label'].unique())}. "
            f"Toegestaan zijn alleen: {toegestane_labels}"
        )

    # Lege berichten hebben geen zin: weghalen.
    tabel = tabel[tabel["tekst"].fillna("").str.strip() != ""]

    return tabel

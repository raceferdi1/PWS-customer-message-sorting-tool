# ============================================================
# De klantberichten-sorteerder (website)
#
# Starten (vanuit de map PWS, met (.venv) aan):
#     streamlit run klanten_app.py
# Stoppen: klik in de terminal en druk op Ctrl+C.
#
# Wat doet het?
#   1. Het model LEERT van klantberichten met een label (klacht / vraag / compliment).
#      Standaard: 160 verzonnen voorbeeldberichten. Je kunt ook een eigen bestand uploaden.
#   2. Je geeft NIEUWE berichten (bestand, plakken of voorbeeld).
#   3. Het model sorteert ze: klachten bovenaan, twijfelgevallen gemarkeerd.
#   4. Je downloadt het resultaat als CSV (opent goed in Excel).
#
# Start je het op je eigen computer, dan gaat er geen bericht naar internet.
# De online versie (Streamlit Community Cloud) draait op een server van Streamlit:
# upload daar dus geen echte persoonsgegevens. Zie ONLINE_ZETTEN.md.
# ============================================================

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.model_selection import StratifiedKFold

PROJECTMAP = Path(__file__).parent
sys.path.insert(0, str(PROJECTMAP / "src"))

from data_laden import EIGEN_MAP, controleer_berichten, lees_bestand, lees_csv_flexibel  # noqa: E402
from klanten import (  # noqa: E402
    SOORTEN, TWIJFEL_GRENS, laad_boekenmodel, laad_voorbeeld_training,
    maak_klantmodel, sorteer_berichten, train_klantmodel,
)

GRAFIEKEN_MAP = PROJECTMAP / "resultaten" / "grafieken"
NAAM = {"klacht": "Klacht", "vraag": "Vraag", "compliment": "Compliment"}


# ---- Modellen (worden maar één keer geladen of getraind) ---------------------
@st.cache_resource(show_spinner="Boekenmodel laden...")
def boekenmodel():
    return laad_boekenmodel()


@st.cache_resource(show_spinner="Het model leert van de klantberichten...")
def klantmodel(teksten, labels):
    # teksten en labels zijn tuples, zodat Streamlit kan onthouden met welke data al getraind is.
    trainingsdata = pd.DataFrame({"tekst": teksten, "label": labels})
    return train_klantmodel(trainingsdata, boekenmodel())


@st.cache_data(show_spinner="Betrouwbaarheid meten...")
def kruisvalidatie(teksten, labels):
    """Toets het model eerlijk: train op 4/5 van de berichten, toets op de rest, 5 keer.

    Elke ronde maken we zelf een NIEUW klantmodel. (De kant-en-klare functie van scikit-learn
    kopieert het model en zou daarbij ook een ongetrainde kopie van het boekenmodel maken.)
    """
    teksten = pd.Series(teksten)
    labels = pd.Series(labels)
    voorspeld = np.empty(len(teksten), dtype=object)
    groepjes = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    for train_rijen, toets_rijen in groepjes.split(teksten, labels):
        model = maak_klantmodel(boekenmodel())
        model.fit(teksten.iloc[train_rijen], labels.iloc[train_rijen])
        voorspeld[toets_rijen] = model.predict(teksten.iloc[toets_rijen])
    return voorspeld


# ---- Pagina ------------------------------------------------------------------
st.set_page_config(page_title="Klantberichten-sorteerder", layout="wide")
st.title("Klantberichten-sorteerder")
st.write("Sorteert klantberichten automatisch in **klacht**, **vraag** of **compliment**, "
         "zodat de klachten als eerste opgepakt kunnen worden.")
st.caption("Dit is een schoolproject (profielwerkstuk). De voorbeeldberichten zijn verzonnen. "
           "Upload geen berichten met namen, e-mailadressen of andere persoonsgegevens: "
           "deze website kan online draaien.")

# ---- Zijbalk: waar leert het model van? ----------------------------------------
with st.sidebar:
    st.header("1. Waar leert het model van?")
    bron = st.radio("Trainingsdata", ["Voorbeeld: 160 verzonnen berichten", "Eigen bestand met labels"],
                    label_visibility="collapsed", key="trainingsbron")
    trainingsdata = None
    if bron.startswith("Voorbeeld"):
        trainingsdata = laad_voorbeeld_training()
        st.caption("Verzonnen berichten van een webwinkel, zelf gelabeld. Bedoeld om te laten zien hoe het werkt.")
    else:
        st.caption("CSV- of Excel-bestand met de kolommen **tekst** en **label** (klacht, vraag of compliment). "
                   "Opslaan vanuit Excel mag ook.")
        bestand = st.file_uploader("Trainingsbestand", type=["csv", "xlsx"], key="training_upload")
        if bestand is not None:
            try:
                trainingsdata = controleer_berichten(lees_bestand(bestand), SOORTEN, bestand.name)
            except ValueError as fout:
                st.error(str(fout))

    if trainingsdata is None:
        st.info("Upload een trainingsbestand om verder te gaan.")
        st.stop()   # de rest van de pagina pas tonen als er trainingsdata is

    telling = trainingsdata["label"].value_counts()
    st.write(f"**{len(trainingsdata)} berichten** om van te leren:")
    for soort in SOORTEN:
        st.write(f"{NAAM[soort]}: {telling.get(soort, 0)}")
    if telling.reindex(SOORTEN).fillna(0).min() < 20:
        st.warning("Minder dan 20 voorbeelden van een soort: het model zal vaak twijfelen. "
                   "Meer gelabelde berichten = beter model (zie experiment A).")
    st.divider()
    st.caption(f"Twijfel = het model is minder dan {TWIJFEL_GRENS:.0%} zeker. "
               "Laat zo'n bericht door een medewerker nakijken.")

model = klantmodel(tuple(trainingsdata["tekst"]), tuple(trainingsdata["label"]))

tab_sorteren, tab_een, tab_betrouwbaar = st.tabs(["Berichten sorteren", "Eén bericht", "Hoe betrouwbaar?"])

# ---- Tab 1: veel berichten sorteren ------------------------------------------
with tab_sorteren:
    st.subheader("2. Welke berichten wil je sorteren?")
    invoer = st.radio("Invoer", ["Voorbeeldberichten (16)", "Bestand uploaden", "Plakken"],
                      horizontal=True, label_visibility="collapsed", key="invoer")
    teksten = []
    if invoer.startswith("Voorbeeld"):
        teksten = lees_csv_flexibel(EIGEN_MAP / "nieuwe_berichten_voorbeeld.csv")["tekst"].tolist()
    elif invoer == "Bestand uploaden":
        nieuw = st.file_uploader("CSV- of Excel-bestand met berichten (één bericht per rij)", type=["csv", "xlsx"], key="nieuw_upload")
        if nieuw is not None:
            tabel = lees_bestand(nieuw)
            if "tekst" in tabel.columns:
                kolom = "tekst"
            else:
                kolom = st.selectbox("In welke kolom staan de berichten?", tabel.columns)
            teksten = tabel[kolom].dropna().astype(str).tolist()
    else:
        geplakt = st.text_area("Eén bericht per regel", height=160, key="geplakt",
                               placeholder="Mijn pakket is nog niet aangekomen.\nHebben jullie dit ook in het rood?")
        teksten = [regel.strip() for regel in geplakt.splitlines() if regel.strip()]

    if teksten:
        resultaat = sorteer_berichten(model, teksten)

        st.subheader("3. Resultaat")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Klachten", int((resultaat["soort"] == "klacht").sum()))
        k2.metric("Vragen", int((resultaat["soort"] == "vraag").sum()))
        k3.metric("Complimenten", int((resultaat["soort"] == "compliment").sum()))
        k4.metric("Twijfel", int(resultaat["twijfel"].sum()))

        f1, f2 = st.columns([3, 1])
        gekozen = f1.multiselect("Laat zien", SOORTEN, default=SOORTEN, format_func=lambda s: NAAM[s])
        alleen_twijfel = f2.checkbox("Alleen twijfelgevallen")
        zichtbaar = resultaat[resultaat["soort"].isin(gekozen)]
        if alleen_twijfel:
            zichtbaar = zichtbaar[zichtbaar["twijfel"]]

        tonen = pd.DataFrame({
            "soort": zichtbaar["soort"].map(NAAM),
            "zekerheid": zichtbaar["zekerheid"] * 100,
            "twijfel": zichtbaar["twijfel"],
            "bericht": zichtbaar["tekst"],
        })
        st.dataframe(
            tonen, hide_index=True, width="stretch",
            column_config={
                "soort": st.column_config.TextColumn("Soort", width="small"),
                "zekerheid": st.column_config.ProgressColumn("Zekerheid", format="%.0f%%", min_value=0, max_value=100, width="small"),
                "twijfel": st.column_config.CheckboxColumn("Nakijken?", width="small"),
                "bericht": st.column_config.TextColumn("Bericht", width="large"),
            },
        )

        # Downloaden: met ; en utf-8-sig, zodat een Nederlandse Excel het meteen goed opent.
        download = resultaat.copy()
        download["zekerheid"] = (download["zekerheid"] * 100).round(1)
        csv_bytes = download.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button("Download als CSV (voor Excel)", data=csv_bytes,
                           file_name="gesorteerde_berichten.csv", mime="text/csv")

# ---- Tab 2: één bericht ---------------------------------------------------------
with tab_een:
    bericht = st.text_input("Typ een klantbericht", key="een_bericht",
                            placeholder="Bijvoorbeeld: Waar blijft mijn bestelling?")
    if bericht.strip():
        uitkomst = sorteer_berichten(model, [bericht]).iloc[0]
        st.markdown(f"### {NAAM[uitkomst['soort']]}")
        if uitkomst["twijfel"]:
            st.warning("Het model twijfelt. Laat dit bericht nakijken door een medewerker.")
        for soort in SOORTEN:
            kans = float(uitkomst[f"kans_{soort}"])
            st.progress(kans, text=f"{NAAM[soort]}: {kans:.0%}")

# ---- Tab 3: betrouwbaarheid -------------------------------------------------------
with tab_betrouwbaar:
    st.write("Hoe goed sorteert het model berichten die het **nog niet gezien** heeft? "
             "We toetsen met *kruisvalidatie*: train op 4/5 van de trainingsberichten, toets op de rest, "
             "en doe dat 5 keer zodat elk bericht één keer getoetst wordt.")
    if telling.reindex(SOORTEN).fillna(0).min() < 5:
        st.info("Te weinig berichten per soort (minimaal 5) om de betrouwbaarheid te meten.")
    else:
        voorspeld = kruisvalidatie(tuple(trainingsdata["tekst"]), tuple(trainingsdata["label"]))
        echt = trainingsdata["label"].to_numpy()
        m1, m2 = st.columns(2)
        m1.metric("Goed gesorteerd", f"{np.mean(voorspeld == echt):.0%}")
        m2.metric("Klachten gevonden (recall)", f"{np.mean(voorspeld[echt == 'klacht'] == 'klacht'):.0%}")

        st.markdown("**Confusion matrix**: rijen = wat het echt was, kolommen = wat het model zei")
        matrix = pd.crosstab(pd.Series(echt, name="echt"), pd.Series(voorspeld, name="model zei"))
        matrix = matrix.reindex(index=SOORTEN, columns=SOORTEN, fill_value=0)
        st.dataframe(matrix, width="content")

        if bron.startswith("Voorbeeld"):
            st.caption("Let op: de voorbeeldberichten zijn verzonnen en kort. Met echte klantberichten "
                       "kan de score hoger of lager uitvallen.")

    for bestand, uitleg in [
        ("stap10_klanten_vergelijking.png", "**Welke aanpak werkt het best?** Gemeten op de 160 voorbeeldberichten."),
        ("stap10_klanten_leercurve.png", "**Hoeveel berichten moet een bedrijf labelen?**"),
    ]:
        pad = GRAFIEKEN_MAP / bestand
        if pad.exists():
            st.markdown(uitleg)
            st.image(str(pad), width=720)

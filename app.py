# ============================================================
# Stap 8 - De demowebsite voor de presentatieavond
#
# Starten (vanuit de map PWS, met (.venv) aan):
#     streamlit run app.py
# Je browser opent vanzelf (meestal op http://localhost:8501).
# Stoppen: klik in de terminal en druk op Ctrl+C.
#
# Streamlit maakt van een gewoon Python-script een website.
# Elke keer dat een bezoeker iets doet (een knop indrukt, tekst typt),
# draait Streamlit dit hele script opnieuw van boven naar beneden.
# ============================================================

import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

# Zorg dat Python onze eigen bestanden in de map src/ kan vinden.
PROJECTMAP = Path(__file__).parent
sys.path.insert(0, str(PROJECTMAP / "src"))

from data_laden import laad_dbrd          # noqa: E402  (import na sys.path, dat is hier de bedoeling)
from model import maak_model, MODEL_BESTAND  # noqa: E402

GRAFIEKEN_MAP = PROJECTMAP / "resultaten" / "grafieken"

VOORBEELDEN = {
    "Enthousiast": "Wat een prachtig boek, ik kon het niet wegleggen. Echt een aanrader!",
    "Teleurgesteld": "Saai en voorspelbaar. De personages waren oppervlakkig, ik ben teleurgesteld.",
    "Niet slecht": "Het was niet slecht, maar ook niet geweldig.",
    "Klantbericht": "Mijn pakket is nooit aangekomen.",
    "Sarcasme": "Wat een diepgaand boek zeg, de personages zijn geen eens goed uitgewerkt.",
}


# ---- Model inladen --------------------------------------------------------
# @st.cache_resource: laad het model maar ÉÉN keer, niet bij elke klik opnieuw.
@st.cache_resource
def laad_model():
    if MODEL_BESTAND.exists():
        return joblib.load(MODEL_BESTAND)
    # Nog geen opgeslagen model? Dan trainen we het hier (duurt een paar seconden).
    tabel = laad_dbrd()
    trainset = tabel[tabel["split_origineel"] == "train"]
    model = maak_model()
    model.fit(trainset["tekst"], trainset["label"])
    MODEL_BESTAND.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_BESTAND)
    return model


def woord_bijdragen(model, tekst):
    """Welke woorden duwden de beslissing richting positief of negatief?

    Bijdrage van een woord = TF-IDF-getal van dat woord in deze tekst x gewicht van het woord.
    Positief getal = duwt richting 'positief', negatief getal = richting 'negatief'.
    """
    tfidf = model.named_steps["tekst_naar_getallen"]
    classificatie = model.named_steps["classificatie"]
    getallen = tfidf.transform([tekst])          # de tekst als rij getallen
    woordenlijst = tfidf.get_feature_names_out()
    gewichten = classificatie.coef_[0]

    rijen = []
    for kolom in getallen.nonzero()[1]:          # alleen de woorden die echt in de tekst staan
        rijen.append({
            "woord": woordenlijst[kolom],
            "bijdrage": getallen[0, kolom] * gewichten[kolom],
        })
    if not rijen:
        return pd.DataFrame(columns=["woord", "bijdrage"])
    return pd.DataFrame(rijen).sort_values("bijdrage")


def kies_voorbeeld(tekst):
    """Wordt aangeroepen als iemand op een voorbeeldknop klikt."""
    st.session_state["invoer"] = tekst


# ---- De pagina -------------------------------------------------------------
st.set_page_config(page_title="Positief of negatief? | PWS", layout="centered")

st.title("Positief of negatief?")
st.write(
    "Typ een bericht en laat het AI-model raden of het **positief** of **negatief** is. "
    "Het model is getraind op 20.028 Nederlandse boekreviews."
)

tab_demo, tab_experiment, tab_uitleg = st.tabs(["Probeer het model", "Het experiment", "Hoe werkt het?"])

with tab_demo:
    model = laad_model()

    st.caption("Of kies een voorbeeld:")
    kolommen = st.columns(len(VOORBEELDEN))
    for kolom, (naam, tekst) in zip(kolommen, VOORBEELDEN.items()):
        kolom.button(naam, on_click=kies_voorbeeld, args=(tekst,), width="stretch")

    invoer = st.text_area("Jouw bericht", key="invoer", height=120,
                          placeholder="Bijvoorbeeld: De bezorging was snel en het boek is prachtig!")

    if invoer.strip():
        kans_positief = model.predict_proba([invoer])[0][1]   # kolom 1 = positief
        label = "positief" if kans_positief >= 0.5 else "negatief"
        zekerheid = abs(kans_positief - 0.5) * 2

        if label == "positief":
            st.success(f"**Positief** (kans op positief: {kans_positief:.0%})")
        else:
            st.error(f"**Negatief** (kans op positief: {kans_positief:.0%})")
        st.progress(float(kans_positief), text="0% = zeker negatief · 50% = twijfel · 100% = zeker positief")
        if zekerheid < 0.3:
            st.warning("Het model twijfelt: de kans ligt dicht bij 50%.")

        bijdragen = woord_bijdragen(model, invoer)
        if len(bijdragen) > 0:
            st.subheader("Waarom? De woorden die het verschil maakten")
            links, rechts = st.columns(2)
            negatief = bijdragen[bijdragen["bijdrage"] < 0].head(6)
            positief = bijdragen[bijdragen["bijdrage"] > 0].sort_values("bijdrage", ascending=False).head(6)
            with links:
                st.markdown("**Richting negatief**")
                for _, rij in negatief.iterrows():
                    st.write(f"`{rij['woord']}`  {rij['bijdrage']:+.2f}")
                if len(negatief) == 0:
                    st.write("–")
            with rechts:
                st.markdown("**Richting positief**")
                for _, rij in positief.iterrows():
                    st.write(f"`{rij['woord']}`  {rij['bijdrage']:+.2f}")
                if len(positief) == 0:
                    st.write("–")
        else:
            st.info("Het model kent geen enkel woord uit dit bericht, dus het kan alleen gokken.")

with tab_experiment:
    st.write(
        "In het experiment veranderden we **alleen de trainingsdata**. Het model en de testset "
        "(2.224 reviews) bleven steeds hetzelfde. Elke meting is het gemiddelde van 5 herhalingen."
    )
    for bestand, uitleg in [
        ("stap7_A_hoeveelheid.png", "**A. Hoeveelheid.** Van 100 naar 20.028 reviews: van 67% naar 87% goed."),
        ("stap7_B_foute_labels.png", "**B. Kwaliteit.** Met 40% foute labels zakt het model naar 70%."),
        ("stap7_C_scheve_data.png", "**C. Scheve data.** Bij 95/5 lijkt het model 95% goed, maar het vindt maar 2% van de klachten."),
    ]:
        pad = GRAFIEKEN_MAP / bestand
        st.markdown(uitleg)
        if pad.exists():
            st.image(str(pad), width="stretch")
        else:
            st.info("Grafiek nog niet gemaakt. Draai eerst src/stap6_experiment.py en src/stap7_grafieken.py.")

with tab_uitleg:
    st.markdown(
        """
1. **Tekst → getallen (TF-IDF).** Elk woord krijgt een getal: hoog als het vaak in dit bericht
   staat, maar zeldzaam is in alle reviews samen.
2. **Logistic Regression.** Het model heeft tijdens het trainen elk woord een *gewicht* gegeven.
   Het telt de gewichten van de woorden in jouw bericht op en maakt daar een kans van.
3. **Het begrijpt niets.** Het telt woorden. Daarom ziet het *"niet slecht"* als negatief,
   herkent het geen sarcasme, en kent het weinig woorden over pakketjes en bestellingen:
   het heeft alleen boekreviews gezien.

**Data:** Dutch Book Review Dataset (van der Burgh & Verberne, 2019), CC BY-NC-SA 4.0.
        """
    )

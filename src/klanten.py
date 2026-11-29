# ============================================================
# Hulpbestand: de klantberichten-sorteerder.
#
# Sorteert klantberichten in drie soorten: klacht, vraag of compliment.
# Wordt gebruikt door:
#   - klanten_app.py                          (de website)
#   - src/stap10_klantberichten_vergelijken.py (de meting voor je verslag)
#
# Het model combineert twee dingen:
#   1. EIGEN DATA:   klantberichten met een label (bijv. 160 stuks).
#   2. ALGEMENE KENNIS: het boekenmodel uit stap 4 weet al veel over
#      positief en negatief taalgebruik. Die kennis geven we mee als hint.
# ============================================================

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer

from data_laden import laad_dbrd, laad_eigen_berichten
from model import maak_model, MODEL_BESTAND

SOORTEN = ["klacht", "vraag", "compliment"]   # ook de volgorde waarin we sorteren: klachten eerst
VOORBEELD_TRAINING = "klantberichten_voorbeeld.csv"

# Is de kans op de gekozen soort lager dan dit? Dan markeren we het bericht als "twijfel",
# zodat een medewerker er even naar kijkt.
TWIJFEL_GRENS = 0.60


def laad_boekenmodel():
    """Laad het boekenmodel uit stap 4. Bestaat het nog niet, dan trainen we het eerst."""
    if MODEL_BESTAND.exists():
        return joblib.load(MODEL_BESTAND)
    tabel = laad_dbrd()
    trainset = tabel[tabel["split_origineel"] == "train"]
    model = maak_model()
    model.fit(trainset["tekst"], trainset["label"])
    MODEL_BESTAND.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_BESTAND)
    return model


def laad_voorbeeld_training():
    """De 160 verzonnen klantberichten met label."""
    return laad_eigen_berichten(VOORBEELD_TRAINING, toegestane_labels=SOORTEN)


def boek_hint(teksten, boekenmodel):
    """Vraag het boekenmodel hoe positief elke tekst is.

    Uitkomst per tekst: een getal van -1 (zeker negatief) tot +1 (zeker positief).
    """
    kans_positief = boekenmodel.predict_proba(list(teksten))[:, 1:2]   # kolom 1 = positief, als 'tabel' met 1 kolom
    return (kans_positief - 0.5) * 2


def maak_klantmodel(boekenmodel=None):
    """Maak een nieuw, nog ongetraind klantmodel.

    Verschil met het boekenmodel (src/model.py):
      - Het kijkt naar STUKJES van woorden (1 tot 4 letters), niet naar hele woorden.
        Met weinig data helpt dat: "bezorgd", "bezorging" en "bezorger" delen het stukje
        "bezorg", dus wat het model over het ene woord leert, helpt ook bij de andere.
        Ook leestekens als "?" tellen mee: handig om vragen te herkennen.
      - Het krijgt een extra hint: wat het boekenmodel van de tekst vindt.
        (Geef je boekenmodel=None mee, dan laten we de hint weg. Dat gebruiken we
        in de meting, om te zien wat de hint oplevert.)
    """
    onderdelen = [
        ("stukjes_van_woorden", TfidfVectorizer(
            analyzer="char_wb",     # stukjes letters binnen woorden
            ngram_range=(1, 4),     # stukjes van 1 tot 4 tekens
            sublinear_tf=True,      # een stukje dat 10x voorkomt telt niet 10x zo zwaar
        )),
    ]
    if boekenmodel is not None:
        onderdelen.append(
            ("hint_boekenmodel", FunctionTransformer(boek_hint, kw_args={"boekenmodel": boekenmodel}))
        )
    # FeatureUnion zet de soorten getallen naast elkaar in één rij.
    kenmerken = FeatureUnion(onderdelen)
    return Pipeline([
        ("kenmerken", kenmerken),
        ("classificatie", LogisticRegression(
            C=10,            # minder streng "afremmen": met weinig data mag het model meer durven
            max_iter=2000,
            random_state=0,
        )),
    ])


def train_klantmodel(trainingsdata, boekenmodel):
    """Train het klantmodel op een tabel met de kolommen 'tekst' en 'label'."""
    model = maak_klantmodel(boekenmodel)
    model.fit(trainingsdata["tekst"], trainingsdata["label"])
    return model


def sorteer_berichten(model, teksten):
    """Geef elk bericht een soort en een zekerheid, en zet de klachten bovenaan.

    Uitkomst: een tabel met de kolommen soort, zekerheid, twijfel, tekst
    (en per soort de kans, bijv. 'kans_klacht').
    """
    teksten = [str(t) for t in teksten]
    kansen = model.predict_proba(teksten)        # per bericht: kans op elke soort
    soorten_model = list(model.classes_)         # in welke volgorde staan de kolommen?

    resultaat = pd.DataFrame({"tekst": teksten})
    for i, soort in enumerate(soorten_model):
        resultaat[f"kans_{soort}"] = kansen[:, i]

    # De soort met de hoogste kans wint. argmax geeft per rij de plek van het hoogste getal.
    resultaat["soort"] = [soorten_model[i] for i in kansen.argmax(axis=1)]
    resultaat["zekerheid"] = kansen.max(axis=1)
    resultaat["twijfel"] = resultaat["zekerheid"] < TWIJFEL_GRENS

    # Sorteren: eerst op soort (klacht, vraag, compliment), daarbinnen de zekerste bovenaan.
    volgorde = {soort: nummer for nummer, soort in enumerate(SOORTEN)}
    resultaat["_volgorde"] = resultaat["soort"].map(volgorde)
    resultaat = resultaat.sort_values(["_volgorde", "zekerheid"], ascending=[True, False])
    resultaat = resultaat.drop(columns="_volgorde").reset_index(drop=True)

    kolommen = ["soort", "zekerheid", "twijfel", "tekst"] + [f"kans_{s}" for s in soorten_model]
    return resultaat[kolommen]

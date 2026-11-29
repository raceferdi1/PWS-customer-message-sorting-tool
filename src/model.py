# ============================================================
# Hulpbestand: hier staat ons AI-model, op ÉÉN plek.
#
# Waarom een apart bestand? In het experiment (stap 6) moet het model
# ELKE keer precies hetzelfde zijn. Alleen de data mag veranderen.
# Als alle scripts deze functie gebruiken, weten we zeker dat dat zo is.
# (Bij een proef heet dit: een gecontroleerde variabele.)
# ============================================================

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from data_laden import PROJECTMAP

MODELLEN_MAP = PROJECTMAP / "modellen"
MODEL_BESTAND = MODELLEN_MAP / "sentiment_model.joblib"


def maak_model():
    """Maak een nieuw, nog ONGETRAIND model.

    Het model is een "pijplijn" (Pipeline): een lopende band met twee stations.
      1. tekst_naar_getallen: TF-IDF zet elke tekst om in een rij getallen.
      2. classificatie:       Logistic Regression beslist op basis van die
                              getallen: positief of negatief?
    Voordeel: je stopt er gewone tekst in en er komt een label uit.
    """
    model = Pipeline([
        ("tekst_naar_getallen", TfidfVectorizer(
            min_df=2,   # negeer woorden die maar in 1 review voorkomen (vaak typfouten of namen)
        )),
        ("classificatie", LogisticRegression(
            max_iter=1000,   # het model mag maximaal 1000 rekenrondes doen om de beste gewichten te vinden
            random_state=0,  # vaste "seed": zo komt er elke keer precies hetzelfde uit
        )),
    ])
    return model

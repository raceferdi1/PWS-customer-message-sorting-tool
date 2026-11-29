# ============================================================
# Stap 4 - Het model trainen
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap4_model_trainen.py
#
# Wat doet dit script?
#   1. Data inladen en splitsen in een trainset en een testset
#   2. Het model trainen op de trainset
#   3. Kijken hoe vaak het gelijk heeft (op train én test)
#   4. Kijken WELKE woorden het model belangrijk vindt
#   5. Het model uitproberen op eigen zinnen
#   6. Het getrainde model opslaan (voor de demowebsite in stap 8)
# ============================================================

import time   # standaard Python: om te meten hoe lang iets duurt

import joblib   # wordt meegeïnstalleerd met scikit-learn; hiermee sla je een model op
import pandas as pd

from data_laden import laad_dbrd
from model import maak_model, MODELLEN_MAP, MODEL_BESTAND


def kop(titel):
    print()
    print("=" * 60)
    print(titel)
    print("=" * 60)


# ---- 1. Data inladen en splitsen --------------------------------------
tabel = laad_dbrd()

# We gebruiken de verdeling die de makers van de dataset al gemaakt hebben.
# Voordelen: (1) de testset ligt VAST, dus elke meting gebruikt dezelfde toets,
# en (2) andere onderzoekers gebruiken dezelfde verdeling, dus we kunnen vergelijken.
# Dit is filteren, net als in stap 3: we houden alleen de rijen met "train" over.
trainset = tabel[tabel["split_origineel"] == "train"]
testset = tabel[tabel["split_origineel"] == "test"]

kop("1. Data gesplitst")
print("Trainset (om van te leren):  ", len(trainset), "reviews")
print("Testset  (om mee te toetsen):", len(testset), "reviews")


# ---- 2. Trainen ---------------------------------------------------------
kop("2. Model trainen")
model = maak_model()

begin = time.time()   # de huidige tijd in seconden
# .fit(teksten, labels) = TRAINEN. Het model krijgt de teksten EN de juiste antwoorden,
# en zoekt zelf uit welke woorden bij positief en welke bij negatief horen.
model.fit(trainset["tekst"], trainset["label"])
duur = time.time() - begin

print(f"Klaar! Trainen duurde {duur:.1f} seconden.")   # :.1f = afronden op 1 decimaal
# De woordenlijst die TF-IDF gemaakt heeft: hoeveel verschillende woorden kent het model?
woordenlijst = model.named_steps["tekst_naar_getallen"].get_feature_names_out()
print("Aantal verschillende woorden (features) dat het model kent:", len(woordenlijst))


# ---- 3. Hoe vaak heeft het gelijk? -------------------------------------
kop("3. Hoe goed is het model?")
# .score(teksten, labels) laat het model voorspellen en vergelijkt dat met de
# echte labels. Uitkomst: het deel dat goed is (0.87 = 87%). Dit heet ACCURACY.
score_train = model.score(trainset["tekst"], trainset["label"])
score_test = model.score(testset["tekst"], testset["label"])

# :.1%  = laat een getal als percentage zien met 1 decimaal (0.871 -> 87.1%)
print(f"Accuracy op de TRAINSET (oefenopgaven): {score_train:.1%}")
print(f"Accuracy op de TESTSET  (de toets):     {score_test:.1%}")
print()
print("Het model scoort hoger op de trainset dan op de testset.")
print("Logisch: die reviews heeft het al gezien. Het verschil heet OVERFITTING")
print("(het model heeft de oefenopgaven een beetje 'uit z'n hoofd geleerd').")
print("Alleen de score op de testset zegt hoe goed het model ECHT is.")


# ---- 4. Welke woorden vindt het model belangrijk? ----------------------
kop("4. Welke woorden vindt het model belangrijk?")
# Logistic Regression geeft elk woord een GEWICHT:
#   positief gewicht -> het woord wijst richting "positief"
#   negatief gewicht -> het woord wijst richting "negatief"
# Bij een nieuwe review telt het model (simpel gezegd) de gewichten van de woorden op.
gewichten = model.named_steps["classificatie"].coef_[0]

woorden_tabel = pd.DataFrame({"woord": woordenlijst, "gewicht": gewichten})
woorden_tabel = woorden_tabel.sort_values("gewicht")   # van meest negatief naar meest positief

print("Top 15 woorden die wijzen op NEGATIEF:")
print(woorden_tabel.head(15).to_string(index=False))   # to_string(index=False): zonder rijnummers
print()
print("Top 15 woorden die wijzen op POSITIEF:")
# .tail(15) = de laatste 15; [::-1] draait de volgorde om, zodat de sterkste bovenaan staat
print(woorden_tabel.tail(15)[::-1].to_string(index=False))


# ---- 5. Uitproberen op eigen zinnen ------------------------------------
kop("5. Uitproberen op eigen zinnen")

# Een lijst met zinnen (in JavaScript: een array). Let op de komma's tussen de zinnen!
eigen_zinnen = [
    "Wat een prachtig boek, echt een aanrader!",
    "Saai en voorspelbaar, ik ben teleurgesteld.",
    "Het was niet slecht, maar ook niet geweldig.",
    "Mijn bestelling is gister niet binnengekomen, ik ben erg ontevreden.",
    "Wat een diepgaand boek zeg, de personages zijn geen eens goed uitgewerkt.",

]

# .predict geeft per zin het label; .predict_proba geeft per zin de KANS op elk label.
voorspellingen = model.predict(eigen_zinnen)
kansen = model.predict_proba(eigen_zinnen)
# De kolommen van 'kansen' staan in deze volgorde: ['negatief', 'positief']
# (alfabetisch). Kolom 1 is dus de kans op positief.

# zip() loopt tegelijk door meerdere lijsten heen: zin 1 met voorspelling 1 met kans 1, enz.
for zin, voorspelling, kans in zip(eigen_zinnen, voorspellingen, kansen):
    kans_positief = kans[1]
    print(f"{voorspelling:8} (kans positief: {kans_positief:.0%})  <-  {zin}")


# ---- 6. Opslaan ----------------------------------------------------------
MODELLEN_MAP.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_BESTAND)   # het hele getrainde model in één bestand
kop("6. Model opgeslagen")
print(MODEL_BESTAND)

# ============================================================
# Stap 5 - Meten: hoe goed is het model precies?
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap5_meten.py
#
# Let op: draai eerst src/stap4_model_trainen.py, want dit script
# gebruikt het model dat daar is opgeslagen.
#
# Wat doet dit script?
#   1. Accuracy (hoeveel procent goed)
#   2. Confusion matrix (welke fouten maakt het model?)
#   3. Precisie en recall per label
#   4. Accuracy per aantal sterren
#   5. Accuracy per lengte van de review
#   6. De fouten waarbij het model het ZEKERST was
# ============================================================

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix

from data_laden import laad_dbrd, PROJECTMAP
from grafiek_stijl import stel_stijl_in, KLEUR_POSITIEF, KLEUR_NEGATIEF, KLEUR_TEKST_LICHT
from meten import bereken_scores, LABELS
from model import MODEL_BESTAND

GRAFIEKEN_MAP = PROJECTMAP / "resultaten" / "grafieken"
GRAFIEKEN_MAP.mkdir(parents=True, exist_ok=True)
pd.set_option("display.width", 140)


def kop(titel):
    print()
    print("=" * 60)
    print(titel)
    print("=" * 60)


# ---- Model en testset inladen -------------------------------------------
if not MODEL_BESTAND.exists():
    raise FileNotFoundError("Er is nog geen model. Draai eerst: python src/stap4_model_trainen.py")

model = joblib.load(MODEL_BESTAND)   # het opgeslagen model weer inladen (niet opnieuw trainen!)
tabel = laad_dbrd()
testset = tabel[tabel["split_origineel"] == "test"]

# Laat het model elke review in de testset beoordelen en zet de uitkomst in nieuwe kolommen.
testset["voorspelling"] = model.predict(testset["tekst"])
# predict_proba geeft 2 kolommen: [kans negatief, kans positief].
# [:, 1] betekent: alle rijen (:), kolom 1 -> de kans op positief.
testset["kans_positief"] = model.predict_proba(testset["tekst"])[:, 1]
# Per review: is de voorspelling gelijk aan het echte label? (True of False)
testset["goed"] = testset["voorspelling"] == testset["label"]


# ---- 1. Accuracy -----------------------------------------------------------
kop("1. Accuracy")
# Truc: het GEMIDDELDE van True/False is het deel dat True is
# (True telt als 1, False als 0). Dus .mean() van "goed" = de accuracy!
print(f"Het model heeft {testset['goed'].mean():.1%} van de {len(testset)} test-reviews goed.")


# ---- 2. Confusion matrix --------------------------------------------------
kop("2. Confusion matrix")
# Een confusion matrix is een tabel die laat zien WAT het model zei
# tegenover wat het ECHT was. Zo zie je niet alleen hoeveel fouten,
# maar ook WELKE fouten.
matrix = confusion_matrix(testset["label"], testset["voorspelling"], labels=LABELS)
matrix_tabel = pd.DataFrame(
    matrix,
    index=["echt positief", "echt negatief"],             # rijen
    columns=["voorspeld positief", "voorspeld negatief"],  # kolommen
)
print(matrix_tabel)
print()
print("Lees zo: de rij 'echt positief' en kolom 'voorspeld negatief' = het aantal")
print("positieve reviews die het model per ongeluk negatief noemde.")

# Ook als plaatje, voor in je verslag.
stel_stijl_in()
fig, ax = plt.subplots(figsize=(6, 5))
ConfusionMatrixDisplay(matrix, display_labels=LABELS).plot(
    ax=ax,
    cmap="Blues",       # kleur van licht (weinig) naar donkerblauw (veel)
    values_format="d",  # "d" = hele getallen laten zien
    colorbar=False,
)
ax.set_title("Confusion matrix van het model (testset)")
ax.set_xlabel("Wat het model voorspelde")
ax.set_ylabel("Wat het echte label was")
ax.grid(False)   # geen hulplijnen door de vakjes heen
fig.savefig(GRAFIEKEN_MAP / "stap5_confusion_matrix.png")
plt.close(fig)


# ---- 3. Precisie en recall ------------------------------------------------
kop("3. Precisie, recall en F1")
scores = bereken_scores(testset["label"], testset["voorspelling"])

# Even netjes in een tabel zetten, per label.
score_tabel = pd.DataFrame({
    "precisie": [scores["precisie_positief"], scores["precisie_negatief"]],
    "recall":   [scores["recall_positief"], scores["recall_negatief"]],
}, index=LABELS)
print((score_tabel * 100).round(1))   # * 100 en afronden -> percentages
print()
print(f"F1-score (macro): {scores['f1_macro']:.1%}")
print()
print("Precisie: als het model 'positief' zegt, hoe vaak klopt dat?")
print("Recall:   van alle echt positieve reviews, hoeveel vond het model?")


# ---- 4. Accuracy per aantal sterren --------------------------------------
kop("4. Accuracy per aantal sterren")
# groupby("sterren") maakt groepjes per aantal sterren; ["goed"].mean() = accuracy per groepje.
# .size() telt hoeveel reviews er in elk groepje zitten.
per_ster = testset.groupby("sterren")["goed"].mean()
aantal_per_ster = testset.groupby("sterren").size()
print(pd.DataFrame({"accuracy (%)": (per_ster * 100).round(1), "aantal reviews": aantal_per_ster}))

# Grafiek: accuracy per aantal sterren.
fig, ax = plt.subplots()
kleuren = [KLEUR_NEGATIEF if ster <= 2 else KLEUR_POSITIEF for ster in per_ster.index]
staven = ax.bar([f"{ster} ★" for ster in per_ster.index], per_ster.values * 100, color=kleuren, width=0.6)
# bbox = een wit vlakje achter het getal, zodat de stippellijn er niet doorheen loopt.
ax.bar_label(staven, labels=[f"{waarde:.0%}" for waarde in per_ster.values], padding=3,
             bbox=dict(facecolor="white", edgecolor="none", pad=1))

# Een stippellijn op de totale accuracy, als vergelijkingspunt.
# zorder=1 tekent de lijn ACHTER de staven en getallen.
totaal = testset["goed"].mean() * 100
ax.axhline(totaal, color=KLEUR_TEKST_LICHT, linestyle="--", linewidth=1, zorder=1,
           label=f"gemiddeld over alle reviews: {totaal:.1f}%")
ax.legend(loc="upper right")

ax.set_ylim(0, 115)   # wat extra ruimte bovenin voor de legenda
ax.set_title("Hoe vaak heeft het model gelijk, per aantal sterren?")
ax.set_xlabel("Aantal sterren van de review")
ax.set_ylabel("Accuracy (%)")
fig.savefig(GRAFIEKEN_MAP / "stap5_accuracy_per_ster.png")
plt.close(fig)


# ---- 5. Accuracy per lengte van de review --------------------------------
kop("5. Accuracy per lengte van de review")
testset["aantal_woorden"] = testset["tekst"].str.split().str.len()
# pd.cut deelt getallen in "bakjes" in. bins = de grenzen van de bakjes:
#   0 tot 20 woorden, 20 tot 100, 100 tot 300, 300 en meer.
# right=False betekent: de linkergrens hoort erbij, de rechtergrens niet (dus 20 valt in "20-100").
testset["lengte_groep"] = pd.cut(
    testset["aantal_woorden"],
    bins=[0, 20, 100, 300, 100_000],          # 100_000 = 100000 (het _ maakt het alleen leesbaarder)
    labels=["< 20", "20-100", "100-300", "300+"],
    right=False,
)
per_lengte = testset.groupby("lengte_groep", observed=True)["goed"].mean()
aantal_per_lengte = testset.groupby("lengte_groep", observed=True).size()
print(pd.DataFrame({"accuracy (%)": (per_lengte * 100).round(1), "aantal reviews": aantal_per_lengte}))


# ---- 6. De "zekerste" fouten ---------------------------------------------
kop("6. Fouten waarbij het model het ZEKERST was")
# Hoe ver zit de kans van 50% af? 0.5 = twijfel, 0 of 1 = heel zeker.
# abs() = absolute waarde (zonder min-teken). * 2 maakt er een schaal van 0 tot 1 van.
testset["zekerheid"] = (testset["kans_positief"] - 0.5).abs() * 2

fouten = testset[testset["goed"] == False]               # alleen de fouten (filteren, net als in stap 3)
zekerste_fouten = fouten.sort_values("zekerheid", ascending=False).head(5)

for index, rij in zekerste_fouten.iterrows():
    print(f"Echt: {rij['label']} ({rij['sterren']}★)  |  Model zei: {rij['voorspelling']} "
          f"(kans positief {rij['kans_positief']:.0%})")
    print("   ", rij["tekst"][:250].replace("\n", " "))   # eerste 250 tekens, enters vervangen door spaties
    print()

kop("Grafieken opgeslagen")
print(GRAFIEKEN_MAP / "stap5_confusion_matrix.png")
print(GRAFIEKEN_MAP / "stap5_accuracy_per_ster.png")

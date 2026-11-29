# ============================================================
# Stap 10 - Klantberichten: welk model werkt het best voor een bedrijf?
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap10_klantberichten_vergelijken.py
# Duurt ongeveer een minuut.
#
# We vergelijken 4 aanpakken op dezelfde 160 klantberichten:
#   1. Boekenmodel         - getraind op 20.028 boekreviews, nooit een klantbericht gezien
#   2. Eigen data, standaardmodel       - src/model.py, getraind op de klantberichten
#   3. Eigen data, model voor weinig data - stukjes van woorden (src/klanten.py, zonder hint)
#   4. Combinatie          - model 3 + de hint van het boekenmodel
#
# Hoe toets je met maar 160 berichten? Met KRUISVALIDATIE:
#   verdeel de berichten in 5 groepjes van 32. Train op 4 groepjes, toets op het 5e.
#   Doe dat 5 keer, zodat elk bericht precies één keer in de toets zit.
#   Dat herhalen we met 5 verschillende seeds (andere verdeling in groepjes).
#
# Uitkomst: resultaten/klanten_*.csv en 2 grafieken in resultaten/grafieken/.
# ============================================================

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split

from data_laden import PROJECTMAP
from grafiek_stijl import stel_stijl_in, KLEUR_POSITIEF, KLEUR_NEGATIEF, KLEUR_DERDE, KLEUR_TEKST_LICHT
from klanten import laad_boekenmodel, laad_voorbeeld_training, maak_klantmodel
from model import maak_model

RESULTATEN_MAP = PROJECTMAP / "resultaten"
GRAFIEKEN_MAP = RESULTATEN_MAP / "grafieken"
GRAFIEKEN_MAP.mkdir(parents=True, exist_ok=True)
SEEDS = [1, 2, 3, 4, 5]


def scores(echte_soorten, voorspelde_soorten):
    """Drie scores die voor een bedrijf tellen."""
    echt = np.array(echte_soorten)
    voorspeld = np.array(voorspelde_soorten)
    is_klacht_of_compliment = echt != "vraag"
    is_klacht = echt == "klacht"
    return {
        # Welk deel van alle berichten krijgt de goede soort?
        "accuracy_3_soorten": np.mean(echt == voorspeld),
        # Alleen klachten en complimenten: welk deel is goed? (Dit kan het boekenmodel ook.)
        "accuracy_klacht_compliment": np.mean(echt[is_klacht_of_compliment] == voorspeld[is_klacht_of_compliment]),
        # Van alle echte klachten: welk deel heeft het model gevonden?
        "recall_klacht": np.mean(voorspeld[is_klacht] == "klacht"),
    }


berichten = laad_voorbeeld_training().reset_index(drop=True)
boekenmodel = laad_boekenmodel()
print(f"{len(berichten)} klantberichten:", berichten["label"].value_counts().to_dict())

# De vier aanpakken. Bij 2, 3 en 4 maken we per toets een NIEUW model.
aanpakken = {
    "2. Eigen data, standaardmodel": lambda: maak_model(),
    "3. Eigen data, model voor weinig data": lambda: maak_klantmodel(None),
    "4. Combinatie: eigen data + boekenmodel": lambda: maak_klantmodel(boekenmodel),
}

metingen = []

# ---- 1. Het boekenmodel: geen training nodig, gewoon toetsen ----------------
# Het boekenmodel zegt positief of negatief. Wij vertalen: negatief = klacht, positief = compliment.
# Een vraag kan het niet herkennen.
voorspeld_boek = pd.Series(boekenmodel.predict(berichten["tekst"])).map(
    {"negatief": "klacht", "positief": "compliment"})
s = scores(berichten["label"], voorspeld_boek)
s["accuracy_3_soorten"] = np.nan   # niet eerlijk te meten: het kent geen vragen
metingen.append({"aanpak": "1. Boekenmodel (20.028 boekreviews)", "seed": 0, **s})

# ---- 2, 3, 4: kruisvalidatie ---------------------------------------------
leercurve = []
for seed in SEEDS:
    # StratifiedKFold verdeelt in 5 groepjes, met in elk groepje dezelfde verhouding
    # klacht/vraag/compliment ("gestratificeerd").
    groepjes = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    voorspellingen = {naam: [""] * len(berichten) for naam in aanpakken}

    for train_rijen, toets_rijen in groepjes.split(berichten["tekst"], berichten["label"]):
        train = berichten.iloc[train_rijen]
        toets = berichten.iloc[toets_rijen]

        for naam, maak in aanpakken.items():
            model = maak()
            model.fit(train["tekst"], train["label"])
            for rij, soort in zip(toets_rijen, model.predict(toets["tekst"])):
                voorspellingen[naam][rij] = soort

        # Leercurve: hoe goed is de combinatie met minder eigen berichten?
        for deel in [0.25, 0.5, 0.75, 1.0]:
            if deel < 1.0:
                klein, _ = train_test_split(train, train_size=deel, stratify=train["label"], random_state=seed)
            else:
                klein = train
            model = maak_klantmodel(boekenmodel)
            model.fit(klein["tekst"], klein["label"])
            leercurve.append({
                "aantal_train": len(klein), "seed": seed,
                **scores(toets["label"], model.predict(toets["tekst"])),
            })

    for naam in aanpakken:
        metingen.append({"aanpak": naam, "seed": seed, **scores(berichten["label"], voorspellingen[naam])})
    print(f"seed {seed} klaar")

# ---- Samenvatten en opslaan ----------------------------------------------
metingen = pd.DataFrame(metingen)
score_kolommen = ["accuracy_3_soorten", "accuracy_klacht_compliment", "recall_klacht"]
vergelijking = metingen.groupby("aanpak", sort=True)[score_kolommen].agg(["mean", "std"])
vergelijking.columns = [f"{a}_{b}" for a, b in vergelijking.columns]
vergelijking = vergelijking.reset_index()
vergelijking.to_csv(RESULTATEN_MAP / "klanten_vergelijking.csv", index=False)

leercurve = pd.DataFrame(leercurve)
# De groepjes zijn niet allemaal precies even groot; we ronden het aantal af per "deel".
leercurve["aantal_train"] = leercurve.groupby(leercurve["aantal_train"] // 10)["aantal_train"].transform("median").round().astype(int)
# Eerst per seed het gemiddelde over de 5 toetsgroepjes, daarna gemiddelde en spreiding over de 5 seeds.
per_seed = leercurve.groupby(["aantal_train", "seed"])[score_kolommen].mean().reset_index()
leer = per_seed.groupby("aantal_train")[score_kolommen].agg(["mean", "std"])
leer.columns = [f"{a}_{b}" for a, b in leer.columns]
leer = leer.reset_index()
leer.to_csv(RESULTATEN_MAP / "klanten_leercurve.csv", index=False)

pd.set_option("display.width", 160)
print()
print("Vergelijking (gemiddelde over 5 seeds):")
print(vergelijking[["aanpak"] + [f"{k}_mean" for k in score_kolommen]].round(3).to_string(index=False))
print()
print("Leercurve van de combinatie:")
print(leer[["aantal_train"] + [f"{k}_mean" for k in score_kolommen]].round(3).to_string(index=False))


# ---- Grafiek 1: de vier aanpakken ----------------------------------------
stel_stijl_in()
fig, ax = plt.subplots(figsize=(9, 5.5))
namen = [n.split(". ", 1)[1].replace(": ", ":\n").replace(", ", ",\n").replace(" (", "\n(") for n in vergelijking["aanpak"]]
x = np.arange(len(namen))
breedte = 0.26
reeksen = [
    ("accuracy_3_soorten", "goed bij 3 soorten (klacht/vraag/compliment)", KLEUR_POSITIEF),
    ("accuracy_klacht_compliment", "goed bij alleen klacht vs. compliment", KLEUR_DERDE),
    ("recall_klacht", "deel van de klachten gevonden", KLEUR_NEGATIEF),
]
for i, (kolom, label, kleur) in enumerate(reeksen):
    waarden = vergelijking[f"{kolom}_mean"] * 100
    plek = x + (i - 1) * breedte
    staven = ax.bar(plek, waarden.fillna(0), width=breedte - 0.03, color=kleur, label=label)
    teksten = ["n.v.t." if np.isnan(w) else f"{w:.0f}%" for w in waarden]
    ax.bar_label(staven, labels=teksten, padding=2, fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(namen, fontsize=9)
ax.set_ylim(0, 105)
ax.set_ylabel("Score (%)")
ax.set_title("Klantberichten sorteren: welke aanpak werkt het best?")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1)
fig.savefig(GRAFIEKEN_MAP / "stap10_klanten_vergelijking.png")
plt.close(fig)

# ---- Grafiek 2: leercurve -------------------------------------------------
fig, ax = plt.subplots()
x = leer["aantal_train"]
gem = leer["accuracy_3_soorten_mean"] * 100
std = leer["accuracy_3_soorten_std"] * 100
ax.fill_between(x, gem - std, gem + std, color=KLEUR_POSITIEF, alpha=0.15, linewidth=0)
ax.plot(x, gem, color=KLEUR_POSITIEF, linewidth=2, marker="o", markersize=7)
for i in range(len(x)):
    ax.annotate(f"{gem.iloc[i]:.0f}%", (x.iloc[i], gem.iloc[i]), textcoords="offset points", xytext=(0, 10), ha="center")
ax.axhline(100 / 3, color=KLEUR_TEKST_LICHT, linestyle=":", linewidth=1)
ax.text(x.iloc[-1] + 10, 100 / 3 + 1.5, "gokken (33%)", color=KLEUR_TEKST_LICHT, fontsize=9, ha="right")
ax.set_xticks(x)
ax.set_ylim(0, 105)
ax.set_xlim(x.iloc[0] - 10, x.iloc[-1] + 10)
ax.set_title("Hoe meer eigen klantberichten, hoe beter")
ax.set_xlabel("Aantal gelabelde klantberichten om van te leren")
ax.set_ylabel("Goed bij 3 soorten (%)")
fig.savefig(GRAFIEKEN_MAP / "stap10_klanten_leercurve.png")
plt.close(fig)

print()
print("Grafieken opgeslagen in", GRAFIEKEN_MAP)

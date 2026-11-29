# ============================================================
# Stap 7 - Resultaten: grafieken van het experiment
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap7_grafieken.py
#
# Let op: draai eerst src/stap6_experiment.py, want dit script leest
# de CSV-bestanden die daar gemaakt worden.
#
# Uitkomst: 3 grafieken (PNG) in resultaten/grafieken/, klaar voor je verslag.
# ============================================================

import matplotlib.pyplot as plt
import pandas as pd

from data_laden import PROJECTMAP
from grafiek_stijl import (
    stel_stijl_in, nl_getal,
    KLEUR_HOOFD, KLEUR_POSITIEF, KLEUR_NEGATIEF, KLEUR_DERDE, KLEUR_TEKST_LICHT,
)

RESULTATEN_MAP = PROJECTMAP / "resultaten"
GRAFIEKEN_MAP = RESULTATEN_MAP / "grafieken"
GRAFIEKEN_MAP.mkdir(parents=True, exist_ok=True)

a = pd.read_csv(RESULTATEN_MAP / "experiment_A_hoeveelheid.csv")
b = pd.read_csv(RESULTATEN_MAP / "experiment_B_foute_labels.csv")
c = pd.read_csv(RESULTATEN_MAP / "experiment_C_scheve_data.csv")

stel_stijl_in()


def teken_lijn(ax, x, gemiddelde, std, kleur, label=None):
    """Teken een lijn met punten, plus een lichte band voor de spreiding (± standaardafwijking)."""
    ax.fill_between(x, (gemiddelde - std) * 100, (gemiddelde + std) * 100, color=kleur, alpha=0.15, linewidth=0)
    ax.plot(x, gemiddelde * 100, color=kleur, linewidth=2, marker="o", markersize=7, label=label)


def gok_lijn(ax, tekst="gokken (50%)"):
    """Stippellijn op 50%: zo goed is een model dat zomaar gokt."""
    ax.axhline(50, color=KLEUR_TEKST_LICHT, linestyle=":", linewidth=1, zorder=1)
    ax.text(ax.get_xlim()[1], 51, tekst, color=KLEUR_TEKST_LICHT, ha="right", va="bottom", fontsize=9)


# ---- Grafiek A: hoeveelheid ----------------------------------------------
fig, ax = plt.subplots()
teken_lijn(ax, a["aantal"], a["accuracy_mean"], a["accuracy_std"], KLEUR_HOOFD)
ax.set_xscale("log")   # logaritmische as: 100, 1.000, 10.000 staan op gelijke afstand
ax.set_xticks(a["aantal"])
ax.set_xticklabels([nl_getal(n) for n in a["aantal"]], rotation=45)
ax.minorticks_off()
ax.set_ylim(45, 100)
gok_lijn(ax)

# Alleen het begin- en eindpunt krijgen een getal (niet elk punt, dan wordt het druk).
for i in [0, len(a) - 1]:
    ax.annotate(f"{a['accuracy_mean'][i]:.1%}", (a["aantal"][i], a["accuracy_mean"][i] * 100),
                textcoords="offset points", xytext=(0, 10), ha="center")

ax.set_title("A. Meer data → beter model")
ax.set_xlabel("Aantal trainingsreviews (logaritmische schaal)")
ax.set_ylabel("Accuracy op de testset (%)")
fig.savefig(GRAFIEKEN_MAP / "stap7_A_hoeveelheid.png")
plt.close(fig)


# ---- Grafiek B: foute labels ---------------------------------------------
fig, ax = plt.subplots()
teken_lijn(ax, b["percentage_fout"], b["accuracy_mean"], b["accuracy_std"], KLEUR_HOOFD)
ax.set_xticks(b["percentage_fout"])
ax.set_xticklabels([f"{p}%" for p in b["percentage_fout"]])
ax.set_ylim(45, 100)
gok_lijn(ax)
for i in range(len(b)):
    ax.annotate(f"{b['accuracy_mean'][i]:.1%}", (b["percentage_fout"][i], b["accuracy_mean"][i] * 100),
                textcoords="offset points", xytext=(0, 10), ha="center")
ax.set_title("B. Meer foute labels → slechter model")
ax.set_xlabel("Percentage trainingslabels dat expres fout is")
ax.set_ylabel("Accuracy op de testset (%)")
fig.savefig(GRAFIEKEN_MAP / "stap7_B_foute_labels.png")
plt.close(fig)


# ---- Grafiek C: scheve verdeling ----------------------------------------
fig, ax = plt.subplots(figsize=(8, 5.5))
x = list(range(len(c)))   # 0, 1, 2, 3: gelijke afstand tussen de verdelingen
teken_lijn(ax, x, c["accuracy_scheve_test_mean"], c["accuracy_scheve_test_std"], KLEUR_DERDE,
           "accuracy op een even scheve testset")
teken_lijn(ax, x, c["accuracy_mean"], c["accuracy_std"], KLEUR_POSITIEF,
           "accuracy op de eerlijke testset (50/50)")
teken_lijn(ax, x, c["recall_negatief_mean"], c["recall_negatief_std"], KLEUR_NEGATIEF,
           "recall negatief: deel van de klachten gevonden")
ax.set_xticks(x)
ax.set_xticklabels([f"{p}/{100 - p}" for p in c["percentage_positief"]])
ax.set_ylim(0, 105)

# Getallen bij het laatste punt (95/5): daar zit het verhaal.
laatste = len(c) - 1
for kolom in ["accuracy_scheve_test_mean", "accuracy_mean", "recall_negatief_mean"]:
    ax.annotate(f"{c[kolom][laatste]:.0%}", (laatste, c[kolom][laatste] * 100),
                textcoords="offset points", xytext=(10, -4), ha="left")

ax.set_xlim(-0.3, laatste + 0.5)
ax.set_title("C. Scheve data: hoge accuracy, maar klachten worden gemist")
ax.set_xlabel("Verdeling in de trainingsdata (% positief / % negatief), steeds 10.000 reviews")
ax.set_ylabel("Score (%)")
# De legenda ONDER de grafiek, zodat hij nergens over een lijn heen valt.
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=1)
fig.savefig(GRAFIEKEN_MAP / "stap7_C_scheve_data.png")
plt.close(fig)

print("Grafieken opgeslagen in", GRAFIEKEN_MAP)
for naam in ["stap7_A_hoeveelheid.png", "stap7_B_foute_labels.png", "stap7_C_scheve_data.png"]:
    print("  -", naam)

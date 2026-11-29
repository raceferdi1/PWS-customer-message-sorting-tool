# ============================================================
# Stap 3 - Data verkennen
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap3_verken_data.py
#
# Vóór je een model traint, wil je je data KENNEN:
#   1. Hoeveel voorbeelden zijn er, en hoe zijn ze verdeeld?
#   2. Hoe zijn de sterren verdeeld?
#   3. Hoe lang zijn de reviews?
#   4. Zijn er rare uitschieters?
#   5. Zijn er problemen, zoals dubbele of lege reviews?
# Twee grafieken worden opgeslagen in resultaten/grafieken/.
# ============================================================

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch   # een gekleurd vlakje, voor in de legenda

from data_laden import laad_dbrd, PROJECTMAP
from grafiek_stijl import (
    stel_stijl_in, nl_getal,
    KLEUR_POSITIEF, KLEUR_NEGATIEF,
)

GRAFIEKEN_MAP = PROJECTMAP / "resultaten" / "grafieken"
GRAFIEKEN_MAP.mkdir(parents=True, exist_ok=True)

pd.set_option("display.width", 140)


def kop(titel):
    """Print een duidelijke kop, zodat de uitvoer overzichtelijk blijft."""
    print()
    print("=" * 60)   # "=" * 60 maakt een tekst van 60 isgelijktekens
    print(titel)
    print("=" * 60)


tabel = laad_dbrd()

# Nieuwe kolom: het aantal woorden per review.
#   .str.split()  knipt elke tekst op in losse woorden (bij elke spatie/enter)
#   .str.len()    telt hoeveel woorden dat zijn
tabel["aantal_woorden"] = tabel["tekst"].str.split().str.len()


# ---- 1. Hoeveel voorbeelden en hoe verdeeld? --------------------------
kop("1. Aantal reviews per label en per deel (train/test)")
print("Totaal aantal reviews:", nl_getal(len(tabel)))
print()
# pd.crosstab maakt een kruistabel: rijen = label, kolommen = train/test.
# margins=True voegt een kolom en rij "All" (totaal) toe.
print(pd.crosstab(tabel["label"], tabel["split_origineel"], margins=True))
# normalize="columns" geeft per kolom percentages (als fractie) i.p.v. aantallen.
print()
print("Als percentage per kolom:")
print((pd.crosstab(tabel["label"], tabel["split_origineel"], normalize="columns") * 100).round(1))


# ---- 2. Sterren --------------------------------------------------------
kop("2. Verdeling van de sterren")
# value_counts telt hoe vaak elke waarde voorkomt; sort_index zet ze op volgorde 1,2,4,5
sterren_telling = tabel["sterren"].value_counts().sort_index()
print(sterren_telling)


# ---- 3. Lengte van de reviews -----------------------------------------
kop("3. Lengte van de reviews (aantal woorden)")
# groupby("label") splitst de tabel in een positief- en een negatief-deel;
# describe() geeft dan per deel: aantal, gemiddelde (mean), minimum,
# 25%/50%/75%-punten en maximum.  50% is de MEDIAAN.
print(tabel.groupby("label")["aantal_woorden"].describe().round(1))


# ---- 4. Uitschieters ---------------------------------------------------
kop("4a. De 8 kortste reviews")
# nsmallest(8, kolom) geeft de 8 rijen met de kleinste waarde in die kolom.
kortste = tabel.nsmallest(8, "aantal_woorden")
for index, rij in kortste.iterrows():   # iterrows() loopt rij voor rij door de tabel
    # [:80] = alleen de eerste 80 tekens, zodat het op één regel past
    print(f"{rij['aantal_woorden']:>4} woorden | {rij['label']:8} | {rij['sterren']}★ | {rij['tekst'][:80]!r}")
    # (:>4 = rechts uitlijnen in 4 tekens breed,  :8 = 8 tekens breed,
    #  !r = laat de tekst zien mét aanhalingstekens, zodat je ook enters (\n) ziet)

kop("4b. De 3 langste reviews")
langste = tabel.nlargest(3, "aantal_woorden")
for index, rij in langste.iterrows():
    print(f"{rij['aantal_woorden']:>4} woorden | {rij['label']:8} | {rij['sterren']}★ | {rij['tekst'][:80]!r}")


# ---- 5. Kwaliteitscontroles -------------------------------------------
kop("5. Kwaliteitscontroles")
# .isna() is True als een cel leeg is; .sum() telt de Trues (True telt als 1)
print("Lege reviews:                 ", tabel["tekst"].isna().sum())
# .duplicated() is True als precies dezelfde tekst al eerder in de tabel stond
print("Dubbele reviews (zelfde tekst):", tabel["tekst"].duplicated().sum())
# Ruwe controle op Engelse reviews: bevat de tekst " the " én " and "?
# (Dit is geen perfecte test, maar wel een snelle eerste indruk.)
lijkt_engels = tabel["tekst"].str.contains(" the ") & tabel["tekst"].str.contains(" and ")
print("Reviews die Engels lijken:     ", lijkt_engels.sum())
print("Reviews met een link (http):   ", tabel["tekst"].str.contains("http").sum())


# ---- 6. Grafieken ------------------------------------------------------
stel_stijl_in()

# Grafiek 1: hoeveel reviews per aantal sterren?
fig, ax = plt.subplots()   # fig = het hele plaatje, ax = het assenstelsel waarin we tekenen

# Eén kleur per staaf: 1 en 2 sterren zijn negatief (oranje), 4 en 5 positief (blauw).
kleuren = []
for ster in sterren_telling.index:
    if ster <= 2:
        kleuren.append(KLEUR_NEGATIEF)
    else:
        kleuren.append(KLEUR_POSITIEF)

# De sterren gebruiken we als tekst ("1 ★") op de x-as, zodat er geen gat
# ontstaat op de plek van 3 sterren (die zitten niet in de data).
labels_x = [f"{ster} ★" for ster in sterren_telling.index]
staven = ax.bar(labels_x, sterren_telling.values, color=kleuren, width=0.6)

# Zet het aantal boven elke staaf.
ax.bar_label(staven, labels=[nl_getal(n) for n in sterren_telling.values], padding=3)

ax.set_title("Verdeling van het aantal sterren in de dataset")
ax.set_xlabel("Aantal sterren dat de schrijver gaf")
ax.set_ylabel("Aantal reviews")
# Maak de y-as 20% hoger dan de hoogste staaf, zodat er ruimte is voor de getallen en de legenda.
ax.set_ylim(0, sterren_telling.max() * 1.2)

# De legenda maken we zelf: twee gekleurde vlakjes ("Patch") met uitleg.
legenda_vlakjes = [
    Patch(color=KLEUR_NEGATIEF, label="label: negatief (1–2 ★)"),
    Patch(color=KLEUR_POSITIEF, label="label: positief (4–5 ★)"),
]
ax.legend(handles=legenda_vlakjes, loc="upper right")

fig.savefig(GRAFIEKEN_MAP / "stap3_sterren.png")
plt.close(fig)   # sluit de grafiek, zodat hij geen geheugen blijft gebruiken


# Grafiek 2: hoe lang zijn positieve en negatieve reviews?
fig, ax = plt.subplots()
grens = 1000  # reviews langer dan 1000 woorden laten we weg uit de GRAFIEK (niet uit de data),
              # anders wordt de grafiek heel breed en zie je het belangrijke deel niet meer.
bakjes = range(0, grens + 1, 25)  # "bakjes" van 25 woorden breed: 0-25, 25-50, ...

for label, kleur in [("negatief", KLEUR_NEGATIEF), ("positief", KLEUR_POSITIEF)]:
    lengtes = tabel[tabel["label"] == label]["aantal_woorden"]
    # histtype="step" tekent alleen de omtrek, zodat je beide labels door elkaar heen ziet
    ax.hist(lengtes[lengtes <= grens], bins=bakjes, histtype="step", linewidth=2,
            color=kleur, label=f"{label} (mediaan {int(lengtes.median())} woorden)")

ax.set_title("Lengte van de reviews, per label")
ax.set_xlabel(f"Aantal woorden per review (reviews tot {grens} woorden)")
ax.set_ylabel("Aantal reviews")
ax.legend()

fig.savefig(GRAFIEKEN_MAP / "stap3_lengte_reviews.png")
plt.close(fig)

kop("Grafieken opgeslagen")
print(GRAFIEKEN_MAP / "stap3_sterren.png")
print(GRAFIEKEN_MAP / "stap3_lengte_reviews.png")


# ------------------------------------------------------------
# OPDRACHT VOOR JOU: schrijf je code hieronder.
# ------------------------------------------------------------
Weinig_woorden = tabel["aantal_woorden"] < 20
print("Aantal reviews met weinig woorden:", Weinig_woorden.sum())

korte_reviews = tabel[Weinig_woorden]
print("Verdeling van de labels bij de korte reviews:")
print(korte_reviews["label"].value_counts())
# ============================================================
# Stap 2 - Een eerste blik op de data
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap2_bekijk_data.py
#
# Let op: draai eerst src/stap2_download_data.py, anders is er nog geen data.
# ============================================================

import pandas as pd

# Haal de functie laad_dbrd uit ons eigen hulpbestand src/data_laden.py
from data_laden import laad_dbrd, laad_eigen_berichten

# Reviews zijn lang. Deze instelling zorgt dat pandas in een tabel-overzicht
# maximaal 60 tekens van elke tekst laat zien, zodat het overzicht leesbaar blijft.
pd.set_option("display.max_colwidth", 60)
pd.set_option("display.width", 140)

tabel = laad_dbrd()

# .shape geeft (aantal rijen, aantal kolommen)
print("Aantal rijen en kolommen:", tabel.shape)
print("Kolommen:", list(tabel.columns))
print()

# .head() laat de eerste 5 rijen zien (een soort voorproefje).
# Met tabel[["label", "sterren", "tekst"]] kiezen we alleen deze drie kolommen
# (let op de dubbele blokhaken: de binnenste [ ] is een lijst met kolomnamen).
print("De eerste 5 reviews:")
print(tabel[["label", "sterren", "tekst"]].head())
print()

# Eén review helemaal bekijken.
# .iloc[0] pakt de rij op POSITIE 0 (de eerste rij; Python begint te tellen bij 0).
eerste_review = tabel.iloc[0]
print("=== Review op rij 0 ===")
print("Sterren:", eerste_review["sterren"])
print("Label:  ", eerste_review["label"])
print("Tekst:")
print(eerste_review["tekst"])
print()

# Het voorbeeldbestand met (verzonnen!) eigen bedrijfsberichten inlezen.
# Zo zie je dat dat ook werkt.
eigen = laad_eigen_berichten("voorbeeld_eigen_berichten.csv")
print("=== Voorbeeld eigen berichten ===")
print(eigen)
print()


# ------------------------------------------------------------
# OPDRACHT VOOR JOU: schrijf je code hieronder.
# ------------------------------------------------------------

honderdste_review = tabel.iloc[100]
print("=== Review op rij 100 ===")
print("Sterren:", honderdste_review["sterren"])
print("Label:  ", honderdste_review["label"])
print("Tekst:")
print(honderdste_review["tekst"])
print()
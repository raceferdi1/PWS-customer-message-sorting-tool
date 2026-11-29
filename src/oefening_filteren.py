# ============================================================
# Oefening: filteren met pandas, met een MINI-tabel van 4 rijen
#
# Draaien:
#     python src/oefening_filteren.py
#
# Lees de uitvoer rustig van boven naar beneden.
# Bij elke stap zie je wat er met de tabel gebeurt.
# ============================================================

import pandas as pd

# We maken zelf een kleine tabel, zodat je alles in één oogopslag ziet.
tabel = pd.DataFrame({
    "tekst":          ["Goed", "Wat een prachtig verhaal ...", "Saai boek.", "Ik had meer verwacht ..."],
    "aantal_woorden": [1,      250,                            2,            180],
    "label":          ["positief", "positief",                 "negatief",   "negatief"],
})

print("STAP 0 - De hele tabel:")
print(tabel)
print()

# STAP 1: per rij de vraag stellen "heeft deze review minder dan 20 woorden?"
weinig_woorden = tabel["aantal_woorden"] < 20
print("STAP 1 - Per rij: minder dan 20 woorden?")
print(weinig_woorden)
print()

# STAP 2: tellen hoeveel keer het antwoord True (ja) is
print("STAP 2 - Hoeveel keer True?", weinig_woorden.sum())
print()

# STAP 3: alleen de rijen met True overhouden (net als een filter in Excel)
korte_reviews = tabel[weinig_woorden]
print("STAP 3 - Alleen de korte reviews:")
print(korte_reviews)
print()

# STAP 4: in die korte reviews tellen hoe vaak elk label voorkomt
print("STAP 4 - Labels van de korte reviews tellen:")
print(korte_reviews["label"].value_counts())

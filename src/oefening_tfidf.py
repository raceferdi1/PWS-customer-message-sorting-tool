# ============================================================
# Oefening: hoe verandert tekst in getallen? (met 3 mini-zinnetjes)
#
# Draaien:
#     python src/oefening_tfidf.py
#
# Een computer kan niet lezen, maar wel rekenen. Dus moeten we
# elke tekst omzetten in een rij getallen. Hier zie je hoe dat gaat.
# ============================================================

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

zinnen = [
    "mooi boek",
    "saai boek",
    "mooi mooi verhaal",
]

print("Onze 3 zinnen:")
for zin in zinnen:
    print("  -", zin)
print()


# ---- MANIER 1: gewoon woorden tellen -----------------------------------
# CountVectorizer maakt een lijst van alle woorden die voorkomen (de "woordenlijst")
# en telt per zin hoe vaak elk woord erin staat.
teller = CountVectorizer()
tellingen = teller.fit_transform(zinnen)   # fit = woordenlijst maken, transform = tellen

# Even in een nette tabel zetten om te bekijken:
#   rijen = de zinnen, kolommen = de woorden
tabel_tellingen = pd.DataFrame(
    tellingen.toarray(),
    index=zinnen,
    columns=teller.get_feature_names_out(),
)
print("MANIER 1 - Woorden tellen:")
print(tabel_tellingen)
print()
# Elke zin is nu een rij getallen. Die getallen heten de FEATURES (kenmerken).


# ---- MANIER 2: TF-IDF ---------------------------------------------------
# Probleem met tellen: een woord als "boek" staat in bijna elke boekreview,
# dus het zegt weinig. TF-IDF geeft daarom:
#   - een HOOG getal aan woorden die vaak in DEZE zin staan (TF  = term frequency)
#   - een LAGER getal aan woorden die in VEEL zinnen staan   (IDF = inverse document frequency)
tfidf = TfidfVectorizer()
tfidf_getallen = tfidf.fit_transform(zinnen)

tabel_tfidf = pd.DataFrame(
    tfidf_getallen.toarray(),
    index=zinnen,
    columns=tfidf.get_feature_names_out(),
).round(2)   # afronden op 2 decimalen, leest makkelijker
print("MANIER 2 - TF-IDF:")
print(tabel_tfidf)
print()

print("Kijk naar 'saai boek': 'saai' krijgt een hoger getal dan 'boek',")
print("omdat 'saai' maar in 1 zin staat en 'boek' in 2 zinnen.")
print("Het zeldzamere woord zegt meer over déze zin.")

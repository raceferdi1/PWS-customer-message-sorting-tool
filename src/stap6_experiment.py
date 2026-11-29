# ============================================================
# Stap 6 - Het experiment: wat doet de DATA met het model?
#
# Draaien (vanuit de map PWS, met (.venv) aan):
#     python src/stap6_experiment.py
# Dit duurt een paar minuten (het model wordt ±80 keer getraind).
#
# Het idee: een eerlijke proef.
#   - Wat we veranderen:  ALLEEN de trainingsdata
#   - Wat we meten:       hoe goed het model is (accuracy, F1, recall)
#   - Wat gelijk blijft:  hetzelfde model (src/model.py) en
#                         DEZELFDE testset (2.224 reviews, 50/50)
#
# Drie experimenten:
#   A. Hoeveelheid  - 100 tot ±20.000 trainingsreviews
#   B. Kwaliteit    - 0% tot 40% van de labels expres fout
#   C. Scheve data  - 50/50 tot 95/5 positief/negatief
#
# Elke meting doen we 5 keer met een andere SEED (een ander toeval-getal
# waarmee de reviews gekozen worden). Daarvan nemen we het gemiddelde,
# zodat een verschil niet door toeval kan komen.
#
# Uitkomst: CSV-bestanden in de map resultaten/
# ============================================================

import time

import pandas as pd

from data_laden import laad_dbrd, PROJECTMAP
from meten import bereken_scores
from model import maak_model

RESULTATEN_MAP = PROJECTMAP / "resultaten"
RESULTATEN_MAP.mkdir(parents=True, exist_ok=True)

# ---- Instellingen van het experiment ----------------------------------
SEEDS = [1, 2, 3, 4, 5]

# Experiment A: hoeveel trainingsreviews (altijd half positief, half negatief)
HOEVEELHEDEN = [100, 250, 500, 1000, 2500, 5000, 10000, 20028]

# Experiment B: welk percentage van de trainingslabels draaien we om?
FOUT_PERCENTAGES = [0, 10, 20, 30, 40]

# Experiment C: welk percentage van de trainingsdata is positief?
# (De rest is negatief.) Het totaal blijft steeds 10.000 reviews,
# zodat ALLEEN de verdeling verandert en niet de hoeveelheid.
PERCENTAGES_POSITIEF = [50, 70, 90, 95]
AANTAL_C = 10000


# ---- Hulpfuncties ------------------------------------------------------

def train_en_meet(trainset, testset):
    """Train een NIEUW model op de trainset en meet het op de testset."""
    model = maak_model()                                   # altijd hetzelfde model
    model.fit(trainset["tekst"], trainset["label"])
    voorspellingen = model.predict(testset["tekst"])
    scores = bereken_scores(testset["label"], voorspellingen)
    return scores, voorspellingen


def kies_gebalanceerd(trainset, aantal, seed):
    """Kies 'aantal' reviews: de helft positief, de helft negatief."""
    # groupby("label") maakt twee groepjes; .sample kiest uit elk groepje
    # willekeurig aantal/2 reviews. random_state=seed maakt het toeval herhaalbaar.
    return trainset.groupby("label").sample(n=aantal // 2, random_state=seed)


def draai_labels_om(trainset, percentage, seed):
    """Maak een kopie van de trainset waarin 'percentage' % van de labels FOUT is."""
    kopie = trainset.copy()
    # Kies willekeurig welke rijen een fout label krijgen.
    foute_rijen = kopie.sample(frac=percentage / 100, random_state=seed).index
    omdraaien = {"positief": "negatief", "negatief": "positief"}
    # .loc[rijen, kolom] = waarde verandert alleen die rijen.
    # .map(omdraaien) zoekt elk label op in de dictionary: positief -> negatief en andersom.
    kopie.loc[foute_rijen, "label"] = kopie.loc[foute_rijen, "label"].map(omdraaien)
    return kopie


def kies_scheef(trainset, percentage_positief, totaal, seed):
    """Kies 'totaal' reviews, waarvan 'percentage_positief' % positief is."""
    aantal_positief = round(totaal * percentage_positief / 100)
    aantal_negatief = totaal - aantal_positief
    positief = trainset[trainset["label"] == "positief"].sample(n=aantal_positief, random_state=seed)
    negatief = trainset[trainset["label"] == "negatief"].sample(n=aantal_negatief, random_state=seed)
    # pd.concat plakt twee tabellen onder elkaar.
    return pd.concat([positief, negatief])


def vat_samen(metingen, kolom):
    """Gemiddelde en standaardafwijking per waarde van 'kolom' (over de 5 seeds)."""
    # De standaardafwijking (std) zegt hoeveel de 5 metingen van elkaar verschillen.
    # Klein = de uitkomst is betrouwbaar; groot = veel toeval.
    score_kolommen = [k for k in metingen.columns if k not in (kolom, "seed", "aantal_train")]
    samenvatting = metingen.groupby(kolom)[score_kolommen].agg(["mean", "std"])
    # De kolomnamen worden bijv. ("accuracy", "mean"); we maken er "accuracy_mean" van.
    samenvatting.columns = [f"{score}_{soort}" for score, soort in samenvatting.columns]
    return samenvatting.reset_index()


def kop(titel):
    print()
    print("=" * 60)
    print(titel)
    print("=" * 60)


# ---- Data inladen -----------------------------------------------------
tabel = laad_dbrd()
trainset = tabel[tabel["split_origineel"] == "train"]
testset = tabel[tabel["split_origineel"] == "test"]   # deze blijft ALTIJD hetzelfde
begin_totaal = time.time()


# ---- Experiment A: hoeveelheid ---------------------------------------
kop("Experiment A - Hoeveelheid data")
metingen = []   # hier komt één rij per meting in
for aantal in HOEVEELHEDEN:
    for seed in SEEDS:
        train = kies_gebalanceerd(trainset, aantal, seed)
        scores, _ = train_en_meet(train, testset)
        # ** pakt de dictionary uit: alle scores worden losse kolommen in deze rij.
        metingen.append({"aantal_train": aantal, "seed": seed, **scores})
    print(f"{aantal:>6} trainingsreviews  ->  accuracy {scores['accuracy']:.1%} (seed {seed})")

metingen_a = pd.DataFrame(metingen)
metingen_a.to_csv(RESULTATEN_MAP / "experiment_A_hoeveelheid_alle_metingen.csv", index=False)
samenvatting_a = vat_samen(metingen_a.rename(columns={"aantal_train": "aantal"}), "aantal")
samenvatting_a.to_csv(RESULTATEN_MAP / "experiment_A_hoeveelheid.csv", index=False)


# ---- Experiment B: foute labels --------------------------------------
kop("Experiment B - Kwaliteit (foute labels)")
metingen = []
for percentage in FOUT_PERCENTAGES:
    for seed in SEEDS:
        train = draai_labels_om(trainset, percentage, seed)
        scores, _ = train_en_meet(train, testset)
        metingen.append({"percentage_fout": percentage, "seed": seed, **scores})
    print(f"{percentage:>3}% foute labels  ->  accuracy {scores['accuracy']:.1%} (seed {seed})")

metingen_b = pd.DataFrame(metingen)
metingen_b.to_csv(RESULTATEN_MAP / "experiment_B_foute_labels_alle_metingen.csv", index=False)
samenvatting_b = vat_samen(metingen_b, "percentage_fout")
samenvatting_b.to_csv(RESULTATEN_MAP / "experiment_B_foute_labels.csv", index=False)


# ---- Experiment C: scheve verdeling ----------------------------------
kop("Experiment C - Scheve verdeling (bias)")
# Extra meting: in het echt is niet alleen de trainingsdata scheef, maar ook de
# berichten die binnenkomen. Daarom meten we ook op een "even scheve testset":
# alle 1.112 positieve testreviews + net zoveel negatieve dat de verdeling klopt.
test_positief = testset[testset["label"] == "positief"]
test_negatief = testset[testset["label"] == "negatief"]

metingen = []
for percentage in PERCENTAGES_POSITIEF:
    for seed in SEEDS:
        train = kies_scheef(trainset, percentage, AANTAL_C, seed)
        scores, voorspellingen = train_en_meet(train, testset)

        # De voorspellingen horen bij de rijen van de testset, in dezelfde volgorde.
        testset_met_voorspelling = testset.assign(voorspelling=voorspellingen)
        aantal_neg_scheef = round(len(test_positief) * (100 - percentage) / percentage)
        scheve_test = pd.concat([
            testset_met_voorspelling[testset_met_voorspelling["label"] == "positief"],
            testset_met_voorspelling[testset_met_voorspelling["label"] == "negatief"].sample(
                n=aantal_neg_scheef, random_state=seed),
        ])
        accuracy_scheef = (scheve_test["voorspelling"] == scheve_test["label"]).mean()

        metingen.append({
            "percentage_positief": percentage, "seed": seed, **scores,
            "accuracy_scheve_test": accuracy_scheef,
            # Wat zou een "dom" model halen dat ALTIJD positief zegt?
            "accuracy_altijd_positief": percentage / 100,
        })
    print(f"{percentage}/{100 - percentage} positief/negatief  ->  accuracy {scores['accuracy']:.1%}, "
          f"recall negatief {scores['recall_negatief']:.1%} (seed {seed})")

metingen_c = pd.DataFrame(metingen)
metingen_c.to_csv(RESULTATEN_MAP / "experiment_C_scheve_data_alle_metingen.csv", index=False)
samenvatting_c = vat_samen(metingen_c, "percentage_positief")
samenvatting_c.to_csv(RESULTATEN_MAP / "experiment_C_scheve_data.csv", index=False)


# ---- Overzicht ---------------------------------------------------------
kop("Klaar!")
print(f"Totale tijd: {time.time() - begin_totaal:.0f} seconden")
print()
pd.set_option("display.width", 160)
toon = ["accuracy_mean", "accuracy_std", "f1_macro_mean", "recall_negatief_mean"]
print("A (gemiddelde over 5 seeds):")
print(samenvatting_a[["aantal"] + toon].round(3).to_string(index=False))
print()
print("B:")
print(samenvatting_b[["percentage_fout"] + toon].round(3).to_string(index=False))
print()
print("C:")
print(samenvatting_c[["percentage_positief"] + toon + ["accuracy_scheve_test_mean"]].round(3).to_string(index=False))
print()
print("De resultaten staan in:", RESULTATEN_MAP)

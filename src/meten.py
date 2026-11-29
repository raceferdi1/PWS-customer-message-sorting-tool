# ============================================================
# Hulpbestand: alle scores op één plek berekenen.
#
# Gebruik in een ander script:
#     from meten import bereken_scores
#     scores = bereken_scores(echte_labels, voorspellingen)
#     print(scores["accuracy"])
#
# In stap 6 (het experiment) gebruiken we precies deze functie, zodat
# elke meting op dezelfde manier wordt berekend.
# ============================================================

from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

# De volgorde waarin we de labels altijd laten zien.
LABELS = ["positief", "negatief"]


def bereken_scores(echte_labels, voorspellingen):
    """Bereken alle scores en geef ze terug als een dictionary.

    echte_labels   -> de juiste antwoorden (uit de testset)
    voorspellingen -> wat het model zei
    """
    # zero_division=0: als het model een label NOOIT voorspelt, kun je de precisie
    # van dat label niet uitrekenen (delen door 0). Dan noemen we de score 0.
    # Dat kan gebeuren in experiment 6c, bij heel scheve data.
    scores = {
        # Accuracy: welk deel van ALLE voorspellingen is goed?
        "accuracy": accuracy_score(echte_labels, voorspellingen),

        # Precisie: als het model "positief" zegt, hoe vaak klopt dat dan?
        "precisie_positief": precision_score(echte_labels, voorspellingen, pos_label="positief", zero_division=0),
        # Recall: van alle ECHT positieve reviews, hoeveel heeft het model gevonden?
        "recall_positief": recall_score(echte_labels, voorspellingen, pos_label="positief", zero_division=0),

        # Hetzelfde, maar dan vanuit "negatief" bekeken.
        "precisie_negatief": precision_score(echte_labels, voorspellingen, pos_label="negatief", zero_division=0),
        "recall_negatief": recall_score(echte_labels, voorspellingen, pos_label="negatief", zero_division=0),

        # F1 (macro): één getal dat precisie en recall van BEIDE labels combineert.
        # "macro" = het gemiddelde van de F1 van positief en de F1 van negatief,
        # zodat beide labels even zwaar meetellen, ook als er van het ene label veel minder zijn.
        "f1_macro": f1_score(echte_labels, voorspellingen, average="macro", zero_division=0),
    }
    return scores

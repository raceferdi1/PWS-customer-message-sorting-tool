# ============================================================
# Hulpbestand: één vaste stijl voor alle grafieken in dit project.
#
# Gebruik in een ander script:
#     from grafiek_stijl import stel_stijl_in, KLEUR_POSITIEF, KLEUR_NEGATIEF
#     stel_stijl_in()
#
# Waarom een apart bestand? Dan zien alle grafieken in je verslag er
# hetzelfde uit, en hoef je een kleur maar op één plek te veranderen.
# ============================================================

import matplotlib.pyplot as plt

# Kleuren als "hex-code" (#rrggbb), net als in HTML/CSS.
# We kiezen blauw en oranje in plaats van groen en rood: ongeveer 1 op de 12
# mannen is kleurenblind voor rood/groen, maar blauw/oranje kan bijna iedereen
# goed uit elkaar houden.
KLEUR_POSITIEF = "#257de0"   # blauw
KLEUR_NEGATIEF = "#f47230"   # oranje
KLEUR_HOOFD = "#257de0"      # voor grafieken met maar één lijn of één soort staaf
KLEUR_DERDE = "#00b894"      # turquoise, voor een derde lijn (goed te onderscheiden van blauw en oranje)

KLEUR_TEKST = "#191919"        # bijna zwart, voor titels
KLEUR_TEKST_LICHT = "#666666"  # grijs, voor aslabels en getallen langs de assen
KLEUR_RASTER = "#e5e5e5"       # lichtgrijs, voor hulplijnen (die moeten niet opvallen)


def stel_stijl_in():
    """Zet de standaardinstellingen van matplotlib naar onze huisstijl."""
    plt.rcParams.update({
        "figure.figsize": (8, 5),       # breedte en hoogte in inch
        "savefig.dpi": 200,             # scherpte van de opgeslagen PNG (goed voor print)
        "savefig.bbox": "tight",        # geen overbodige witte rand om de grafiek
        "font.size": 11,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlecolor": KLEUR_TEKST,
        "axes.labelcolor": KLEUR_TEKST_LICHT,
        "xtick.color": KLEUR_TEKST_LICHT,
        "ytick.color": KLEUR_TEKST_LICHT,
        "axes.edgecolor": KLEUR_RASTER,
        "axes.spines.top": False,       # geen lijn boven de grafiek
        "axes.spines.right": False,     # geen lijn rechts van de grafiek
        "axes.grid": True,
        "axes.grid.axis": "y",          # alleen horizontale hulplijnen
        "grid.color": KLEUR_RASTER,
        "grid.linewidth": 0.8,
        "axes.axisbelow": True,         # hulplijnen achter de staven, niet erdoorheen
        "legend.frameon": False,        # legenda zonder kader
    })


def nl_getal(getal):
    """Schrijf een getal op z'n Nederlands: 22252 -> '22.252'."""
    # f"{getal:,}" maakt er "22,252" van (Engelse stijl); daarna vervangen we , door .
    return f"{getal:,}".replace(",", ".")

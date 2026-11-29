# ============================================================
# Stap 1 - Controle: staat alles goed geïnstalleerd?
#
# Draaien (in de terminal, vanuit de map PWS):
#     python src/stap1_controle.py
# ============================================================

# Regels die met een # beginnen zijn commentaar: Python slaat ze over.
# (In JavaScript zou je hiervoor // gebruiken.)

# "import" laadt een pakket, zodat we het in dit bestand kunnen gebruiken.
# 'sys' hoort standaard bij Python; daarmee kunnen we o.a. de Python-versie opvragen.
import sys

# print() zet tekst in de terminal (vergelijkbaar met console.log in JavaScript).
# sys.version is een lange tekst; .split()[0] pakt alleen het eerste stukje, bijv. "3.14.3".
print("Python-versie:", sys.version.split()[0])

# Nu importeren we de pakketten uit requirements.txt.
# Als een pakket NIET geïnstalleerd is, stopt het script hier met een
# foutmelding "ModuleNotFoundError". Dan weet je meteen wat er mist.
import pandas
import sklearn      # let op: het pakket heet "scikit-learn", maar je importeert het als "sklearn"
import matplotlib

# Elk pakket heeft een __version__ (twee underscores ervoor en erachter)
# waarin staat welke versie je hebt.
print("pandas:      ", pandas.__version__)
print("scikit-learn:", sklearn.__version__)
print("matplotlib:  ", matplotlib.__version__)

print()  # een lege print() geeft een lege regel
print("Alles is goed geïnstalleerd. Je bent klaar voor stap 2!")


# ------------------------------------------------------------
# OPDRACHT VOOR JOU: schrijf je code hieronder.
# ------------------------------------------------------------
hoofdvraag = "Welke verandering levert het gebruik van data in combinatie met kunstmatige intelligentie op voor bedrijven, en in hoeverre is deze verandering ook daadwerkelijk aan te tonen? "
print(f'mijn hoofdvraag is: {hoofdvraag}')
# Stap 8 – De demowebsite

## Waarom deze stap?
Op de presentatieavond wil je mensen **zelf laten proberen** wat je gebouwd hebt.
Een website werkt daarvoor beter dan een terminal vol tekst.

## Starten
```powershell
streamlit run app.py
```
Je browser opent vanzelf op `http://localhost:8501`. Stoppen: klik in de terminal en druk op `Ctrl+C`.
De website draait **op je eigen laptop**: er gaat niets naar internet, dus ook niet de berichten die bezoekers typen.

## Wat zit erin?

| Tabblad | Wat zie je? |
|---|---|
| **Probeer het model** | Een tekstvak + 5 voorbeeldknoppen. Je ziet het label, de kans op positief, en **welke woorden** de beslissing het meest beïnvloedden. |
| **Het experiment** | De drie grafieken uit stap 7 met één zin uitleg. |
| **Hoe werkt het?** | Het model in drie stappen, en de bron van de data. |

## De begrippen

| Begrip | Wat is het? |
|---|---|
| **Streamlit** | Een Python-pakket dat van een gewoon script een website maakt. Je schrijft `st.title(...)`, `st.text_area(...)` en Streamlit maakt er HTML van. |
| **Opnieuw draaien** | Bij elke klik draait Streamlit het hele script opnieuw van boven naar beneden. Daarom laden we het model met `@st.cache_resource`: dan gebeurt dat maar één keer. |
| **Bijdrage van een woord** | TF-IDF-getal × gewicht. Zo zie je per woord hoe hard het richting positief of negatief duwde. |

## Tips voor de presentatieavond
- Start de demo **vóór** de avond begint en test het met de voorbeeldknoppen.
- Laat eerst een makkelijk voorbeeld zien (Enthousiast), daarna een fout (Niet slecht, Klantbericht).
  Vraag het publiek: *"Waarom denk je dat het model dit fout heeft?"*
- Gebruik het tabblad **Het experiment** om je conclusie te laten zien.
- Laptop zonder internet? Geen probleem, alles werkt offline.

---

## Controlevragen
1. Waarom staat er `@st.cache_resource` boven `laad_model()`?
2. Een bezoeker typt een bericht met alleen Engelse woorden. Wat verwacht je dat er gebeurt, en waarom?

<details>
<summary>Antwoorden (eerst zelf proberen!)</summary>

1. Streamlit draait het hele script opnieuw bij elke klik. Zonder cache zou het model bij elke klik
   opnieuw geladen (of zelfs getraind) worden. Dat is traag.
2. Het model kent bijna geen Engelse woorden (het zag alleen Nederlandse reviews, met hooguit een paar Engelse).
   De meeste woorden hebben dus geen gewicht, en het model geeft een kans rond de 50%: het gokt.
   Weer een voorbeeld van: het model kan alleen wat in de data zat.
</details>

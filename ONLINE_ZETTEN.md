# De klantberichten-sorteerder online zetten

Na deze stappen heeft de sorteerder een vaste link (bijvoorbeeld `https://pws-klantberichten.streamlit.app`).
Iedereen met de link kan hem gebruiken, ook als jouw laptop uit staat. Het is gratis.

Het project is al klaargezet als git-repository (een map waarvan git alle versies bijhoudt).
Jij hoeft alleen nog in te loggen en een paar keer te klikken.

## 1. Maak een GitHub-account (eenmalig)
Ga naar https://github.com/signup en maak een gratis account. Kies een gebruikersnaam zonder je achternaam
als je dat liever niet openbaar hebt: de gebruikersnaam staat straks in de link naar je code.

## 2. Maak een lege repository op GitHub
1. Ga naar https://github.com/new
2. **Repository name:** `pws-klantberichten`
3. Kies **Public**.
4. Vink **niets** aan bij "Add a README", ".gitignore" of "license" (de repository moet leeg zijn).
5. Klik **Create repository**.

## 3. Zet de code op GitHub
Open de terminal in VS Code (in de map `PWS`) en typ, met jouw GitHub-gebruikersnaam in plaats van `GEBRUIKERSNAAM`:

```powershell
git remote add origin https://github.com/GEBRUIKERSNAAM/pws-klantberichten.git
git push -u origin main
```

Er opent een venster om in te loggen bij GitHub. Log in en klik op **Authorize**. Daarna wordt de code geüpload.
Ververs de GitHub-pagina: je ziet nu je bestanden.

## 4. Zet de website aan op Streamlit Community Cloud
1. Ga naar https://share.streamlit.io en kies **Continue with GitHub**. Geef toestemming.
2. Klik **Create app** en kies dat je een app vanuit GitHub wilt maken.
3. Vul in:
   - **Repository:** `GEBRUIKERSNAAM/pws-klantberichten`
   - **Branch:** `main`
   - **Main file path:** `klanten_app.py`
   - **App URL:** kies een naam, bijvoorbeeld `pws-klantberichten`
4. Open **Advanced settings** en kies bij **Python version** de nieuwste versie die je ziet (3.13 of hoger).
5. Klik **Deploy**. Het installeren duurt een paar minuten. Daarna opent de sorteerder.

## 5. Controleer wie hem mag zien
Klik rechtsonder op **Manage app** → de drie puntjes → **Settings** → **Sharing**.
Zorg dat de app **openbaar** is (iedereen met de link). Kopieer de link uit de adresbalk en deel hem.

## Goed om te weten
- **Slaapstand:** wordt de app een tijd niet gebruikt, dan gaat hij slapen. Een bezoeker ziet dan een knop om hem
  wakker te maken. Dat duurt ongeveer een minuut. Open hem dus vlak voor de presentatie even zelf.
- **Wijzigingen online zetten:** pas de code aan op je laptop en typ:
  ```powershell
  git add .
  git commit -m "Wat je hebt veranderd"
  git push
  ```
  De online versie werkt zichzelf dan binnen een minuut bij.
- **Privacy:** online draait de sorteerder op een server van Streamlit, niet op je laptop. Upload daar dus nooit
  echte klantberichten met namen, e-mailadressen of andere persoonsgegevens.
- **Wat staat er NIET online:** de ruwe dataset (`data/ruw/`, te groot) en de Excel-bestanden met verzonnen berichten
  op naam van echte bedrijven (`data/eigen/bedrijven/`). Die staan in `.gitignore`. Je kunt ze wel zelf uploaden
  in de online sorteerder als je ze wilt laten zien.
- **Licentie:** het boekenmodel is getraind op de Dutch Book Review Dataset (CC BY-NC-SA 4.0). Niet-commercieel
  gebruik met naamsvermelding mag; de bron staat in de README.

## Lukt het niet?
Staat er rood in het logboek van Streamlit (rechtsonder **Manage app**)? Kopieer de laatste regels en vraag om hulp.
De meest waarschijnlijke oorzaak is een Python-versie waarvoor een van de pakketten in `requirements.txt` niet bestaat;
kies dan bij stap 4 een andere Python-versie.

# Ändringar

Formatet följer [Keep a Changelog](https://keepachangelog.com/sv/1.1.0/). Versionerna är förhandsversioner.

## [0.1.2] – 2026-12-07 – tangentbordet och skärmläsare

- `origomap/origo.js` från Rita Översiktsplan (efter 0.1.33): kartan går att nå med Tab och flytta och zooma med
  tangentbordet (pilarna, + och −) när den har fokus, och har en beskrivning för skärmläsare. Fokusramen kommer med
  `textkarta.css` i nästa version av pluginet.
- Automatiska kontroller på GitHub, som i organisationens övriga repon: testerna (`tests/`), kodanalys med CodeQL
  (JavaScript och Python), OpenSSF Scorecard och Dependabot för GitHub Actions.
- README länkar till tillägget för Hajk, [rita-oversiktsplan-hajk](https://github.com/ritaplan/rita-oversiktsplan-hajk).

## [0.1.1] – 2026-12-06 – origo.js från Rita Översiktsplan 0.1.33

- **`origomap/origo.js` från Rita Översiktsplan 0.1.33:**
  - Bakgrunden kan vara en WMS (lagret i gruppen `background` i `index.json`), inte bara OpenStreetMap. Den tonas ned
    på samma sätt.
  - Sidan säger till om planen i GeoServer har ändrats efter exporten (`kontroll` i `teman.json`). Det kräver
    `textkarta.js` från 0.1.33; med en äldre textkarta, eller utan `kontroll`, hoppas kontrollen över.
- `skapa_sida.py` skriver ännu inte `kontroll` eller en WMS-bakgrund, så sidor som det bygger har OpenStreetMap och
  ingen kontroll, som förut. Origo-paketet som Rita Översiktsplan 0.1.33 exporterar har båda.
- README: länk till testkartan och skärmbilder.

## [0.1.0] – första versionen

- **Origo-sida med översiktsplanens text:** `origomap/origo.js` och `origo.css` sätter in textdelen från Rita
  Översiktsplans webbkarta i en Origo-karta. Planens lager kommer från GeoServer som en enda WMS-bild där temat i texten
  väljer tabellerna. Bakgrunden är nedtonad, och *Hela planen* står som en rund knapp under zoomknapparna.
- **`verktyg/skapa_sida.py`** bygger sidan ur webbkartan: `index.html`, Origos `index.json`, `teman.json` och
  lagerlistan för GeoServer. Med `--origo` kopieras Origos filer in.
- **`verktyg/konfigurera_geoserver.py`** ställer in GeoServer via REST: arbetsyta, databaskoppling, ett lager per
  tabell, pluginets stil och samma stil utan etiketter. Uppgifterna läses ur miljövariabler eller en fil.
- Provad med en påhittad exempelplan, Origo 2.10 och GeoServer 3.0.2.

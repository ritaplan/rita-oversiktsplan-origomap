# Ändringar

Formatet följer [Keep a Changelog](https://keepachangelog.com/sv/1.1.0/). Versionerna är förhandsversioner.

## [0.1.4] – 2026-12-11 – lagerpanel

- `origomap/origo.js` och `origo.css` från Rita Översiktsplan 0.1.37: teckenförklaringen är ersatt av en lagerpanel.
  Knappen **Lager** står som en rund knapp under *Hela planen* uppe till vänster och fäller ut panelen mellan texten
  och kartan (i mobilen bara över kartan). Läsaren kan tända och släcka alla planens lager, också i andra teman än
  det avsnittet visar, och *Återställ till vyn* tar kartan tillbaka. GeoServer ritar de tända lagren (`LAYERS` och
  `CQL_FILTER` ur `Textkarta.wmsParams`).
- Sidan **kräver `textkarta.js`, `textkarta.css` och `index.html` från Rita Översiktsplan 0.1.37** eller senare. Med
  en äldre textdel kan kartan visa alla lager när läsaren släcker något.
- `origo.js` mäter inte längre Origos skalstock (knappen står inte där).

## [0.1.3] – 2026-12-11 – tänd och släck i teckenförklaringen

- `origomap/origo.js` från Rita Översiktsplan 0.1.35–0.1.36: varje rad i teckenförklaringen har en kryssruta som tänder och
  släcker innehållet i kartan. Det släckta ritas inte av GeoServer (`CQL_FILTER`, ett filter per lager; ett lager där
  allt är släckt hämtas inte). Beräkningen av lager, stilar och filter ligger nu i `textkarta.js`
  (`Textkarta.wmsParams`), så sidan **kräver `textkarta.js` från Rita Översiktsplan 0.1.35** eller senare.
- Skalstocken täcker inte längre teckenförklaringen i bredare fönster: teckenförklaringen ställer sig ovanför den,
  var Origo än placerar den (`origo.js` och `origo.css` från Rita Översiktsplan 0.1.36).
- `skapa_sida.py` skriver `lagerinfo` i `teman.json`: gruppen, geometrin och fältet med värdet för varje lager.
- Provad på testkartan med GeoServer 3.0.2 och Origo 2.10.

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

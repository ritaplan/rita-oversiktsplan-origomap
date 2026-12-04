# Ändringar

Formatet följer [Keep a Changelog](https://keepachangelog.com/sv/1.1.0/). Versionerna är förhandsversioner.

## [0.1.0] – första versionen

- **Origo-sida med översiktsplanens text:** `origomap/origo.js` och `origo.css` sätter in textdelen från Rita
  Översiktsplans webbkarta i en Origo-karta. Planens lager kommer från GeoServer som en enda WMS-bild där temat i texten
  väljer tabellerna. Bakgrunden är nedtonad, och *Hela planen* står som en rund knapp under zoomknapparna.
- **`verktyg/skapa_sida.py`** bygger sidan ur webbkartan: `index.html`, Origos `index.json`, `teman.json` och
  lagerlistan för GeoServer. Med `--origo` kopieras Origos filer in.
- **`verktyg/konfigurera_geoserver.py`** ställer in GeoServer via REST: arbetsyta, databaskoppling, ett lager per
  tabell, pluginets stil och samma stil utan etiketter. Uppgifterna läses ur miljövariabler eller en fil.
- Provad med en påhittad exempelplan, Origo 2.10 och GeoServer 3.0.2.

# Rita Översiktsplan – Origo-karta

> **Arkiverat i december 2026.** Det här arkivet uppdateras inte längre. Rita Översiktsplan gör samma sida och
> samma skript direkt ur QGIS: dialogen *Webbkarta* → *Exportera* → *Origo med GeoServer*. Se
> [handboken](https://github.com/ritaplan/rita-oversiktsplan/blob/main/docs/handbok/webbkarta.md#origo-med-geoserver).

Översiktsplanens text bredvid en [Origo](https://github.com/origo-map/origo)-karta. Texten styr kartan: när du läser
ett avsnitt visar kartan temat och markerar det som avsnittet handlar om. Kartbilden kommer från GeoServer.

Det här är ett tillägg till QGIS-pluginet [Rita Översiktsplan](https://github.com/ritaplan/rita-oversiktsplan). Pluginet
gör webbkartan: texten ur planhandlingen (Word), planens objekt och kopplingarna mellan avsnitt och objekt. Arkivet
här sätter in webbkartans textdel i en Origo-sida och ställer in GeoServer för den. Samma sak för Hajk finns i
[rita-oversiktsplan-hajk](https://github.com/ritaplan/rita-oversiktsplan-hajk).

**Prova testkartan:** <https://ritaplan.xyz/oversiktsplan/> – en påhittad översiktsplan för Exempelstads kommun,
med Origo och GeoServer på samma sätt som här.

![Avsnittet om Norrby: kartan zoomar till utvecklingsområdet och markerar det](docs/bilder/avsnitt-norrby.png)

*Ett avsnitt om ett område: kartan zoomar dit och markerar det. Namnet i texten är en länk till objektet i kartan.*

![Avsnittet Grön- och blåstruktur: kartan visar hela temat utvecklingsinriktning](docs/bilder/tema-gron-och-blastruktur.png)

*Ett avsnitt om ett tema: kartan byter till temat (här utvecklingsinriktningen) och visar det som avsnittet handlar om.*

> **Enklast: exportera från pluginet.** I Rita Översiktsplan 0.1.29 har dialogen *Webbkarta* paketet
> *Origo med GeoServer*, som gör samma sida och samma GeoServer-skript som verktygen här, direkt ur planen i QGIS.
> Verktygen i det här arkivet behövs när du bara har en fristående webbkarta (mappen från pluginets export) och vill
> göra Origo-sidan på servern, eller vill bygga in stegen i en egen publicering.

> **Förhandsversion.** Provad med en påhittad exempelplan, Origo 2.10 och GeoServer 3.0.2 på en server. Inte provad
> med en riktig översiktsplan eller i en kommuns egen Origo. Kräver Rita Översiktsplan 0.1.29 eller senare.

## Så fungerar sidan

- Sidan är webbkartans `index.html` med Origo i kartdelen. Webbkartans egen karta startar inte; `origo.js` startar
  textdelen med Origos karta i stället.
- Planens lager är **ett** WMS-lager i Origo, ritat som en enda bild. När temat byts i texten ändrar `origo.js` vilka
  tabeller GeoServer ritar (`LAYERS`), så att bara temat och planens gräns syns.
- Knappen **Lager** (rund, under *Hela planen* uppe till vänster) fäller ut lagerpanelen mellan texten och kartan:
  alla planens lager med symboler och kryssrutor, så att läsaren kan tända och släcka vad som helst, också lager i
  andra teman. *Återställ till vyn* tar kartan tillbaka till det avsnittet visar. `origo.js` ber GeoServer rita de
  tända lagren (`LAYERS`) och inte de släckta värdena (`CQL_FILTER`, ett filter per lager, med uppgifterna i
  `lagerinfo` i `teman.json`). **Kräver `textkarta.js`, `textkarta.css` och `index.html` från Rita Översiktsplan
  0.1.37** eller senare.
- GeoServer ritar med stilarna utan etiketter (`<lager>_utan_text`). Namnen i kartan skriver textdelen själv, ovanpå
  markeringen, så att de inte blir dubbla.
- Bakgrunden är OpenStreetMap, alltid nedtonad. Origos egen lagerlista, objektinfo och knappen för stor karta tas bort:
  textdelen har egen lagerpanel, egen info med länkar till texten och knappen *Hela planen*.
- Kartan är i SWEREF 99 TM. GeoServer räknar om planens lager om planen har ett annat koordinatsystem.

## Det här behövs

- Planen i **PostGIS**, sparad med Rita Översiktsplan (eller planens GeoPackage i GeoServer, se `--tabellnamn`).
- **GeoServer** med en användare som får ändra konfigurationen via REST, och en databasanvändare som får läsa planens
  schema.
- En uppackad **Origo-utgåva** ([origo-map/origo](https://github.com/origo-map/origo/releases)): mappen med `css/`,
  `js/` och `img/`.
- En webbserver för sidans filer, där GeoServers WMS nås från samma adress (annars stoppar webbläsaren anropen).
- Python 3.9 eller senare. Verktygen använder bara Pythons egna moduler.

## Gör så här

1. **I QGIS, med Rita Översiktsplan:**
   - Skapa bokmärken i planhandlingen och koppla avsnitten till planens innehåll.
   - Skriv webbkartan (*Webbkarta*) till en mapp.
   - Spara stilarna med *Spara stilar för GeoServer (SLD)…* till en annan mapp.
2. **Bygg sidan:**

   ```
   python verktyg/skapa_sida.py --webbkarta <webbkartans mapp> --origo <Origo-utgåvan> --wms /geoserver/oversiktsplan/wms --ut <sidans mapp>
   ```

   `--wms` är adressen till GeoServers WMS för arbetsytan, sett från sidan. `--arbetsyta` är arbetsytan i GeoServer
   (standard `oversiktsplan`). I Git Bash på Windows görs en adress som börjar med `/` om till en filsökväg: kör då
   med `MSYS_NO_PATHCONV=1` först på raden, eller i PowerShell.
3. **Ställ in GeoServer.** Skriv uppgifterna i en fil som bara du kan läsa, till exempel `geoserver.env`:

   ```
   GEOSERVER_URL=http://127.0.0.1:8080/geoserver
   GEOSERVER_LOSENORD=…
   PG_VARD=localhost
   PG_DATABAS=gis
   PG_SCHEMA=oversiktsplan
   PG_ANVANDARE=karta_ro
   PG_LOSENORD=…
   ```

   Kör sedan:

   ```
   python verktyg/konfigurera_geoserver.py --lager <sidans mapp>/geoserver-lager.json --stilar <stilarnas mapp> --env-fil geoserver.env
   ```

   Skriptet skapar arbetsytan, kopplingen till databasen och ett lager per tabell som planen har innehåll i, var och ett
   med två stilar: pluginets stil och samma stil utan etiketter. Det kan köras om. Lösenorden skrivs aldrig ut. Alla
   inställningar står i `python verktyg/konfigurera_geoserver.py --help`.
   - `PG_VARD` är databasens adress sedd från GeoServer. Om båda körs i Docker är det databasens tjänstnamn.
   - `PG_PORT` har standardvärdet 5432 och `PG_SSL` standardvärdet `PREFER`.
   - `GEOSERVER_ANVANDARE` har standardvärdet `admin`. `GEOSERVER_ARBETSYTA` och `GEOSERVER_KOPPLING` har
     standardvärdena `oversiktsplan` och `plan`.
4. **Lägg ut sidans mapp** på webbservern. Ta inte med `geoserver-lager.json` om du inte vill visa tabellnamnen (filen
   behövs bara i steg 3).

## Filer

| Fil | Vad |
|---|---|
| `origomap/origo.js` | startar Origo och textdelen, byter lager, stil och filter i GeoServer efter temat och lagerpanelen, placerar knapparna |
| `origomap/origo.css` | textdelens knappar i Origos stil, Origos skalstock och källor på rätt plats |
| `verktyg/skapa_sida.py` | bygger sidan: `index.html`, Origos `index.json`, `teman.json` (tema → lager, `lagerinfo`) och lagerlistan för GeoServer |
| `verktyg/konfigurera_geoserver.py` | ställer in GeoServer via REST |
| `tests/` | tester av verktygen utan server: `python -m unittest discover tests` |

## Kända begränsningar

- `skapa_sida.py` gör bara kartor i SWEREF 99 TM med OpenStreetMap som bakgrund. `origo.js` klarar också en WMS som
  bakgrund. Rita Översiktsplan 0.1.33 exporterar själv ett Origo-paket, där du kan välja en lokal SWEREF 99-zon och en
  WMS-bakgrund.
- Stilarna är QGIS SLD 1.1 med pluginets anpassningar för GeoServer. Egna punktsymboler (SVG) laddas upp bredvid
  stilarna, men det är inte provat med en riktig plan.
- GeoServers objektinfo används inte: ett klick i kartan visar textdelens egen info.

## Licens

GPL-2.0-or-later, som Rita Översiktsplan. Se `LICENSE`. Origo (BSD-2-Clause) och OpenLayers följer inte med i arkivet.

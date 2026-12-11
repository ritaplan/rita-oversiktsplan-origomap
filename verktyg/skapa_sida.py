"""Bygger en Origo-sida med översiktsplanens text bredvid kartan, ur en webbkarta från Rita Översiktsplan.

    python verktyg/skapa_sida.py --webbkarta <mapp> --wms <adress> --ut <mapp> [--arbetsyta oversiktsplan]
                                 [--origo <mapp>] [--tabellnamn postgis|geopackage]

``--webbkarta`` är mappen som Rita Översiktsplan skriver med *Webbkarta (prov)* (index.html, plan.json,
planhandling.html, textkarta.js/css, vendor/, bilder/). ``--wms`` är GeoServers WMS för arbetsytan, gärna en adress
på samma server som sidan (till exempel ``/geoserver/oversiktsplan/wms``). ``--origo`` är en uppackad Origo-utgåva
(mappen med ``css/``, ``js/`` och ``img/``): de kopieras till sidan. Origo hämtar sina ikoner från ``css/`` bredvid
sidan, så utan ``--origo`` måste de tre mapparna läggas (eller länkas) dit på annat sätt.

I ``--ut`` hamnar webbkartans filer och:
- ``index.html``: webbkartans sida med Origo i kartdelen,
- ``index.json``: Origos konfiguration (SWEREF 99 TM, OpenStreetMap och planens lager som ett WMS-lager),
- ``teman.json``: vilka lager i GeoServer som hör till vilket tema i texten, och ritordningen,
- ``origo.js``/``origo.css`` ur ``origomap/``,
- ``geoserver-lager.json``: lagren som ``konfigurera_geoserver.py`` ska skapa.

Ren Python (3.9 eller senare), inget annat behövs."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGOMAP = HERE.parent / "origomap"

BOUNDARY = "plangeometri"
POLYGON_ONLY = {"plangeometri", "omrade"}  # tabeller utan _polygon/_line/_point
GEOMETRY = {"yta": "polygon", "linje": "line", "punkt": "point"}
DRAWING_ORDER = {"polygon": 0, "line": 1, "point": 2}  # ytor underst, planens gräns överst
# Fältet som teckenförklaringens värden kommer ur (som Rita Översiktsplans styles.field_for)
VALUE_FIELD = {"utvecklingsinriktning": "kompletterandeInnehallstyp"}
DEFAULT_VALUE_FIELD = "innehallstyp_varde"
# Som Rita Översiktsplans storage.db_name: PostgreSQL kortar namn till 63 byte
MAX_IDENTIFIER = 63
SHORT_NAMES = {"sarskiltvardefullabyggnadsverkallmannaplatserochbebyggelseomraden": "sarskiltvardefullkulturmiljo"}

# SWEREF 99 TM; GeoServer räknar om planens lager till kartans koordinatsystem
PROJECTION = {
    "projectionCode": "EPSG:3006",
    "projectionExtent": [-1200000, 4700000, 2600000, 8500000],
    "proj4Defs": [{"code": "EPSG:3006",
                   "projection": "+proj=utm +zone=33 +ellps=GRS80 +towgs84=0,0,0,0,0,0,0 +units=m +no_defs"}],
    "extent": [-1200000, 4700000, 2600000, 8500000],
    "center": [600000, 6900000],
    "zoom": 1,
    "resolutions": [4096, 2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1, 0.5, 0.25, 0.125, 0.0625],
}


def db_name(name: str, postgis: bool = True) -> str:
    """Tabellens namn i databasen (samma regel som Rita Översiktsplan)."""
    if not postgis or len(name.encode("utf-8")) <= MAX_IDENTIFIER:
        return name
    for long, short in SHORT_NAMES.items():
        name = name.replace(long, short)
    if len(name.encode("utf-8")) <= MAX_IDENTIFIER:
        return name
    digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
    head = name.encode("utf-8")[:MAX_IDENTIFIER - 9].decode("utf-8", "ignore")
    return f"{head}_{digest}"


def table_of(group: str, geometry: str) -> str:
    """Tabellen i Boverkets databasmodell (som Rita Översiktsplan skriver den) för en grupp och geometri."""
    if group in POLYGON_ONLY:
        return f"innehall_op_{group}"
    return f"innehall_op_{group}_{GEOMETRY.get(geometry, geometry)}"


def plan_layers(plan: dict, postgis: bool = True) -> list[dict]:
    """Lagren som planen har innehåll i, i ritordning: ytor, linjer, punkter och planens gräns sist (överst)."""
    found: dict[str, dict] = {}
    for feature in plan["objekt"]["features"]:
        props = feature["properties"]
        group, geometry = props["grupp"], props.get("geometri", "yta")
        source = table_of(group, geometry)
        entry = found.setdefault(source, {
            "tabell": source, "lager": db_name(source, postgis), "grupp": group,
            "geometri": "polygon" if group in POLYGON_ONLY else GEOMETRY.get(geometry, geometry),
            "teckengeometri": geometry,  # geometrin som i teckenförklaringen (yta, linje, punkt)
            "titel": props.get("gruppnamn") or group, "antal": 0})
        entry["antal"] += 1
    return sorted(found.values(), key=lambda e: (e["grupp"] == BOUNDARY, DRAWING_ORDER.get(e["geometri"], 0)))


def origo_config(plan: dict, layers: list[dict], wms: str, workspace: str) -> dict:
    """Origos konfiguration: bakgrunden (byts mot en nedtonad i origo.js) och ETT WMS-lager med planens gräns, där
    origo.js byter lagerlistan (LAYERS) efter temat i texten."""
    boundary = next((l["lager"] for l in layers if l["grupp"] == BOUNDARY), layers[0]["lager"])
    config = dict(PROJECTION)
    config.update({
        "target": "#app-wrapper",
        "controls": [],  # textkartan har egen teckenförklaring, info och Hela planen
        "pageSettings": {"mapGrid": {"visible": False}},
        "featureinfoOptions": {"infowindow": "overlay", "pinning": False},
        "source": {workspace: {"url": wms}},
        "groups": [{"name": "plan", "title": plan.get("titel") or "Översiktsplanen", "expanded": True},
                   {"name": "background", "title": "Bakgrundskartor", "expanded": True}],
        "layers": [
            # Ett lager per tabell som rutor ger ett tjugotal anrop per kartbild; en enda bild räcker
            {"name": f"{workspace}:{boundary}", "title": "Översiktsplanen", "group": "plan", "source": workspace,
             "type": "WMS", "renderMode": "image", "format": "image/png", "visible": True, "queryable": False},
            {"name": "osm", "title": "OpenStreetMap", "group": "background", "type": "OSM", "visible": True,
             "queryable": False},
        ],
    })
    return config


def layer_info(layers: list[dict], workspace: str) -> dict[str, dict]:
    """Per lager i GeoServer: gruppen, geometrin och fältet som teckenförklaringens värden kommer ur. Med dem ber
    sidan GeoServer att inte rita det som läsaren släckt i teckenförklaringen (``CQL_FILTER``)."""
    return {f"{workspace}:{layer['lager']}": {"grupp": layer["grupp"], "geometri": layer.get("teckengeometri", ""),
                                              "falt": VALUE_FIELD.get(layer["grupp"], DEFAULT_VALUE_FIELD)}
            for layer in layers}


def themes(layers: list[dict], workspace: str) -> dict:
    """teman.json för origo.js: lagret i Origo, ritordningen, tema (gruppen i plan.json) -> lagernamn och
    uppgifterna om varje lager för teckenförklaringens kryssrutor (``lagerinfo``)."""
    boundary = next((l["lager"] for l in layers if l["grupp"] == BOUNDARY), layers[0]["lager"])
    result: dict[str, list[str]] = {}
    for layer in layers:
        result.setdefault(layer["grupp"], []).append(f"{workspace}:{layer['lager']}")
    return {"lager": f"{workspace}:{boundary}", "ordning": [f"{workspace}:{l['lager']}" for l in layers],
            "teman": result, "lagerinfo": layer_info(layers, workspace)}


ORIGO_FOLDERS = ("css", "js", "img")


def page(index_html: str) -> str:
    """Webbkartans index.html med Origo i kartdelen. ``data-annan-karta`` gör att webbkartan inte startar sin egen
    karta; origo.js startar textkartan med Origos karta. Origos filer ligger i sidans mapp (css/, js/, img/)."""
    replacements = [
        ('<html lang="sv">', '<html lang="sv" data-annan-karta>'),
        ('<link rel="stylesheet" href="vendor/ol.css">', '<link rel="stylesheet" href="css/style.css">'),
        ('<link rel="stylesheet" href="textkarta.css">',
         '<link rel="stylesheet" href="textkarta.css">\n  <link rel="stylesheet" href="origo.css">'),
        ('<script defer src="textkarta.js"></script>',
         '<script defer src="js/origo.min.js"></script>\n  <script defer src="textkarta.js"></script>\n'
         '  <script defer src="origo.js"></script>'),
        ('<div id="karta"></div>', '<div id="karta"><div id="app-wrapper"></div></div>'),
    ]
    for old, new in replacements:
        if old not in index_html:
            raise ValueError(f"Webbkartans index.html ser inte ut som väntat (saknar {old!r}). "
                             "Är den skriven av Rita Översiktsplan 0.1.29 eller senare?")
        index_html = index_html.replace(old, new)
    return index_html


def build(webbkarta: Path, out: Path, wms: str, workspace: str = "oversiktsplan", origo: Path | None = None,
          postgis: bool = True) -> list[dict]:
    plan_file = webbkarta / "plan.json"
    if not plan_file.is_file():
        raise FileNotFoundError(f"{plan_file} finns inte: välj mappen som Rita Översiktsplan skrev webbkartan i")
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    layers = plan_layers(plan, postgis)
    if not layers:
        raise ValueError("Planen har inget innehåll med geometri")
    if origo is not None and (any(not (origo / name).is_dir() for name in ORIGO_FOLDERS)
                              or not (origo / "js" / "origo.min.js").is_file()):
        raise FileNotFoundError(f"{origo} ser inte ut som en Origo-utgåva (saknar css/, js/origo.min.js eller img/)")
    if out.resolve() != webbkarta.resolve():
        shutil.copytree(webbkarta, out, dirs_exist_ok=True)
    (out / "index.html").write_text(page((webbkarta / "index.html").read_text(encoding="utf-8")),
                                    encoding="utf-8")
    (out / "index.json").write_text(json.dumps(origo_config(plan, layers, wms, workspace), ensure_ascii=False,
                                               indent=1), encoding="utf-8")
    (out / "teman.json").write_text(json.dumps(themes(layers, workspace), ensure_ascii=False, indent=1),
                                    encoding="utf-8")
    (out / "geoserver-lager.json").write_text(json.dumps(layers, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in ("origo.js", "origo.css"):
        shutil.copy(ORIGOMAP / name, out / name)
    if origo is not None:
        for name in ORIGO_FOLDERS:
            shutil.copytree(origo / name, out / name, dirs_exist_ok=True)
    return layers


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--webbkarta", type=Path, required=True, help="mappen med webbkartan från Rita Översiktsplan")
    parser.add_argument("--wms", required=True, help="GeoServers WMS för arbetsytan, t.ex. /geoserver/oversiktsplan/wms")
    parser.add_argument("--ut", type=Path, required=True, help="mappen där sidan skrivs")
    parser.add_argument("--arbetsyta", default="oversiktsplan", help="arbetsytan i GeoServer (standard oversiktsplan)")
    parser.add_argument("--origo", type=Path, help="uppackad Origo-utgåva (css/, js/, img/) som kopieras till sidan")
    parser.add_argument("--tabellnamn", choices=("postgis", "geopackage"), default="postgis",
                        help="planen ligger i PostGIS (långa namn kortas som i pluginet) eller i en GeoPackage")
    args = parser.parse_args(argv)
    try:
        layers = build(args.webbkarta, args.ut, args.wms, args.arbetsyta, args.origo, args.tabellnamn == "postgis")
    except (OSError, ValueError) as exc:
        print(f"Fel: {exc}", file=sys.stderr)
        return 1
    print(f"Skrev sidan i {args.ut} med {len(layers)} lager:")
    for layer in layers:
        print(f"  {layer['lager']} ({layer['antal']} objekt)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

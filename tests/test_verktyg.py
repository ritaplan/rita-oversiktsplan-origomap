"""Verktygen utan server: sidan som skapa_sida.py bygger och stilen utan etiketter. Ren Python.

    python -m unittest discover tests
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "verktyg"))

import konfigurera_geoserver as kg  # noqa: E402
import skapa_sida  # noqa: E402

INDEX = """<!doctype html>
<html lang="sv">
<head>
  <link rel="stylesheet" href="vendor/ol.css">
  <link rel="stylesheet" href="textkarta.css">
  <script src="vendor/ol.js"></script>
  <script defer src="plan.js"></script>
  <script defer src="textkarta.js"></script>
</head>
<body><section id="kartdel"><div id="karta"></div></section></body>
</html>
"""
LONG = "sarskiltvardefullabyggnadsverkallmannaplatserochbebyggelseomraden"


def feature(group, geometry, name="Gruppen"):
    return {"type": "Feature", "geometry": None,
            "properties": {"id": f"{group}-{geometry}", "grupp": group, "gruppnamn": name, "geometri": geometry}}


PLAN = {"titel": "Översiktsplan 2045", "objekt": {"type": "FeatureCollection", "features": [
    feature("utvecklingsinriktning", "punkt", "Utvecklingsinriktning"),
    feature("plangeometri", "yta", "Plangeometri"),
    feature("markochvattenanvandning", "yta", "Mark- och vattenanvändning"),
    feature("markochvattenanvandning", "yta", "Mark- och vattenanvändning"),
    feature("utvecklingsinriktning", "linje", "Utvecklingsinriktning"),
    feature(LONG, "yta", "Särskilt värdefull kulturmiljö"),
    feature("omrade", "yta", "Område"),
]}}


class PageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.web = self.tmp / "webbkarta"
        self.web.mkdir()
        (self.web / "index.html").write_text(INDEX, encoding="utf-8")
        (self.web / "plan.json").write_text(json.dumps(PLAN), encoding="utf-8")
        self.out = self.tmp / "sida"
        self.origo = self.tmp / "origo-2.10.0"
        for name in ("css", "js", "img"):
            (self.origo / name).mkdir(parents=True)
        (self.origo / "js" / "origo.min.js").write_text("// Origo", encoding="utf-8")
        self.layers = skapa_sida.build(self.web, self.out, "/geoserver/op/wms", "op", origo=self.origo)

    def read(self, name):
        return json.loads((self.out / name).read_text(encoding="utf-8"))

    def test_layers_are_drawn_areas_first_and_the_plan_boundary_on_top(self):
        names = [l["lager"] for l in self.layers]
        self.assertEqual(names[-1], "innehall_op_plangeometri")
        self.assertLess(names.index("innehall_op_markochvattenanvandning_polygon"),
                        names.index("innehall_op_utvecklingsinriktning_line"))
        self.assertLess(names.index("innehall_op_utvecklingsinriktning_line"),
                        names.index("innehall_op_utvecklingsinriktning_point"))
        self.assertEqual(next(l["antal"] for l in self.layers if l["grupp"] == "markochvattenanvandning"), 2)

    def test_long_table_names_are_shortened_like_the_plugin_does_for_postgis(self):
        layer = next(l for l in self.layers if l["grupp"] == LONG)
        self.assertEqual(layer["tabell"], f"innehall_op_{LONG}_polygon")
        self.assertEqual(layer["lager"], "innehall_op_sarskiltvardefullkulturmiljo_polygon")
        self.assertEqual(skapa_sida.db_name(layer["tabell"], postgis=False), layer["tabell"])

    def test_the_themes_map_the_text_groups_to_geoserver_layers(self):
        themes = self.read("teman.json")
        self.assertEqual(themes["lager"], "op:innehall_op_plangeometri")
        self.assertEqual(themes["teman"]["utvecklingsinriktning"],
                         ["op:innehall_op_utvecklingsinriktning_line", "op:innehall_op_utvecklingsinriktning_point"])
        self.assertEqual(themes["teman"][LONG], ["op:innehall_op_sarskiltvardefullkulturmiljo_polygon"])

    def test_each_layer_says_which_legend_rows_it_draws_so_they_can_be_turned_off(self):
        info = self.read("teman.json")["lagerinfo"]
        self.assertEqual(set(info), set(self.read("teman.json")["ordning"]))
        self.assertEqual(info["op:innehall_op_utvecklingsinriktning_line"],
                         {"grupp": "utvecklingsinriktning", "geometri": "linje", "falt": "kompletterandeInnehallstyp"})
        self.assertEqual(info["op:innehall_op_markochvattenanvandning_polygon"],
                         {"grupp": "markochvattenanvandning", "geometri": "yta", "falt": "innehallstyp_varde"})
        self.assertEqual(info["op:innehall_op_sarskiltvardefullkulturmiljo_polygon"]["grupp"], LONG)

    def test_origo_gets_one_image_layer_from_the_wms(self):
        config = self.read("index.json")
        plan_layers = [l for l in config["layers"] if l["group"] == "plan"]
        self.assertEqual(len(plan_layers), 1)
        self.assertEqual(plan_layers[0]["renderMode"], "image")
        self.assertEqual(config["source"], {"op": {"url": "/geoserver/op/wms"}})
        self.assertEqual(config["controls"], [])

    def test_the_page_starts_origo_instead_of_the_web_maps_own_map(self):
        html = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn("data-annan-karta", html)
        self.assertIn('href="css/style.css"', html)
        self.assertIn('src="js/origo.min.js"', html)
        self.assertTrue((self.out / "js" / "origo.min.js").is_file())  # Origo hämtar sina ikoner från css/ bredvid
        self.assertIn('<div id="app-wrapper"></div>', html)
        self.assertTrue((self.out / "origo.js").is_file())
        self.assertTrue((self.out / "geoserver-lager.json").is_file())

    def test_a_folder_that_is_not_origo_is_refused(self):
        with self.assertRaises(FileNotFoundError):
            skapa_sida.build(self.web, self.tmp / "annan", "/wms", origo=self.web)

    def test_an_unexpected_page_is_refused(self):
        (self.web / "index.html").write_text("<html></html>", encoding="utf-8")
        with self.assertRaises(ValueError):
            skapa_sida.build(self.web, self.tmp / "annan", "/wms")


class StyleTests(unittest.TestCase):
    SLD = b"""<StyledLayerDescriptor version="1.1.0"><se:FeatureTypeStyle>
    <se:Rule><se:Name>Yta</se:Name><se:PolygonSymbolizer><se:Fill/></se:PolygonSymbolizer></se:Rule>
    <se:Rule><se:MaxScaleDenominator>100000</se:MaxScaleDenominator>
     <se:TextSymbolizer><se:Label><ogc:PropertyName>namn</ogc:PropertyName></se:Label></se:TextSymbolizer>
    </se:Rule>
    <se:Rule><se:LineSymbolizer/><se:TextSymbolizer><se:Label>x</se:Label></se:TextSymbolizer></se:Rule>
    </se:FeatureTypeStyle></StyledLayerDescriptor>"""

    def test_labels_and_rules_that_only_had_labels_are_removed(self):
        plain = kg.without_labels(self.SLD)
        self.assertNotIn(b"TextSymbolizer", plain)
        self.assertEqual(plain.count(b"<se:Rule>"), 2)
        self.assertIn(b"PolygonSymbolizer", plain)
        self.assertIn(b"LineSymbolizer", plain)

    def test_qgis_styles_are_sent_as_symbology_encoding(self):
        self.assertEqual(kg.style_kind(self.SLD), "application/vnd.ogc.se+xml")
        self.assertEqual(kg.style_kind(b'<StyledLayerDescriptor version="1.0.0">'), "application/vnd.ogc.sld+xml")


if __name__ == "__main__":
    unittest.main()

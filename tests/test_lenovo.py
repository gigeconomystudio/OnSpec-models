# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Lenovo's lists of model names: one profile per model, found by the machine type its firmware reports."""
import os
import tempfile
import unittest

from tests import ONSPEC, REPO, tool
from onspec import index
from onspec.model import Board
from onspec.profiles import ProfileSet, load_profiles, validate_profiles

lenovo = tool("import-lenovo")

BY_TYPE = '''schema = 1
kind = "board"
name = "Lenovo ThinkPad X1 Carbon Gen 10"
[match]
vendor = "LENOVO"
types = ["21CB", "21CC"]
'''
CATALOG = '''\ufeff
<ModelList version="1.0">
 <Model name="ThinkPad X1 Carbon 10TH Gen Type 21CB 21CC" arch="Intel"><Types><Type>21CB</Type><Type>21CC</Type></Types></Model>
 <Model name="ThinkPad T14S Gen 6 Type 21R1 21R2" arch="AMD"><Types><Type>21R1</Type><Type> 21R2 </Type></Types></Model>
 <Model name="ThinkPad X12 DETACHABLE Gen 2 Type 21LK 21LL"><Types><Type>21LK</Type></Types></Model>
 <Model name="ThinkPad Yoga 11e 20E5 20E7"><Types><Type>20E5</Type><Type>20E7</Type></Types></Model>
 <Model name="ThinkCentre M75S Gen-2" arch="AMD"><Types><Type>11JA</Type></Types></Model>
 <Model name="ThinkCentre M715Q" arch="AMD"><Types><Type>10M4</Type><Type>10XX</Type></Types></Model>
 <Model name="ThinkCentre M715Q 2nd Gen" arch="AMD"><Types><Type>10VL</Type><Type>10XX</Type></Types></Model>
 <Model name="ThinkStation P5 Gen 2"><Types><Type>30GA</Type><Type>bad!</Type></Types></Model>
 <Model><Types><Type>30ZZ</Type></Types></Model>
</ModelList>
'''
SOLD = ["ThinkPad X1 Carbon Gen 10", "ThinkPad T14s Gen 6 (AMD)", "ThinkPad X12 Detachable Gen 2", "ThinkCentre M75s Gen 2"]


def profiles(files):
    d = tempfile.mkdtemp(prefix="onspec-names-")
    for name, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
        with open(os.path.join(d, name), "w") as f:
            f.write(text)
    return d


class ListedNamesTests(unittest.TestCase):
    """models/ holds the makers' lists. They are published in OnSpec's database, where a computer fetches
    only its own."""
    NAMES = os.path.join(REPO, "models")

    def test_every_listed_model_is_a_valid_profile_in_its_place(self):
        self.assertEqual(validate_profiles(self.NAMES, placed=True), [])
        self.assertGreater(len(load_profiles(self.NAMES)), 1500)

    def test_a_listed_model_never_shadows_a_profile_with_ratings(self):
        rated = {key for p in load_profiles(os.path.join(ONSPEC, "profiles")) for key in index.keys(p.kind, p.match) or ()}
        listed = {key for p in load_profiles(self.NAMES) for key in index.keys(p.kind, p.match) or ()}
        self.assertEqual(rated & listed, set())

    def test_known_models(self):
        ps = ProfileSet(load_profiles(self.NAMES))
        for name, machine, sold in (("21CCS00000", None, "Lenovo ThinkPad X1 Carbon Gen 10"),
                                    ("20L7CTO1WW", None, "Lenovo ThinkPad T480s"),
                                    ("LNVNB161216", "83Q6", "Lenovo Legion 5 15AGP11")):
            self.assertEqual(ps.for_board(Board(vendor="LENOVO", name=name, machine=machine)).name, sold)


class AllModelsTests(unittest.TestCase):
    """Lenovo's list of every model its diagnostics cover: the consumer lines the update catalog leaves out."""
    LIST = [{"name": "-UEFI Lenovo Diagnostics Tools V4.21.000"}, {"name": "Lenovo Legion 5 15AGP11 (83Q6)"},
            {"name": "IdeaPad Slim 5 13ARP10 (83J2)"}, {"name": "IdeaCentre AIO 27IPH11 (F0JH,F0JJ)"},
            {"name": "IdeaPad L340-15API (81LW,81LX))"}, {"name": "ThinkPad P51 (20HH.20HJ,20MM,20MN)"},
            {"name": "ThinkPad X13s (21BX,21BY) - N3HET45W"}, {"name": "ThinkPad X13s (21BX,21BY) fTPM - N3HET48W"},
            {"name": "Lenovo G41-35 (20555,80M7)"}, {"name": "ThinkVision T23d-10"}, {"name": "Yoga 7 16IAP7 (82QG)"},
            {"name": "Yoga 7 16IAP7 Twin (82QG)"}, {"name": "ThinkPad X1 Carbon 10th Gen (21CB,21CC)"}, {"name": 7}, {}]

    def setUp(self):
        self.found = dict(lenovo.listed(self.LIST))

    def test_each_model_and_its_machine_types(self):
        self.assertEqual(self.found["Legion 5 15AGP11"], ["83Q6"])              # "Lenovo" is added once, by the profile
        self.assertEqual(self.found["IdeaPad Slim 5 13ARP10"], ["83J2"])
        self.assertEqual(self.found["IdeaCentre AIO 27IPH11"], ["F0JH", "F0JJ"])
        self.assertEqual(self.found["IdeaPad L340-15API"], ["81LW", "81LX"])
        self.assertEqual(self.found["ThinkPad P51"], ["20HH", "20HJ", "20MM", "20MN"])
        self.assertEqual(self.found["G41-35"], ["80M7"])                        # an old five-digit type isn't one

    def test_one_model_listed_once_per_bios_is_one_model(self):
        self.assertEqual(self.found["ThinkPad X13s"], ["21BX", "21BY"])
        self.assertEqual(len([n for n in self.found if "X13s" in n]), 1)

    def test_what_is_not_a_computer_or_names_no_type_is_left_out(self):
        for name in self.found:
            self.assertNotIn("Diagnostics", name)
            self.assertNotIn("ThinkVision", name)
        self.assertFalse(any("82QG" in types for types in self.found.values()))      # two models claim it

    def test_the_catalog_comes_first(self):
        merged = dict(lenovo.merge(lenovo.models(CATALOG, SOLD), lenovo.listed(self.LIST)))
        self.assertEqual(merged["ThinkPad X1 Carbon Gen 10"], ["21CB", "21CC"])
        self.assertNotIn("ThinkPad X1 Carbon 10th Gen", merged)
        self.assertEqual(merged["Legion 5 15AGP11"], ["83Q6"])


class LenovoCatalogTests(unittest.TestCase):
    def setUp(self):
        self.models = dict(lenovo.models(CATALOG, SOLD))

    def test_names_are_spelled_as_lenovo_sells_them(self):
        self.assertEqual(self.models["ThinkPad X1 Carbon Gen 10"], ["21CB", "21CC"])
        self.assertEqual(self.models["ThinkPad T14s Gen 6 (AMD)"], ["21R1", "21R2"])       # the AMD one, by its arch
        self.assertEqual(self.models["ThinkPad X12 Detachable Gen 2"], ["21LK"])
        self.assertEqual(self.models["ThinkCentre M75s Gen 2"], ["11JA"])

    def test_a_name_lenovos_list_doesnt_have_is_tidied_not_guessed(self):
        self.assertEqual(self.models["ThinkPad Yoga 11e"], ["20E5", "20E7"])
        self.assertEqual(self.models["ThinkCentre M715q Gen 2"], ["10VL"])       # Lenovo's own lower-case suffix
        self.assertEqual(lenovo.tidy("ThinkPad T480S Type 20L7 20L8"), "ThinkPad T480s")
        self.assertEqual(lenovo.tidy("ThinkPad T14S 2IN1 Gen 2 Type 21M1"), "ThinkPad T14s 2-in-1 Gen 2")
        self.assertEqual(lenovo.tidy("ThinkStation P3 ULTRA SFF Gen 2"), "ThinkStation P3 Ultra SFF Gen 2")
        self.assertEqual(lenovo.tidy("ThinkPad X1 Carbon 7TH Gen"), "ThinkPad X1 Carbon Gen 7")
        self.assertEqual(lenovo.tidy("ThinkPad A485"), "ThinkPad A485")
        self.assertEqual(self.models["ThinkStation P5 Gen 2"], ["30GA"])      # only real machine types

    def test_a_sold_name_without_its_generation_or_chip_maker_is_found(self):
        sold = ["ThinkPad Z16 Gen 1", "ThinkPad L15 Gen 1 (Intel)", "ThinkPad L15 Gen 1 (AMD)"]
        catalog = """<ModelList><Model name="ThinkPad Z16 Type 21D4 21D5" arch="AMD"><Types><Type>21D4</Type></Types></Model>
<Model name="ThinkPad L15 Type 20U3" arch="Intel"><Types><Type>20U3</Type></Types></Model>
<Model name="ThinkPad L15 Type 20U7"><Types><Type>20U7</Type></Types></Model></ModelList>"""
        self.assertEqual(lenovo.models(catalog, sold), [("ThinkPad Z16 Gen 1", ["21D4"]), ("ThinkPad L15 Gen 1 (Intel)", ["20U3"]),
                                                        ("ThinkPad L15", ["20U7"])])       # which chip isn't said: not guessed

    def test_a_type_two_models_share_names_neither(self):
        self.assertEqual(self.models["ThinkCentre M715q"], ["10M4"])
        self.assertNotIn("10XX", [t for types in self.models.values() for t in types])

    def test_a_model_without_a_name_is_left_out(self):
        self.assertNotIn("30ZZ", [t for types in self.models.values() for t in types])

    def test_each_model_becomes_a_valid_profile(self):
        d = tempfile.mkdtemp(prefix="onspec-names-")
        written = lenovo.write(lenovo.models(CATALOG, SOLD), d)
        self.assertEqual(len(written), 8)
        self.assertIn(os.path.join(d, "board", "lenovo", "type", "21cb.toml"), written)     # where its id puts it
        self.assertEqual(validate_profiles(d, placed=True), [])
        ps = ProfileSet(load_profiles(d))
        self.assertEqual(ps.for_board(Board(vendor="LENOVO", name="21R1S00000")).name, "Lenovo ThinkPad T14s Gen 6 (AMD)")
        with open(written[0]) as f:
            self.assertIn(lenovo.CATALOG_URL, f.read())             # where the name came from

    def test_a_profile_someone_wrote_is_never_overwritten(self):
        d = profiles({"board/lenovo/type/21cb.toml": BY_TYPE + "# ratings added by hand\n"})
        lenovo.write(lenovo.models(CATALOG, SOLD), d)
        with open(os.path.join(d, "board/lenovo/type/21cb.toml")) as f:
            self.assertIn("ratings added by hand", f.read())


if __name__ == "__main__":
    unittest.main()

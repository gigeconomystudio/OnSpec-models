# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Makers whose firmware reports a product name or a code, not a machine type: Framework, Apple, Dell, HP."""
import os
import tempfile
import unittest

from tests import REPO, tool
from onspec.model import Board
from onspec.profiles import ProfileSet, load_profiles, validate_profiles

framework = tool("import-framework")

SOURCE = '''
        "Laptop" => Some(Platform::Laptop13IntelGen11),
        "Laptop (12th Gen Intel Core)" => Some(Platform::Laptop13IntelGen12),
        "Laptop 13 (AMD Ryzen 7040Series)" => Some(Platform::Laptop13Amd7080),
        "Laptop 13 (AMD Ryzen 7040 Series)" => Some(Platform::Laptop13Amd7080),
        "Laptop 16 (AMD Ryzen AI 300 Series)" => Some(Platform::Laptop16AmdAi300),
        "Desktop (AMD Ryzen AI Max 300 Series)" => Some(Platform::DesktopAmdAiMax300),
        _ => Some(Platform::UnknownSystem),
'''


class FrameworkTests(unittest.TestCase):
    def setUp(self):
        self.models = dict(framework.models(SOURCE))

    def test_each_model_with_every_spelling_its_firmware_uses(self):
        self.assertEqual(self.models["Laptop 13 (AMD Ryzen 7040 Series)"],
                         ["Laptop 13 (AMD Ryzen 7040 Series)", "Laptop 13 (AMD Ryzen 7040Series)"])
        self.assertEqual(self.models["Laptop 16 (AMD Ryzen AI 300 Series)"], ["Laptop 16 (AMD Ryzen AI 300 Series)"])
        self.assertEqual(self.models["Desktop (AMD Ryzen AI Max 300 Series)"], ["Desktop (AMD Ryzen AI Max 300 Series)"])

    def test_the_first_laptops_get_the_size_and_generation_their_firmware_leaves_out(self):
        self.assertEqual(self.models["Laptop 13 (11th Gen Intel Core)"], ["Laptop"])
        self.assertEqual(self.models["Laptop 13 (12th Gen Intel Core)"], ["Laptop (12th Gen Intel Core)"])
        self.assertEqual(len(self.models), 5)

    def test_each_becomes_a_valid_profile_in_its_place(self):
        d = tempfile.mkdtemp(prefix="onspec-products-")
        written = framework.write(framework.models(SOURCE), d)
        self.assertEqual(len(written), 5)
        self.assertEqual(validate_profiles(d, placed=True), [])
        ps = ProfileSet(load_profiles(d))
        self.assertEqual(ps.for_board(Board(vendor="Framework", name="FRANBMCP03", machine="Laptop")).name,
                         "Framework Laptop 13 (11th Gen Intel Core)")
        with open(written[0]) as f:
            self.assertIn(framework.SOURCE_URL, f.read())

    def test_the_listed_models(self):
        ps = ProfileSet(load_profiles(os.path.join(REPO, "models")))
        board = Board(vendor="Framework", name="FRANMZCP07", machine="Laptop 16 (AMD Ryzen 7040 Series)")
        self.assertEqual(ps.for_board(board).name, "Framework Laptop 16 (AMD Ryzen 7040 Series)")
        self.assertEqual(validate_profiles(os.path.join(REPO, "models"), placed=True), [])


class AppleTests(unittest.TestCase):
    PAGE = """<h1>Identify your MacBook Pro model</h1>
<h2 class="gb-header">MacBook Pro (16-inch, 2019)</h2><p class="gb-paragraph"><b>Year introduced:</b> 2019</p>
<p class="gb-paragraph"><b>Model Identifier: </b>MacBookPro16,1, MacBookPro16,4</p>
<h2 class="gb-header">MacBook Pro (13-inch, M1,&nbsp;2020)</h2><p><b>Model Identifier:</b> MacBookPro17,1</p>
<h2 class="gb-header">MacBook Pro (14-inch, M5)</h2><p><b>Model Identifier: </b>Mac17,2</p>
<h2 class="gb-header">MacBook Pro (14-inch, M5, Nano)</h2><p><b>Model Identifier: </b>Mac17,2</p>
<h2 class="gb-header">Learn more</h2><p>No identifier here.</p>"""

    def setUp(self):
        self.apple = tool("import-apple")

    def test_each_model_and_its_identifiers(self):
        found = dict(self.apple.models([self.PAGE]))
        self.assertEqual(found["MacBook Pro (16-inch, 2019)"], ["MacBookPro16,1", "MacBookPro16,4"])
        self.assertEqual(found["MacBook Pro (13-inch, M1, 2020)"], ["MacBookPro17,1"])
        self.assertNotIn("Learn more", found)

    def test_an_identifier_two_models_share_is_named_as_either(self):
        found = dict(self.apple.models([self.PAGE]))
        self.assertEqual(found["MacBook Pro (14-inch, M5) or MacBook Pro (14-inch, M5, Nano)"], ["Mac17,2"])

    def test_an_intel_mac_is_found_by_the_identifier_its_firmware_reports(self):
        d = tempfile.mkdtemp(prefix="onspec-products-")
        written = self.apple.write(self.apple.models([self.PAGE]), d)
        self.assertEqual(len(written), 3)
        self.assertEqual(validate_profiles(d, placed=True), [])
        ps = ProfileSet(load_profiles(d))
        board = Board(vendor="Apple Inc.", name="Mac-E1008331FDC96864", machine="MacBookPro16,1")
        self.assertEqual(ps.for_board(board).name, "Apple MacBook Pro (16-inch, 2019)")

    def test_the_listed_models(self):
        ps = ProfileSet(load_profiles(os.path.join(REPO, "models")))
        board = Board(vendor="Apple Inc.", name="Mac-937A206F2EE63C01", machine="MacBookPro15,1")
        self.assertEqual(ps.for_board(board).name, "Apple MacBook Pro (15-inch, 2018) or MacBook Pro (15-inch, 2019)")


class DriverPackCatalogTests(unittest.TestCase):
    DELL = """<?xml version="1.0"?><DriverPackManifest xmlns="openmanage/cm/dm"><DriverPackage><SupportedSystems>
<Brand key="4" prefix="LAT"><Display lang="en"><![CDATA[Latitude]]></Display>
<Model systemID="0A36" name="Latitude 7420"><Display lang="en"><![CDATA[7420]]></Display></Model>
<Model systemID="0A37" name="Latitude 7420"/><Model systemID="08B8" name="Latitude 3300"/>
<Model systemID="08B8" name="Latitue 3300"/></Brand>
<Brand key="9" prefix="X"><Display lang="en"><![CDATA[Dell Pro Max Desktops]]></Display>
<Model systemID="0D5F" name="FCT2250"/></Brand></SupportedSystems></DriverPackage></DriverPackManifest>"""
    HP = """<NewDataSet><HPClientDriverPackCatalog><ProductOSDriverPackList>
<ProductOSDriverPack><SystemId>880d</SystemId><SystemName>HP EliteBook 840 G8 Notebook PC</SystemName></ProductOSDriverPack>
<ProductOSDriverPack><SystemId>83b2</SystemId><SystemName>HP EliteBook 840 G5 Notebook PC</SystemName></ProductOSDriverPack>
<ProductOSDriverPack><SystemId>83B2,8846</SystemId><SystemName>HP EliteBook 850 G5 Notebook PC</SystemName></ProductOSDriverPack>
</ProductOSDriverPackList></HPClientDriverPackCatalog></NewDataSet>"""

    def setUp(self):
        self.packs = tool("import-driver-packs")

    def test_dell_models_with_their_system_codes(self):
        found = dict(self.packs.dell(self.DELL))
        self.assertEqual(found["Dell Latitude 7420"], ["0A36", "0A37"])
        self.assertEqual(found["Dell FCT2250"], ["0D5F"])
        self.assertEqual(len(found), 2)                 # a code two names claim names neither

    def test_hp_models_with_their_board_codes(self):
        found = dict(self.packs.hp(self.HP))
        self.assertEqual(found, {"HP EliteBook 840 G8 Notebook PC": ["880D"], "HP EliteBook 850 G5 Notebook PC": ["8846"]})

    def test_a_dell_is_found_by_its_firmwares_system_code_and_an_hp_by_its_board(self):
        d = tempfile.mkdtemp(prefix="onspec-products-")
        self.assertEqual(len(self.packs.write("Dell Inc.", self.packs.dell(self.DELL), d, "dell")), 2)
        self.assertEqual(len(self.packs.write("HP", self.packs.hp(self.HP), d, "hp")), 2)
        self.assertEqual(validate_profiles(d, placed=True), [])
        ps = ProfileSet(load_profiles(d))
        dell = Board(vendor="Dell Inc.", name="07MHG4", machine="Latitude 7420", sku="0A37")
        self.assertEqual(ps.for_board(dell).name, "Dell Latitude 7420")
        self.assertEqual(ps.for_board(Board(vendor="HP", name="880D", machine="HP EliteBook 840 G8 Notebook PC")).name,
                         "HP EliteBook 840 G8 Notebook PC")
        self.assertIsNone(ps.for_board(Board(vendor="Dell Inc.", name="0A36XY", machine="Latitude 9999")))
        self.assertIsNone(ps.for_board(Board(vendor="HP", name="83B2")))

    def test_the_listed_models(self):
        ps = ProfileSet(load_profiles(os.path.join(REPO, "models")))
        self.assertEqual(ps.for_board(Board(vendor="Dell Inc.", name="07MHG4", sku="0A36")).name, "Dell Latitude 7420")
        self.assertEqual(ps.for_board(Board(vendor="HP", name="8D1D")).name, "HP Z2 Mini G1a Workstation Desktop PC")
        self.assertIsNone(ps.for_board(Board(vendor="HP", name="880D")))      # four models share it: the firmware says which


if __name__ == "__main__":
    unittest.main()

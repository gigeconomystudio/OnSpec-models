# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Who made a graphics card: one profile per maker, found by the maker's id on the card."""
import os
import unittest

from tests import REPO
from onspec.model import Gpu
from onspec.profiles import ProfileSet, load_profiles, validate_profiles

MAKERS = os.path.join(REPO, "models", "gpu")


class CardMakerTests(unittest.TestCase):
    def test_each_maker_is_a_valid_profile_in_its_place(self):
        self.assertEqual(validate_profiles(os.path.join(REPO, "models"), placed=True), [])
        self.assertEqual(len(load_profiles(MAKERS)), 16)

    def test_a_card_is_named_for_its_maker(self):
        ps = ProfileSet(load_profiles(MAKERS))
        for maker, name in (("3842:3897", "EVGA"), ("1043:87b0", "ASUS"), ("1DA2:e438", "Sapphire"), ("174b:e438", "Sapphire")):
            card = Gpu(bus_id="x", vendor_id="10de", device_id="2206", subsystem_id=maker)
            self.assertEqual(ps.for_card_maker(card).name, name)


if __name__ == "__main__":
    unittest.main()

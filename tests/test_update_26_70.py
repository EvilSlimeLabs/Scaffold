"""The blocks Minecraft 26.70 adds, and the state it adds to an old one.

The update brings five block sets -- calcite, polished calcite, polished calcite
bricks, packed ice bricks and snow bricks -- and brittle ice, which cracks in
four pictures. The icicle and the ice crystal were ids already, with no art,
and now have it. Chiseled soulshale is placed only with commands. Repeaters
save whether they are locked, and the jukebox has a bottom of its own.
"""
import unittest

from scaffold import lookup
from scaffold.pack import armor_stand_geo_class as asgc

SETS = {
    "calcite": ("slab", "double_slab", "stairs", "wall"),
    "polished_calcite": ("", "slab", "double_slab", "stairs", "wall"),
    "polished_calcite_brick": ("s", "_slab", "_double_slab", "_stairs", "_wall"),
    "packed_ice_brick": ("s", "_slab", "_double_slab", "_stairs", "_wall"),
    "snow_brick": ("s", "_slab", "_double_slab", "_stairs", "_wall"),
}
FAMILY = {"slab": "slab", "stairs": "stairs", "wall": "wall"}


def set_blocks():
    """Every block of the five sets, and the family each part is drawn with:
    a double slab is a whole block, so it is a cube."""
    found = {}
    for base, parts in SETS.items():
        for part in parts:
            if base.endswith("brick"):
                name = base + part
            else:
                name = base + ("_" + part if part else "")
            kind = "" if name.endswith("double_slab") else name.rsplit("_", 1)[-1]
            found[name] = FAMILY.get(kind, "cube")
    return found


class DefinitionTests(unittest.TestCase):
    def setUp(self):
        self.defs = lookup.entries("block_definition.json")

    def test_every_block_of_the_new_sets_is_drawn_with_its_shape(self):
        blocks = set_blocks()
        self.assertEqual(len(blocks), 24)
        for name, family in blocks.items():
            self.assertEqual(self.defs.get(name), family, name)

    def test_the_rest_have_families(self):
        self.assertEqual(self.defs["calcite_pillar"], "tree")
        self.assertEqual(self.defs["chiseled_packed_ice"], "cube")
        self.assertEqual(self.defs["chiseled_soulshale"], "cube")
        self.assertEqual(self.defs["brittle_ice"], "brittle_ice")
        self.assertEqual(self.defs["icicle"], "icicle")
        self.assertEqual(self.defs["ice_crystal"], "amethyst")


class FormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geo = asgc.ArmorStandGeo("26.70", offsets=[0, 0, 0])

    def test_brittle_ice_wears_the_picture_of_its_cracks(self):
        self.assertEqual(self.geo.choose("brittle_ice", {"age": 2})[2], 2)

    def test_an_icicle_is_drawn_by_its_thickness(self):
        form = self.geo.choose("icicle", {"dripstone_thickness": "middle", "hanging": 1})[0]
        self.assertEqual(form, "middle-1")

    def test_only_an_icicles_base_carries_the_cap(self):
        forms = self.geo.block_shapes["icicle"]
        self.assertEqual(len(forms["base-1"]["offsets"]), 7)
        self.assertEqual(len(forms["tip-1"]["offsets"]), 2)

    def test_an_ice_crystal_turns_to_the_face_it_grew_on(self):
        self.assertIsNotNone(self.geo.choose("ice_crystal", {"minecraft:block_face": "down"})[1])

    def test_a_locked_repeater_is_drawn_locked(self):
        states = {"repeater_delay": 2, "locked": 1, "minecraft:cardinal_direction": "north"}
        self.assertEqual(self.geo.choose("unpowered_repeater", states)[0], "2-1")
        self.assertEqual(self.geo.choose("powered_repeater", states)[0], "2-1")

    def test_a_repeater_saved_before_26_70_is_drawn_unlocked(self):
        states = {"repeater_delay": 2, "minecraft:cardinal_direction": "north"}
        self.assertEqual(self.geo.choose("unpowered_repeater", states)[0], "2")
        forms = self.geo.block_shapes["repeater"]
        self.assertEqual(forms["2"], forms["2-0"])
        self.assertNotEqual(forms["2-0"], forms["2-1"])


class JukeboxTests(unittest.TestCase):
    def test_the_jukebox_has_a_bottom_of_its_own(self):
        from scaffold import jsonc, paths
        blocks = jsonc.load(paths.data("Vanilla_Resource_Pack", "blocks.json"))
        self.assertEqual(blocks["jukebox"]["textures"]["down"], "jukebox_bottom")


if __name__ == "__main__":
    unittest.main()

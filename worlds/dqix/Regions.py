from typing import TYPE_CHECKING

from BaseClasses import Region
from rule_builder.options import OptionFilter
from rule_builder.rules import Has, HasFromListUnique, HasAll, HasAny
from .Items import VOCATION_ITEMS
from .Locations import all_locations_by_region, DQIXLocation
from .options import EndBoss

if TYPE_CHECKING:
    from ..dqix import DragonQuestIX


class Regions:
    def __init__(self, world:"DragonQuestIX"):
        self.world = world
    
    def create_region_with_locations(self, region_name: str):
        region = Region(region_name, self.world.player, self.world.multiworld)
        region.add_locations(locations=all_locations_by_region[region_name], location_type=DQIXLocation)
        return region

    def create_and_connect_regions(self):
        regions = []

        region_angel_falls = self.create_region_with_locations(region_name="Angel Falls")
        region_hexagon = self.create_region_with_locations(region_name="Hexagon")
        region_hexagon.add_event(location_name="Boss: Hexagon", item_name="Defeated Hexagoon", rule=Has("Boss Key: Hexagoon"))
        self.world.create_entrance(region_angel_falls, region_hexagon)

        region_stornway = self.create_region_with_locations(region_name="Stornway")
        region_stornway.add_event(location_name="Boss: Wight Knight", item_name="Defeated Wight Knight", rule=Has("Boss Key: Wight Knight"))
        self.world.create_entrance(region_angel_falls, region_stornway, Has("Defeated Hexagoon") & HasFromListUnique(*VOCATION_ITEMS, count=1))

        region_zere = self.create_region_with_locations(region_name="Zere")
        self.world.create_entrance(region_stornway, region_zere)
        region_brigadoom = self.create_region_with_locations(region_name="Brigadoom")
        region_brigadoom.add_event(location_name="Boss: Morag", item_name="Defeated Morag", rule=HasAll("Boss Key: Morag", "Boss Key: Wight Knight"))
        self.world.create_entrance(region_stornway, region_brigadoom)
        self.world.create_entrance(region_zere, region_brigadoom)

        region_coffinwell = self.create_region_with_locations(region_name="Coffinwell")
        self.world.create_entrance(region_brigadoom, region_coffinwell, HasAll("Defeated Morag", "Defeated Wight Knight") & HasFromListUnique(*VOCATION_ITEMS, count=2, options=[OptionFilter(EndBoss, EndBoss.option_master_of_nuun)], filtered_resolution=True))
        region_quarantomb = self.create_region_with_locations(region_name="Quarantomb")
        region_quarantomb.add_event(location_name="Boss: Ragin' Contagion", item_name="Defeated Ragin' Contagion", rule=Has("Boss Key: Ragin' Contagion"))
        self.world.create_entrance(region_coffinwell, region_quarantomb)

        region_observatory = self.create_region_with_locations(region_name="Observatory (after attack)")
        self.world.create_entrance(region_coffinwell, region_observatory, Has("Defeated Ragin' Contagion") & HasFromListUnique(*VOCATION_ITEMS, count=3, options=[OptionFilter(EndBoss, EndBoss.option_master_of_nuun)], filtered_resolution=True) & HasFromListUnique(*VOCATION_ITEMS, count=2, options=[OptionFilter(EndBoss, EndBoss.option_greygnarl), OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))

        region_alltrades_abbey = self.create_region_with_locations(region_name="Alltrades Abbey")
        self.world.create_entrance(region_observatory, region_alltrades_abbey)
        region_tower_of_trades = self.create_region_with_locations(region_name="Tower of Trades")
        region_tower_of_trades.add_event(location_name="Boss: Master of Nu'un", item_name="Defeated Master of Nu'un", rule=Has("Boss Key: Master of Nu'un"))
        self.world.create_entrance(region_alltrades_abbey, region_tower_of_trades)

        regions.append(region_angel_falls)
        regions.append(region_hexagon)
        regions.append(region_stornway)
        regions.append(region_zere)
        regions.append(region_brigadoom)
        regions.append(region_coffinwell)
        regions.append(region_quarantomb)
        regions.append(region_observatory)
        regions.append(region_alltrades_abbey)
        regions.append(region_tower_of_trades)

        if self.world.options.end_boss.value in [EndBoss.option_greygnarl, EndBoss.option_corvus]:
            region_porth_llaffan = self.create_region_with_locations(region_name="Porth Llaffan")
            self.world.create_entrance(region_observatory, region_porth_llaffan)
            self.world.create_entrance(region_alltrades_abbey, region_porth_llaffan)
            region_tywll_cave = self.create_region_with_locations(region_name="Tywll Cave")
            region_tywll_cave.add_event(location_name="Boss: Lleviathan", item_name="Defeated Lleviathan", rule=Has("Boss Key: Lleviathan"))
            self.world.create_entrance(region_porth_llaffan, region_tywll_cave)

            region_slurry_quay = self.create_region_with_locations(region_name="Slurry Quay")
            self.world.create_entrance(region_porth_llaffan, region_slurry_quay, Has("Defeated Lleviathan"))

            region_dourbridge = self.create_region_with_locations(region_name="Dourbridge")
            self.world.create_entrance(region_slurry_quay, region_dourbridge)

            region_heights_of_loneliness = self.create_region_with_locations(region_name="Heights of Loneliness")
            self.world.create_entrance(region_dourbridge, region_heights_of_loneliness)
            region_zere_rocks = self.create_region_with_locations(region_name="Zere Rocks")
            region_zere_rocks.add_event(location_name="Boss: Garth Goyle", item_name="Defeated Garth Goyle", rule=Has("Boss Key: Garth Goyle"))
            self.world.create_entrance(region_heights_of_loneliness, region_zere_rocks)

            region_bloomingdale = self.create_region_with_locations(region_name="Bloomingdale")
            self.world.create_entrance(region_dourbridge, region_bloomingdale)
            region_bad_cave = self.create_region_with_locations(region_name="Bad Cave")
            region_bad_cave.add_event(location_name="Boss: Tyrantula", item_name="Defeated Tyrantula", rule=Has("Boss Key: Tyrantula"))
            self.world.create_entrance(region_bloomingdale, region_bad_cave)

            region_ocean = self.create_region_with_locations(region_name="Ocean")
            self.world.create_entrance(region_bloomingdale, region_ocean, Has("Defeated Tyrantula"))
            region_ship = self.create_region_with_locations(region_name="Ship")
            self.world.create_entrance(region_ocean, region_ship)

            region_gleeba = self.create_region_with_locations(region_name="Gleeba")
            self.world.create_entrance(region_ocean, region_gleeba)
            region_plumbed_depths = self.create_region_with_locations(region_name="Plumbed Depths")
            region_plumbed_depths.add_event(location_name="Boss: Grand Lizzier", item_name="Defeated Grand Lizzier", rule=Has("Boss Key: Grand Lizzier"))
            self.world.create_entrance(region_gleeba, region_plumbed_depths)

            region_batsureg = self.create_region_with_locations(region_name="Batsureg")
            self.world.create_entrance(region_ocean, region_batsureg)
            region_gerzuun = self.create_region_with_locations(region_name="Gerzuun")
            region_gerzuun.add_event(location_name="Boss: Larstastnaras", item_name="Defeated Larstastnaras", rule=Has("Boss Key: Larstastnaras"))
            self.world.create_entrance(region_batsureg, region_gerzuun)

            region_swinedimpels = self.create_region_with_locations(region_name="Swinedimpels Academy")
            self.world.create_entrance(region_ocean, region_swinedimpels)
            region_old_school = self.create_region_with_locations(region_name="Old School")
            region_old_school.add_event(location_name="Boss: Dreadmaster", item_name="Defeated Dreadmaster", rule=Has("Boss Key: Dreadmaster"))
            self.world.create_entrance(region_swinedimpels, region_old_school)

            region_wormwood_creek = self.create_region_with_locations(region_name="Wormwood Creek")
            self.world.create_entrance(region_ocean, region_wormwood_creek, HasFromListUnique(*VOCATION_ITEMS, count=5, options=[OptionFilter(EndBoss, EndBoss.option_greygnarl)], filtered_resolution=True) & HasFromListUnique(*VOCATION_ITEMS, count=4, options=[OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))
            region_bowhole = self.create_region_with_locations(region_name="Bowhole")
            region_bowhole.add_event(location_name="Boss: Gadrongo", item_name="Defeated Gadrongo", rule=Has("Boss Key: Gadrongo"))
            self.world.create_entrance(region_wormwood_creek, region_bowhole, HasAll("Defeated Master of Nu'un", "Defeated Lleviathan", "Defeated Garth Goyle", "Defeated Tyrantula", "Defeated Grand Lizzier", "Defeated Larstastnaras", "Defeated Dreadmaster"))

            region_upover = self.create_region_with_locations(region_name="Upover")
            self.world.create_entrance(region_wormwood_creek, region_upover, Has("Defeated Gadrongo") & HasFromListUnique(*VOCATION_ITEMS, count=6, options=[OptionFilter(EndBoss, EndBoss.option_greygnarl)], filtered_resolution=True) & HasFromListUnique(*VOCATION_ITEMS, count=5, options=[OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))
            region_magmaroo = self.create_region_with_locations(region_name="Magmaroo")
            region_magmaroo.add_event(location_name="Boss: Greygnarl", item_name="Defeated Greygnarl", rule=Has("Boss Key: Greygnarl"))
            self.world.create_entrance(region_upover, region_magmaroo)

            regions.append(region_porth_llaffan)
            regions.append(region_tywll_cave)
            regions.append(region_slurry_quay)
            regions.append(region_dourbridge)
            regions.append(region_heights_of_loneliness)
            regions.append(region_zere_rocks)
            regions.append(region_bloomingdale)
            regions.append(region_bad_cave)
            regions.append(region_ocean)
            regions.append(region_ship)
            regions.append(region_gleeba)
            regions.append(region_plumbed_depths)
            regions.append(region_batsureg)
            regions.append(region_gerzuun)
            regions.append(region_swinedimpels)
            regions.append(region_old_school)
            regions.append(region_wormwood_creek)
            regions.append(region_bowhole)
            regions.append(region_upover)
            regions.append(region_magmaroo)

            if self.world.options.end_boss.value == EndBoss.option_corvus:
                region_goretress = self.create_region_with_locations(region_name="Goretress")
                region_goretress.add_event(location_name="Boss: Goreham-Hogg (I)", item_name="Defeated Goreham-Hogg (I)", rule=Has("Boss Key: Goreham-Hogg (I)"))
                self.world.create_entrance(region_upover, region_goretress, Has("Defeated Greygnarl"))

                region_gittingham_palace = self.create_region_with_locations(region_name="Gittingham Palace")
                region_gittingham_palace.add_event(location_name="Boss: Hootingham-Gore (I)", item_name="Defeated Hootingham-Gore (I)", rule=Has("Boss Key: Hootingham-Gore (I)"))
                region_gittingham_palace.add_event(location_name="Boss: Goresby-Purrvis (I)", item_name="Defeated Goresby-Purrvis (I)", rule=Has("Boss Key: Goresby-Purrvis (I)"))
                region_gittingham_palace.add_event(location_name="Boss: King Godwyn", item_name="Defeated King Godwyn", rule=Has("Boss Key: King Godwyn"))
                self.world.create_entrance(region_goretress, region_gittingham_palace, Has("Defeated Goreham-Hogg (I)"))

                region_oubliette = self.create_region_with_locations(region_name="Oubliette")
                self.world.create_entrance(region_gittingham_palace, region_oubliette, HasAll("Defeated King Godwyn","Defeated Goreham-Hogg (I)","Defeated Goresby-Purrvis (I)","Defeated Hootingham-Gore (I)") & HasFromListUnique(*VOCATION_ITEMS, count=6, options=[OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))

                region_realm_of_the_mighty_part_1 = self.create_region_with_locations(region_name="Realm of the Mighty - Initial")
                region_realm_of_the_mighty_part_1.add_event(location_name="Boss: Goreham-Hogg (II)", item_name="Defeated Goreham-Hogg (II)", rule=Has("Boss Key: Goreham-Hogg (II)"))
                self.world.create_entrance(region_oubliette, region_realm_of_the_mighty_part_1, HasAll("Defeated Hootingham-Gore (I)", "Defeated Goresby-Purrvis (I)", "Defeated King Godwyn"))

                region_realm_of_the_mighty_part_2 = self.create_region_with_locations(region_name="Realm of the Mighty - After Goreham-Hogg")
                region_realm_of_the_mighty_part_2.add_event(location_name="Boss: Hootingham-Gore (II)", item_name="Defeated Hootingham-Gore (II)", rule=Has("Boss Key: Hootingham-Gore (II)"))
                self.world.create_entrance(region_realm_of_the_mighty_part_1, region_realm_of_the_mighty_part_2, Has("Defeated Goreham-Hogg (II)"))

                region_realm_of_the_mighty_part_3 = self.create_region_with_locations(region_name="Realm of the Mighty - After Hootingham-Gore")
                region_realm_of_the_mighty_part_3.add_event(location_name="Boss: Goresby-Purrvis (II)", item_name="Defeated Goresby-Purrvis (II)", rule=Has("Boss Key: Goresby-Purrvis (II)"))
                self.world.create_entrance(region_realm_of_the_mighty_part_2, region_realm_of_the_mighty_part_3, Has("Defeated Hootingham-Gore (II)"))

                region_realm_of_the_mighty_part_4 = self.create_region_with_locations(region_name="Realm of the Mighty - After Goresby-Purrvis")
                region_realm_of_the_mighty_part_4.add_event(location_name="Boss: Corvus (I)", item_name="Defeated Corvus (I)", rule=Has("Boss Key: Corvus (I)"))
                region_realm_of_the_mighty_part_4.add_event(location_name="Boss: Barbarus", item_name="Defeated Barbarus", rule=Has("Boss Key: Barbarus"))
                region_realm_of_the_mighty_part_4.add_event(location_name="Boss: Corvus (II)", item_name="Defeated Corvus (II)", rule=Has("Boss Key: Corvus (II)"))
                self.world.create_entrance(region_realm_of_the_mighty_part_3, region_realm_of_the_mighty_part_4, Has("Defeated Goresby-Purrvis (II)"))

                regions.append(region_goretress)
                regions.append(region_gittingham_palace)
                regions.append(region_oubliette)
                regions.append(region_realm_of_the_mighty_part_1)
                regions.append(region_realm_of_the_mighty_part_2)
                regions.append(region_realm_of_the_mighty_part_3)
                regions.append(region_realm_of_the_mighty_part_4)

        return regions

    def apply_special_rules(self) -> None:
        self.world.set_rule(spot=self.world.get_location("Stornway Castle - Treasury"), rule=Has("Defeated Morag"))
        self.world.set_rule(spot=self.world.get_location("Quarantomb - B1"), rule=Has("Defeated Ragin' Contagion"))

        if self.world.options.end_boss.value in [EndBoss.option_greygnarl, EndBoss.option_corvus]:
            self.world.set_rule(spot=self.world.get_location("Dourbridge - secret shop"), rule=Has("Ultimate Key"))
            self.world.set_rule(spot=self.world.get_location("The Plumbed Depths - B1 (dungeon)"), rule=HasAny("Ultimate Key", "Magic Key"))
            self.world.set_rule(spot=self.world.get_location("The Plumbed Depths - B2 (graves)"), rule=HasAny("Ultimate Key", "Magic Key"))
            if self.world.options.end_boss.value == EndBoss.option_corvus:
                self.world.set_rule(spot=self.world.get_location("The Magmaroo - Greygnarl's Lair"), rule=Has("Defeated Goreham-Hogg (I)"))
import logging
import os
import typing
from typing import Mapping, Any

import settings
from BaseClasses import Tutorial, Region
from Options import OptionError
from rule_builder.options import OptionFilter
from rule_builder.rules import Has, HasAll, Rule, HasAny, HasFromListUnique
from worlds.AutoWorld import World, WebWorld
# noinspection unused-imports
from .Client import DQIXClient
from .Items import DQIXItems, DQIXItem, all_items, all_items_dict, VOCATION_ITEMS
from .Locations import DQIXLocation, all_locations_dict, all_locations_by_region
from .Rom import DQIXPatch
from .options import EndBoss, DQIXOptions, ShopPrices


class DQIXSettings(settings.Group):
    class RomFile(settings.UserFilePath):
        description = "Dragon Quest IX - Sentinels of the Starry Skies (Europe) ROM file"
        copy_to = "Dragon Quest IX - Sentinels of the Starry Skies (Europe) (En,Fr,De,Es,It).nds"
        md5s = [DQIXPatch.DQIX_HASH]

    rom_file: RomFile = RomFile(RomFile.copy_to)


class DragonQuestIXWeb(WebWorld):
    game_info_languages = ["en"]
    theme = "ocean"
    setup_en = Tutorial(
        tutorial_name="Setup the Game",
        description="This shows you how to setup DQIX properly",
        language="en",
        file_name="setup_en.md",
        link="setup/en",
        authors=["kid2407"]
    )

    tutorials = [setup_en]


class DragonQuestIX(World):
    game = "Dragon Quest IX"
    required_client_version = (0, 6, 7)
    origin_region_name = "Angel Falls"
    web = DragonQuestIXWeb()

    item_helper = DQIXItems()

    location_name_to_id = all_locations_dict
    item_name_to_id = all_items

    options_dataclass = DQIXOptions
    options: DQIXOptions
    settings: typing.ClassVar[DQIXSettings]

    def generate_early(self) -> None:
        if self.options.randomize_shop_price.value != ShopPrices.option_vanilla and self.options.shop_price_min > self.options.shop_price_max:
            logging.warning("Maximum shop price is lower than Minimum shop price - setting the Maximum shop price to the minimum")
            self.options.shop_price_max.value = self.options.shop_price_min.value

    def create_item(self, name: str) -> "DQIXItem":
        cur_item_data = all_items_dict[name]
        return DQIXItem(name, cur_item_data.classification, cur_item_data.code, self.player, cur_item_data.item_type.value)

    def create_items(self) -> None:
        total_location_count = len(self.multiworld.get_unfilled_locations(self.player))
        # Generate / Load all progression items
        progression_item_names = self.item_helper.get_active_progression_items(self.options)

        items = [self.create_item(name) for name in progression_item_names]

        # Fill up to X% of the remaining item slots with useful items
        useful_factor = round((100 - self.options.filler_amount.value) / 100, 2)
        useful_items_count = round((total_location_count - len(items)) * useful_factor)
        items += [self.create_item(useful_item) for useful_item in self.random.choices(population=list(self.item_helper.useful_items.keys()), k=useful_items_count)]

        # remaining items are filler, atm money and gold
        items += [self.create_item(self.get_filler_item_name()) for _ in range(total_location_count - len(items))]

        self.multiworld.itempool += items

    def create_regions(self) -> None:
        regions = self.create_and_connect_regions()
        for region in regions:
            self.multiworld.regions.append(region)

        self.apply_special_rules()

        # Goal condition
        self.set_completion_rule(self.get_completion_condition())

    def create_region_with_locations(self, region_name: str):
        region = Region(region_name, self.player, self.multiworld)
        region.add_locations(locations=all_locations_by_region[region_name], location_type=DQIXLocation)
        return region

    def create_and_connect_regions(self):
        regions = []

        region_angel_falls = self.create_region_with_locations(region_name="Angel Falls")
        region_hexagon = self.create_region_with_locations(region_name="Hexagon")
        region_hexagon.add_event(location_name="Boss: Hexagon", item_name="Defeated Hexagoon", rule=Has("Boss Key: Hexagoon"))
        self.create_entrance(region_angel_falls, region_hexagon)

        region_stornway = self.create_region_with_locations(region_name="Stornway")
        region_stornway.add_event(location_name="Boss: Wight Knight", item_name="Defeated Wight Knight", rule=Has("Boss Key: Wight Knight"))
        self.create_entrance(region_angel_falls, region_stornway, Has("Defeated Hexagoon") & HasFromListUnique(*VOCATION_ITEMS, count=1))

        region_zere = self.create_region_with_locations(region_name="Zere")
        self.create_entrance(region_stornway, region_zere)
        region_brigadoom = self.create_region_with_locations(region_name="Brigadoom")
        region_brigadoom.add_event(location_name="Boss: Morag", item_name="Defeated Morag", rule=HasAll("Boss Key: Morag", "Boss Key: Wight Knight"))
        self.create_entrance(region_stornway, region_brigadoom)
        self.create_entrance(region_zere, region_brigadoom)

        region_coffinwell = self.create_region_with_locations(region_name="Coffinwell")
        self.create_entrance(region_brigadoom, region_coffinwell, HasAll("Defeated Morag", "Defeated Wight Knight") & HasFromListUnique(*VOCATION_ITEMS, count=2, options=[OptionFilter(EndBoss, EndBoss.option_master_of_nuun)], filtered_resolution=True))
        region_quarantomb = self.create_region_with_locations(region_name="Quarantomb")
        region_quarantomb.add_event(location_name="Boss: Ragin' Contagion", item_name="Defeated Ragin' Contagion", rule=Has("Boss Key: Ragin' Contagion"))
        self.create_entrance(region_coffinwell, region_quarantomb)

        region_observatory = self.create_region_with_locations(region_name="Observatory")
        self.create_entrance(region_coffinwell, region_observatory, Has("Defeated Ragin' Contagion") & HasFromListUnique(*VOCATION_ITEMS, count=3, options=[OptionFilter(EndBoss, EndBoss.option_master_of_nuun)], filtered_resolution=True) & HasFromListUnique(*VOCATION_ITEMS, count=2, options=[OptionFilter(EndBoss, EndBoss.option_greygnarl), OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))

        region_alltrades_abbey = self.create_region_with_locations(region_name="Alltrades Abbey")
        self.create_entrance(region_observatory, region_alltrades_abbey)
        region_tower_of_trades = self.create_region_with_locations(region_name="Tower of Trades")
        region_tower_of_trades.add_event(location_name="Boss: Master of Nu'un", item_name="Defeated Master of Nu'un", rule=Has("Boss Key: Master of Nu'un"))
        self.create_entrance(region_alltrades_abbey, region_tower_of_trades)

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

        if self.options.end_boss.value in [EndBoss.option_greygnarl, EndBoss.option_corvus]:
            region_porth_llaffan = self.create_region_with_locations(region_name="Porth Llaffan")
            self.create_entrance(region_observatory, region_porth_llaffan)
            self.create_entrance(region_alltrades_abbey, region_porth_llaffan)
            region_tywll_cave = self.create_region_with_locations(region_name="Tywll Cave")
            region_tywll_cave.add_event(location_name="Boss: Lleviathan", item_name="Defeated Lleviathan", rule=Has("Boss Key: Lleviathan"))
            self.create_entrance(region_porth_llaffan, region_tywll_cave)

            region_slurry_quay = self.create_region_with_locations(region_name="Slurry Quay")
            self.create_entrance(region_porth_llaffan, region_slurry_quay, Has("Defeated Lleviathan"))

            region_dourbridge = self.create_region_with_locations(region_name="Dourbridge")
            self.create_entrance(region_slurry_quay, region_dourbridge)

            region_heights_of_loneliness = self.create_region_with_locations(region_name="Heights of Loneliness")
            self.create_entrance(region_dourbridge, region_heights_of_loneliness)
            region_zere_rocks = self.create_region_with_locations(region_name="Zere Rocks")
            region_zere_rocks.add_event(location_name="Boss: Garth Goyle", item_name="Defeated Garth Goyle", rule=Has("Boss Key: Garth Goyle"))
            self.create_entrance(region_heights_of_loneliness, region_zere_rocks)

            region_bloomingdale = self.create_region_with_locations(region_name="Bloomingdale")
            self.create_entrance(region_dourbridge, region_bloomingdale)
            region_bad_cave = self.create_region_with_locations(region_name="Bad Cave")
            region_bad_cave.add_event(location_name="Boss: Tyrantula", item_name="Defeated Tyrantula", rule=Has("Boss Key: Tyrantula"))
            self.create_entrance(region_bloomingdale, region_bad_cave)

            region_ocean = self.create_region_with_locations(region_name="Ocean")
            self.create_entrance(region_bloomingdale, region_ocean, Has("Defeated Tyrantula"))
            region_ship = self.create_region_with_locations(region_name="Ship")
            self.create_entrance(region_ocean, region_ship)

            region_gleeba = self.create_region_with_locations(region_name="Gleeba")
            self.create_entrance(region_ocean, region_gleeba)
            region_plumbed_depths = self.create_region_with_locations(region_name="Plumbed Depths")
            region_plumbed_depths.add_event(location_name="Boss: Grand Lizzier", item_name="Defeated Grand Lizzier", rule=Has("Boss Key: Grand Lizzier"))
            self.create_entrance(region_gleeba, region_plumbed_depths)

            region_batsureg = self.create_region_with_locations(region_name="Batsureg")
            self.create_entrance(region_ocean, region_batsureg)
            region_gerzuun = self.create_region_with_locations(region_name="Gerzuun")
            region_gerzuun.add_event(location_name="Boss: Larstastnaras", item_name="Defeated Larstastnaras", rule=Has("Boss Key: Larstastnaras"))
            self.create_entrance(region_batsureg, region_gerzuun)

            region_swinedimpels = self.create_region_with_locations(region_name="Swinedimpels Academy")
            self.create_entrance(region_ocean, region_swinedimpels)
            region_old_school = self.create_region_with_locations(region_name="Old School")
            region_old_school.add_event(location_name="Boss: Dreadmaster", item_name="Defeated Dreadmaster", rule=Has("Boss Key: Dreadmaster"))
            self.create_entrance(region_swinedimpels, region_old_school)

            region_wormwood_creek = self.create_region_with_locations(region_name="Wormwood Creek")
            self.create_entrance(region_ocean, region_wormwood_creek, HasFromListUnique(*VOCATION_ITEMS, count=5, options=[OptionFilter(EndBoss, EndBoss.option_greygnarl)], filtered_resolution=True) & HasFromListUnique(*VOCATION_ITEMS, count=4, options=[OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))
            region_bowhole = self.create_region_with_locations(region_name="Bowhole")
            region_bowhole.add_event(location_name="Boss: Gadrongo", item_name="Defeated Gadrongo", rule=Has("Boss Key: Gadrongo"))
            self.create_entrance(region_wormwood_creek, region_bowhole, HasAll("Defeated Master of Nu'un", "Defeated Lleviathan", "Defeated Garth Goyle", "Defeated Tyrantula", "Defeated Grand Lizzier", "Defeated Larstastnaras", "Defeated Dreadmaster"))

            region_upover = self.create_region_with_locations(region_name="Upover")
            self.create_entrance(region_wormwood_creek, region_upover, Has("Defeated Gadrongo") & HasFromListUnique(*VOCATION_ITEMS, count=6, options=[OptionFilter(EndBoss, EndBoss.option_greygnarl)], filtered_resolution=True) & HasFromListUnique(*VOCATION_ITEMS, count=5, options=[OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))
            region_magmaroo = self.create_region_with_locations(region_name="Magmaroo")
            region_magmaroo.add_event(location_name="Boss: Greygnarl", item_name="Defeated Greygnarl", rule=Has("Boss Key: Greygnarl"))
            self.create_entrance(region_upover, region_magmaroo)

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

            if self.options.end_boss.value == EndBoss.option_corvus:
                region_goretress = self.create_region_with_locations(region_name="Goretress")
                region_goretress.add_event(location_name="Boss: Goreham-Hogg (I)", item_name="Defeated Goreham-Hogg (I)", rule=Has("Boss Key: Goreham-Hogg (I)"))
                self.create_entrance(region_upover, region_goretress, Has("Defeated Greygnarl"))

                region_gittingham_palace = self.create_region_with_locations(region_name="Gittingham Palace")
                region_gittingham_palace.add_event(location_name="Boss: Hootingham-Gore (I)", item_name="Defeated Hootingham-Gore (I)", rule=Has("Boss Key: Hootingham-Gore (I)"))
                region_gittingham_palace.add_event(location_name="Boss: Goresby-Purrvis (I)", item_name="Defeated Goresby-Purrvis (I)", rule=Has("Boss Key: Goresby-Purrvis (I)"))
                region_gittingham_palace.add_event(location_name="Boss: King Godwyn", item_name="Defeated King Godwyn", rule=Has("Boss Key: King Godwyn"))
                self.create_entrance(region_goretress, region_gittingham_palace, Has("Defeated Goreham-Hogg (I)"))

                region_oubliette = self.create_region_with_locations(region_name="Oubliette")
                self.create_entrance(region_gittingham_palace, region_oubliette, HasAll("Defeated King Godwyn","Defeated Goreham-Hogg (I)","Defeated Goresby-Purrvis (I)","Defeated Hootingham-Gore (I)") & HasFromListUnique(*VOCATION_ITEMS, count=6, options=[OptionFilter(EndBoss, EndBoss.option_corvus)], filtered_resolution=True))

                region_realm_of_the_mighty_part_1 = self.create_region_with_locations(region_name="Realm of the Mighty - Initial")
                region_realm_of_the_mighty_part_1.add_event(location_name="Boss: Goreham-Hogg (II)", item_name="Defeated Goreham-Hogg (II)", rule=Has("Boss Key: Goreham-Hogg (II)"))
                self.create_entrance(region_oubliette, region_realm_of_the_mighty_part_1, HasAll("Defeated Hootingham-Gore (I)", "Defeated Goresby-Purrvis (I)", "Defeated King Godwyn"))

                region_realm_of_the_mighty_part_2 = self.create_region_with_locations(region_name="Realm of the Mighty - After Goreham-Hogg")
                region_realm_of_the_mighty_part_2.add_event(location_name="Boss: Hootingham-Gore (II)", item_name="Defeated Hootingham-Gore (II)", rule=Has("Boss Key: Hootingham-Gore (II)"))
                self.create_entrance(region_realm_of_the_mighty_part_1, region_realm_of_the_mighty_part_2, Has("Defeated Goreham-Hogg (II)"))

                region_realm_of_the_mighty_part_3 = self.create_region_with_locations(region_name="Realm of the Mighty - After Hootingham-Gore")
                region_realm_of_the_mighty_part_3.add_event(location_name="Boss: Goresby-Purrvis (II)", item_name="Defeated Goresby-Purrvis (II)", rule=Has("Boss Key: Goresby-Purrvis (II)"))
                self.create_entrance(region_realm_of_the_mighty_part_2, region_realm_of_the_mighty_part_3, Has("Defeated Hootingham-Gore (II)"))

                region_realm_of_the_mighty_part_4 = self.create_region_with_locations(region_name="Realm of the Mighty - After Goresby-Purrvis")
                region_realm_of_the_mighty_part_4.add_event(location_name="Boss: Corvus (I)", item_name="Defeated Corvus (I)", rule=Has("Boss Key: Corvus (I)"))
                region_realm_of_the_mighty_part_4.add_event(location_name="Boss: Barbarus", item_name="Defeated Barbarus", rule=Has("Boss Key: Barbarus"))
                region_realm_of_the_mighty_part_4.add_event(location_name="Boss: Corvus (II)", item_name="Defeated Corvus (II)", rule=Has("Boss Key: Corvus (II)"))
                self.create_entrance(region_realm_of_the_mighty_part_3, region_realm_of_the_mighty_part_4, Has("Defeated Goresby-Purrvis (II)"))

                regions.append(region_goretress)
                regions.append(region_gittingham_palace)
                regions.append(region_oubliette)
                regions.append(region_realm_of_the_mighty_part_1)
                regions.append(region_realm_of_the_mighty_part_2)
                regions.append(region_realm_of_the_mighty_part_3)
                regions.append(region_realm_of_the_mighty_part_4)

        return regions

    def get_filler_item_name(self) -> str:
        return self.random.choice(self.item_helper.get_filler_item_names())

    def fill_slot_data(self) -> Mapping[str, Any]:
        return self.options.as_dict("end_boss")

    def generate_output(self, output_directory: str) -> None:
        patch = DQIXPatch(path=os.path.join(output_directory, self.multiworld.get_out_file_name_base(self.player) + DQIXPatch.patch_file_ending), player=self.player, player_name=self.player_name, world=self)
        patch.write(os.path.join(output_directory, f"{self.multiworld.get_out_file_name_base(self.player)}{patch.patch_file_ending}"))

    def get_completion_condition(self) -> Rule:
        match self.options.end_boss.value:
            case EndBoss.option_master_of_nuun:
                return Has("Defeated Master of Nu'un")
            case EndBoss.option_greygnarl:
                return Has("Defeated Greygnarl")
            case EndBoss.option_corvus:
                return Has("Defeated Corvus (II)")

        raise OptionError(f"Invalid option for `target_boss`: " + str(self.options.end_boss.value))

    def apply_special_rules(self) -> None:
        self.set_rule(spot=self.get_location("Stornway Castle - Treasury"), rule=Has("Defeated Morag"))
        self.set_rule(spot=self.get_location("Quarantomb - B1"), rule=Has("Defeated Ragin' Contagion"))

        if self.options.end_boss.value in [EndBoss.option_greygnarl, EndBoss.option_corvus]:
            self.set_rule(spot=self.get_location("Dourbridge - secret shop"), rule=Has("Ultimate Key"))
            self.set_rule(spot=self.get_location("The Plumbed Depths - B1 (dungeon)"), rule=HasAny("Ultimate Key", "Magic Key"))
            self.set_rule(spot=self.get_location("The Plumbed Depths - B2 (graves)"), rule=HasAny("Ultimate Key", "Magic Key"))
            if self.options.end_boss.value == EndBoss.option_corvus:
                self.set_rule(spot=self.get_location("The Magmaroo - Greygnarl's Lair"), rule=Has("Defeated Goreham-Hogg (I)"))

import logging
import os
import typing
from typing import Mapping, Any

import settings
from BaseClasses import Tutorial
from Options import OptionError
from rule_builder.rules import Has, Rule
from worlds.AutoWorld import World, WebWorld
# noinspection unused-imports
from .Client import DQIXClient
from .Items import DQIXItems, DQIXItem, all_items, all_items_dict, ItemType
from .Locations import DQIXLocation, all_locations_dict, all_locations_by_region
from .Regions import Regions
from .Rom import DQIXPatch
from .game.loot.LootContainer import LootType
from .helper.InventoryHelper import InventoryHelper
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
        cur_item_data = DQIXItems.all_items_dict[name]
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
        region_object = Regions(self)
        regions = region_object.create_and_connect_regions()
        for region in regions:
            self.multiworld.regions.append(region)

        region_object.apply_special_rules()

        # Goal condition
        self.set_completion_rule(self.get_completion_condition())

    def get_filler_item_name(self) -> str:
        return self.random.choice(self.item_helper.get_filler_item_names())

    def fill_slot_data(self) -> Mapping[str, Any]:
        return self.options.as_dict("end_boss")

    def generate_output(self, output_directory: str) -> None:
        patch = DQIXPatch(path=os.path.join(output_directory, self.multiworld.get_out_file_name_base(self.player) + DQIXPatch.patch_file_ending), player=self.player, player_name=self.player_name, world=self)
        patch.red_chest_data = self.generate_red_chest_data()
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


    def generate_red_chest_data(self) -> dict[int, dict[str, int]]:
        data = {}
        chest_locations = [loc for loc in self.multiworld.get_filled_locations(self.player) if loc.address is not None and loc.address >= 1000000]
        for location in chest_locations:
            item_type = InventoryHelper.determine_item_type(location.item.code)
            if item_type is None or item_type in [ItemType.BOSS_KEY, ItemType.EXPERIENCE]:
                content_type = LootType.NOTHING
            elif item_type == ItemType.GOLD:
                content_type = LootType.GOLD
            else:
                content_type = LootType.ITEM

            data[location.address] = {
                "item_id": location.item.code,
                "content_type": content_type,
            }

        return data

import json
import logging
import zipfile
from copy import deepcopy
from logging import Logger
from random import Random
from typing import TYPE_CHECKING, Dict, List

from Options import OptionError
from ..apnds.rom import Rom
from ..game.shop.ShopContainer import ShopContainer
from ..game.shop.ShopData import ShopData, ShopConfig
from ..options import RandomizeShops, ShopPrices

if TYPE_CHECKING:
    from .. import DQIXPatch

logger: Logger = logging.getLogger("Client")


def write_patch(patch_instance: "DQIXPatch", opened_zipfile: zipfile.ZipFile) -> None:
    options = patch_instance.world.options
    world_random = patch_instance.world.random

    if options.randomize_shops.value != options.randomize_shops.option_none:
        opened_zipfile.writestr("shop_data.json", json.dumps(randomize_shops(world_random, options.randomize_shops.value)))
    if options.randomize_shop_price != ShopPrices.option_vanilla:
        opened_zipfile.writestr("shop_price_modifiers.json", json.dumps(randomize_shop_price_modifiers(world_random, options.randomize_shop_price.value, options.shop_price_min.value, options.shop_price_max.value)))


def patch(rom: Rom, patch_instance: "DQIXPatch") -> None:
    shop_data = bytearray(rom.files["/data/bin/menu/shopdata1.bin"])
    shop_container = ShopContainer.create_from_bytes(shop_data)

    if patch_instance.has_file("shop_data.json"):
        shop_container.apply_new_shop_data(patch_instance.get_file("shop_data.json"))

    if patch_instance.has_file("shop_price_modifiers.json"):
        shop_container.apply_shop_price_modifiers(patch_instance.get_file("shop_price_modifiers.json"))

    rom.files["/data/bin/menu/shopdata1.bin"] = shop_container.to_bytes()


def get_backup_item(shop_type: int, current_items: List[int], world_random: Random) -> int:
    replacements = []

    # Weapons
    if shop_type in [ShopData.SHOP_TYPE_WEAPONS, ShopData.SHOP_TYPE_ALL, ShopData.SHOP_TYPE_ALL_EQUIPMENT, ShopData.SHOP_TYPE_MIXED]:
        replacements.extend([20015, 20023, 20003, 20515, 20513, 19065, 19064, 19052, 20400, 20496, 20495, 20311, 20301, 20308, 20613, 20812, 20804, 20806, 20115, 20114, 20104, 20209, 19162, 20712, 20912])

    # Armor
    if shop_type in [ShopData.SHOP_TYPE_ARMOR, ShopData.SHOP_TYPE_ALL, ShopData.SHOP_TYPE_ALL_EQUIPMENT]:
        replacements.extend([21294, 21280, 21299, 12805, 12795, 12801, 12418, 13606, 13305, 13521, 13003, 15045, 16263, 17103, 17405])

    # Accessories
    if shop_type in [ShopData.SHOP_TYPE_COMMON_ITEMS, ShopData.SHOP_TYPE_ALL, ShopData.SHOP_TYPE_MIXED]:
        replacements.extend([18014, 18020, 18034, 18011, 18008, 18001, 18004])

    # Normal Items
    if shop_type in [ShopData.SHOP_TYPE_COMMON_ITEMS, ShopData.SHOP_TYPE_ALL, ShopData.SHOP_TYPE_MIXED]:
        replacements.extend([22258, 22082, 22073, 22020, 22018, 22012, 22002, 22072, 22103])

    replacements = [item for item in replacements if item not in current_items]

    if len(replacements) == 0:
        logger.warning("Could not fill shop with replacements - this should not usually happen.", shop_type, current_items)
        return 0

    return world_random.choice(replacements)


def get_random_valid_item(item_pool: Dict[int, int], existing_items: List[int], world_random: Random, shop_type: int) -> int:
    allowed_items = {k: v for k, v in item_pool.items() if k not in existing_items}
    if len(allowed_items) == 0:
        logger.warning("No allowed items remain - Shop will be have filler items")
        return get_backup_item(shop_type, existing_items, world_random)
    return world_random.choice(list(allowed_items.keys()))


def fill_shops_with_items(all_items: Dict[int, int], all_shops: Dict[int, ShopConfig], world_random: Random):
    shops: Dict[int, Dict[str, List[int] | int]] = {}
    shuffled_shops: Dict[int, ShopConfig] = {}
    unfilled_shops: List[int] = [u[0] for u in sorted(all_shops.items(), key=lambda s: s[1].item_count, reverse=True)]

    for shop_id, shop in all_shops.items():
        shop.items = []
        shuffled_shops[shop_id] = shop
    world_random.shuffle(unfilled_shops)

    while all_items and unfilled_shops:
        force_filled_shop = False

        out_of_stock: List[int] = []
        for item, amount in sorted(all_items.items(), key=lambda single_item: single_item[1], reverse=True):
            if amount >= len(unfilled_shops):
                if amount > len(unfilled_shops):
                    logger.warning("{} shops left to place {} copies of item {} - ignoring the extras".format(len(unfilled_shops), amount, item))
                # Item needs to be force-filled into all remaining shops
                force_filled_shop = True
                for shop_id in unfilled_shops:
                    shuffled_shops[shop_id].items.append(item)
                    if len(shuffled_shops[shop_id].items) == shuffled_shops[shop_id].item_count:
                        unfilled_shops.remove(shop_id)
                out_of_stock.append(item)
        for item in out_of_stock:
            all_items.pop(item)
        if force_filled_shop:
            continue

        # Force fills are done, now fill randomly
        shop_to_fill = unfilled_shops.pop()
        item_fill_count = all_shops[shop_to_fill].item_count - len(shuffled_shops[shop_to_fill].items)

        for i in range(item_fill_count):
            new_item = get_random_valid_item(all_items, shuffled_shops[shop_to_fill].items, world_random, shuffled_shops[shop_to_fill].shop_type)
            if new_item in all_items:
                all_items[new_item] -= 1
                if all_items[new_item] == 0:
                    all_items.pop(new_item)
                shuffled_shops[shop_to_fill].items.append(new_item)
    if all_items:
        logger.warning("Still items left after filled all shops - something went wrong!")
        logger.warning("Remaining items in pool: " + str(all_items))
    for shop_id, shop in shuffled_shops.items():
        missing_item_count = shop.item_count - len(shop.items)
        if missing_item_count > 0:
            for _ in range(missing_item_count):
                backup_item = get_backup_item(shop.shop_type, shop.items, world_random)
                shop.items.append(backup_item)
                logging.debug("Filling shop {} that is missing slots with {}".format(shop_id, backup_item))

        shops[shop_id] = {"items": shop.items, "shop_type": shop.shop_type}

    return shops


def randomize_shops(world_random: Random, randomization_type: int) -> Dict[int, Dict]:
    if randomization_type == RandomizeShops.option_none:
        raise OptionError("This should not be possible - Trying to randomize shops when randomization_type is \"None\"")
    shops: Dict[int, Dict[str, List[int] | int]] = {}

    if randomization_type == RandomizeShops.option_same_shop_type:
        items_by_shop_type: Dict[int, Dict[int, int]] = ShopData.get_items_by_shop_type()
        shop_configs: Dict[int, Dict[int, ShopConfig]] = {
            ShopData.SHOP_TYPE_WEAPONS: {},
            ShopData.SHOP_TYPE_ARMOR: {},
            ShopData.SHOP_TYPE_COMMON_ITEMS: {},
            ShopData.SHOP_TYPE_ALL: {},
            ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
            ShopData.SHOP_TYPE_MIXED: {}
        }
        for shop_id, shop in ShopData.get_shops_with_data().items():
            shop.items = []
            shop_configs[shop.shop_type][shop_id] = shop

        for shop_type, shops_with_type in shop_configs.items():
            all_items: Dict[int, int] = items_by_shop_type[shop_type]

            shops.update(fill_shops_with_items(all_items, shops_with_type, world_random))

    elif randomization_type == RandomizeShops.option_same_region:
        items_by_region: Dict[str, Dict[int, int]] = ShopData.get_items_by_region()

        shops_configs: Dict[str, Dict[int, ShopConfig]] = {
            ShopData.REGION_NEWID_ISLE: {},
            ShopData.REGION_CENTRAL_ISLAND: {},
            ShopData.REGION_BLOOMINGDALE_AREA: {},
            ShopData.REGION_NORTH_EAST: {},
            ShopData.REGION_POST_FALL: {},
            ShopData.REGION_REST_OF_WORLD: {}
        }

        for shop_id, shop in ShopData.get_shops_with_data().items():
            shop.items = []
            shops_configs[shop.region][shop_id] = shop

        for region, shops_in_region in shops_configs.items():
            all_items: Dict[int, int] = items_by_region[region]

            shops.update(fill_shops_with_items(all_items, shops_in_region, world_random))
    elif randomization_type == RandomizeShops.option_same_shop_type_and_region:
        items_by_region_and_shop_type: Dict[str, Dict[int, Dict[int, int]]] = ShopData.get_items_by_region_and_shop_type()

        shop_configs: Dict[str, Dict[int, Dict[int, ShopConfig]]] = {
            ShopData.REGION_NEWID_ISLE: {
                ShopData.SHOP_TYPE_WEAPONS: {},
                ShopData.SHOP_TYPE_ARMOR: {},
                ShopData.SHOP_TYPE_COMMON_ITEMS: {},
                ShopData.SHOP_TYPE_ALL: {},
                ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
                ShopData.SHOP_TYPE_MIXED: {}
            },
            ShopData.REGION_CENTRAL_ISLAND: {
                ShopData.SHOP_TYPE_WEAPONS: {},
                ShopData.SHOP_TYPE_ARMOR: {},
                ShopData.SHOP_TYPE_COMMON_ITEMS: {},
                ShopData.SHOP_TYPE_ALL: {},
                ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
                ShopData.SHOP_TYPE_MIXED: {}
            },
            ShopData.REGION_BLOOMINGDALE_AREA: {
                ShopData.SHOP_TYPE_WEAPONS: {},
                ShopData.SHOP_TYPE_ARMOR: {},
                ShopData.SHOP_TYPE_COMMON_ITEMS: {},
                ShopData.SHOP_TYPE_ALL: {},
                ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
                ShopData.SHOP_TYPE_MIXED: {}
            },
            ShopData.REGION_NORTH_EAST: {
                ShopData.SHOP_TYPE_WEAPONS: {},
                ShopData.SHOP_TYPE_ARMOR: {},
                ShopData.SHOP_TYPE_COMMON_ITEMS: {},
                ShopData.SHOP_TYPE_ALL: {},
                ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
                ShopData.SHOP_TYPE_MIXED: {}
            },
            ShopData.REGION_POST_FALL: {
                ShopData.SHOP_TYPE_WEAPONS: {},
                ShopData.SHOP_TYPE_ARMOR: {},
                ShopData.SHOP_TYPE_COMMON_ITEMS: {},
                ShopData.SHOP_TYPE_ALL: {},
                ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
                ShopData.SHOP_TYPE_MIXED: {}
            },
            ShopData.REGION_REST_OF_WORLD: {
                ShopData.SHOP_TYPE_WEAPONS: {},
                ShopData.SHOP_TYPE_ARMOR: {},
                ShopData.SHOP_TYPE_COMMON_ITEMS: {},
                ShopData.SHOP_TYPE_ALL: {},
                ShopData.SHOP_TYPE_ALL_EQUIPMENT: {},
                ShopData.SHOP_TYPE_MIXED: {}
            }
        }

        for shop_id, shop in ShopData.get_shops_with_data().items():
            shop.items = []
            shop_configs[shop.region][shop.shop_type][shop_id] = shop

        shops: Dict[int, Dict[str, List[int] | int]] = {}

        for region, shop_data_by_region in shop_configs.items():
            for shop_type, shop_data_by_region_and_type in shop_data_by_region.items():
                all_items: Dict[int, int] = items_by_region_and_shop_type[region][shop_type]

                shops.update(fill_shops_with_items(all_items, deepcopy(shop_data_by_region_and_type), world_random))
    elif randomization_type == RandomizeShops.option_true_random:
        all_shops: Dict[int, ShopConfig] = {}

        for shop_id, shop in ShopData.get_shops_with_data().items():
            shop.items = []
            all_shops[shop_id] = shop

        all_items: Dict[int, int] = ShopData.get_all_items()
        shops = fill_shops_with_items(all_items, all_shops, world_random)

    return shops


def randomize_shop_price_modifiers(world_random: Random, randomize_shop_price: int, min_price: int, max_price: int) -> dict[int, int]:
    shops_with_price_modifier: Dict[int, int] = {}
    shop_price_modifier: int = 100

    if randomize_shop_price == ShopPrices.option_global_shared:
        shop_price_modifier: int = world_random.randint(min_price, max_price)

    for shop_id, shop_config in ShopData.get_shops_with_data().items():
        if not shops_with_price_modifier or randomize_shop_price == ShopPrices.option_global_random:
            shop_price_modifier: int = world_random.randint(min_price, max_price)
        shops_with_price_modifier[shop_id] = shop_price_modifier

    return shops_with_price_modifier

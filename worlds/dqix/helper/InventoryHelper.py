from enum import Enum
from typing import TYPE_CHECKING

from ..Constants import DQIXConstants
from ..Items import ItemType, DQIXItems, VOCATIONS_BY_ITEM_ID
from ..helper.BaseHelper import BaseHelper, WriteAddressGuarded
from ..helper.BestiaryHelper import BestiaryHelper

if TYPE_CHECKING:
    # noinspection protected-member
    from worlds._bizhawk.context import BizHawkClientContext

VOCATION_MASKS: dict[int, int] = {
    22350: 0x0800,  # Bit 11
    22351: 0x0400,  # Bit 10
    22352: 0x0200,  # Bit 9
    22353: 0x0100,  # Bit 8
    22354: 0x0080,  # Bit 7
    22355: 0x0040,  # Bit 6
}


class EquipmentType(Enum):
    WEAPONS = "WEAPONS"
    SHIELDS = "SHIELDS"
    TORSO = "TORSO"
    LEGS = "LEGS"
    HEADWEAR = "HEADWEAR"
    ARMS = "ARMS"
    FOOTWEAR = "FOOTWEAR"
    ACCESSORIES = "ACCESSORIES"


class InventoryHelper(BaseHelper):
    def __init__(self, ctx: "BizHawkClientContext", dqix_client):
        super().__init__(ctx)
        self.dqix_client = dqix_client

    @staticmethod
    def determine_item_type(item_id: int):
        if 12170 <= item_id <= 21379:
            return ItemType.EQUIPMENT
        elif 22000 <= item_id <= 22290:
            return ItemType.IMPORTANT_ITEM if item_id in DQIXItems.IMPORTANT_ITEM_IDS else ItemType.COMMON_ITEM
        elif 22360 <= item_id <= 22363:
            return ItemType.GOLD
        elif 22370 <= item_id <= 22373:
            return ItemType.EXPERIENCE
        elif 22291 <= item_id <= 22313:
            return ItemType.BOSS_KEY
        elif 22350 <= item_id <= 22355:
            return ItemType.VOCATION
        return None

    @staticmethod
    def determine_equipment_type(item_id: int):
        if 19050 <= item_id <= 20918:
            return EquipmentType.WEAPONS
        elif 21000 <= item_id <= 21397:
            return EquipmentType.SHIELDS
        elif 12170 <= item_id <= 12917:
            return EquipmentType.HEADWEAR
        elif 13000 <= item_id <= 13794:
            return EquipmentType.TORSO
        elif 15000 <= item_id <= 15299:
            return EquipmentType.ARMS
        elif 16093 <= item_id <= 16390:
            return EquipmentType.LEGS
        elif 17091 <= item_id <= 17421:
            return EquipmentType.FOOTWEAR
        elif 18000 <= item_id <= 18055:
            return EquipmentType.ACCESSORIES
        return None

    async def grant_received_item(self, item_id: int) -> bool:
        item_type = self.determine_item_type(item_id)

        match item_type:
            case ItemType.GOLD:
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.EXPERIENCE:
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.IMPORTANT_ITEM:
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case ItemType.COMMON_ITEM:
                return await self.give_player_item(item_offset=DQIXConstants.COMMON_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.COMMON_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.COMMON_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.EQUIPMENT:
                return await self.grant_equipment(item_id=item_id)
            case ItemType.BOSS_KEY:
                self.update_unlocked_bosses(boss_key=item_id)
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case ItemType.VOCATION:
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case None:
                self.warning("Uh-oh, could not determine the item type for item with ID = {0}. This should not happen, please report this error to the author.".format(item_id))
                return False

    async def grant_equipment(self, item_id: int) -> bool:
        equipment_type = self.determine_equipment_type(item_id)

        match equipment_type:
            case EquipmentType.WEAPONS:
                return await self.give_player_item(DQIXConstants.WEAPONS_TYPE_OFFSET, DQIXConstants.WEAPONS_COUNTS_OFFSET, DQIXConstants.WEAPONS_SEGMENTS, item_id)
            case EquipmentType.SHIELDS:
                return await self.give_player_item(DQIXConstants.SHIELDS_TYPE_OFFSET, DQIXConstants.SHIELDS_COUNTS_OFFSET, DQIXConstants.SHIELDS_SEGMENTS, item_id)
            case EquipmentType.HEADWEAR:
                return await self.give_player_item(DQIXConstants.HEADWEAR_TYPE_OFFSET, DQIXConstants.HEADWEAR_COUNTS_OFFSET, DQIXConstants.HEADWEAR_SEGMENTS, item_id)
            case EquipmentType.TORSO:
                return await self.give_player_item(DQIXConstants.TORSO_TYPE_OFFSET, DQIXConstants.TORSO_COUNTS_OFFSET, DQIXConstants.TORSO_SEGMENTS, item_id)
            case EquipmentType.ARMS:
                return await self.give_player_item(DQIXConstants.ARMS_TYPE_OFFSET, DQIXConstants.ARMS_COUNTS_OFFSET, DQIXConstants.ARMS_SEGMENTS, item_id)
            case EquipmentType.LEGS:
                return await self.give_player_item(DQIXConstants.LEGS_TYPE_OFFSET, DQIXConstants.LEGS_COUNTS_OFFSET, DQIXConstants.LEGS_SEGMENTS, item_id)
            case EquipmentType.FOOTWEAR:
                return await self.give_player_item(DQIXConstants.FOOTWEAR_TYPE_OFFSET, DQIXConstants.FOOTWEAR_COUNTS_OFFSET, DQIXConstants.FOOTWEAR_SEGMENTS, item_id)
            case EquipmentType.ACCESSORIES:
                return await self.give_player_item(DQIXConstants.ACCESSORIES_TYPE_OFFSET, DQIXConstants.ACCESSORIES_COUNTS_OFFSET, DQIXConstants.ACCESSORIES_SEGMENTS, item_id)
            case None:
                self.warning("Uh-oh, could not determine the equipment type for equipment with ID = {0}. This should not happen, please report this error to the author.".format(item_id))
                return False

    def update_unlocked_bosses(self, boss_key: int) -> None:
        monster_id = BestiaryHelper.BOSS_KEYS_TO_MONSTER_ID[boss_key]
        self.debug("Removing Boss (from normal receive) with monster ID: " + str(monster_id))
        if monster_id in self.dqix_client.forbidden_monsters:
            self.dqix_client.forbidden_monsters.remove(monster_id)

    async def give_player_item(self, item_offset: int, amount_offset: int, segment_count: int, item_id: int, skip_duplicates: bool = False) -> bool:
        item_inventory = await self.read_segments_as_ints_from_ram(item_offset, segment_count, DQIXConstants.ITEM_TYPE_SIZE)

        try:
            target_slot = item_inventory.index(item_id)
            existing_slot = True
            if skip_duplicates:
                return True
        except ValueError:
            try:
                target_slot = item_inventory.index(DQIXConstants.ITEM_DATA_NO_ITEM)
                existing_slot = False
            except ValueError:
                self.warning("Cannot add item \"{}\": No empty slot in inventory found!".format(item_id))
                return False

        item_address = item_offset + 2 * target_slot
        amount_address = amount_offset + target_slot

        if existing_slot:
            old_value = await self.read_int_from_ram(address=amount_address, size=DQIXConstants.ITEM_AMOUNT_SIZE)
            return await self.guarded_write_int_to_ram(address=amount_address, size=DQIXConstants.ITEM_AMOUNT_SIZE, value=min(old_value + 1, 99), current_value=old_value)
        else:
            return await self.guarded_write_ints_to_ram([WriteAddressGuarded(item_address, DQIXConstants.ITEM_TYPE_SIZE, item_id, DQIXConstants.ITEM_DATA_NO_ITEM), WriteAddressGuarded(amount_address, DQIXConstants.ITEM_AMOUNT_SIZE, 1, 0)])

    async def get_character_experiences(self, experience_offset: int):
        addresses = [experience_offset + vocation * 4 for vocation in range(0, 12)]
        values = await self.read_ints_from_ram(addresses, 4)

        return dict(zip(addresses, values))

    async def process_inventory_items(self, is_at_church: bool, is_at_questers_rest: bool):
        important_items = await self.read_segments_as_ints_from_ram(DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, DQIXConstants.ITEM_TYPE_SIZE)
        important_item_counts = await self.read_segments_as_ints_from_ram(DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, DQIXConstants.ITEM_AMOUNT_SIZE)
        updated_items = []
        updated_item_counts = []

        gold_gained = 0
        xp_gained = 0
        unlocked_vocations = []

        for index, item in enumerate(important_items):
            if item == DQIXConstants.ITEM_DATA_NO_ITEM:
                continue
            processed_item = False
            # Gold items
            if is_at_questers_rest:
                if item == 22360:
                    gold_gained += important_item_counts[index] * 50
                    processed_item = True
                elif item == 22361:
                    gold_gained += important_item_counts[index] * 500
                    processed_item = True
                elif item == 22362:
                    gold_gained += important_item_counts[index] * 5000
                    processed_item = True
                elif item == 22363:
                    gold_gained += important_item_counts[index] * 50000
                    processed_item = True
            if is_at_church:
                # Experience items
                if item == 22370:
                    xp_gained += important_item_counts[index] * 50
                    processed_item = True
                elif item == 22371:
                    xp_gained += important_item_counts[index] * 4096
                    processed_item = True
                elif item == 22372:
                    xp_gained += important_item_counts[index] * 12288
                    processed_item = True
                elif item == 22373:
                    xp_gained += important_item_counts[index] * 40200
                    processed_item = True
                elif item in [22350, 22351, 22352, 22353, 22354, 22355]:
                    unlocked_vocations.append(item)
                    processed_item = True

            if not processed_item:
                updated_items.append(item)
                updated_item_counts.append(important_item_counts[index])

        writes_list: list[WriteAddressGuarded] = []

        if gold_gained > 0:
            current_gold = await self.read_int_from_ram(DQIXConstants.GOLD_IN_BANK, DQIXConstants.GOLD_VALUE_SIZE)
            updated_gold = min(current_gold + gold_gained, 99999999)
            if updated_gold != current_gold:
                writes_list.append(WriteAddressGuarded(DQIXConstants.GOLD_IN_BANK, DQIXConstants.GOLD_VALUE_SIZE, updated_gold, current_gold))
                self.info(f"Updating gold in bank from {current_gold} to {updated_gold}")
                self.client_info(f"You deposited {gold_gained}g worth of Money Bags - Your bank balance is now {updated_gold}g")

        if xp_gained > 0:
            char_1_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_1_VOCATION_EXP_OFFSET)
            char_2_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_2_VOCATION_EXP_OFFSET)
            char_3_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_3_VOCATION_EXP_OFFSET)
            char_4_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_4_VOCATION_EXP_OFFSET)

            for char_data in [char_1_xp, char_2_xp, char_3_xp, char_4_xp]:
                for address, current_xp in char_data.items():
                    new_xp = current_xp + xp_gained
                    writes_list.append(WriteAddressGuarded(address, 4, new_xp, current_xp))

            self.info(f"Granting {xp_gained} XP for all current characters and classes")
            self.client_info(f"Praise the Almighty - You have gained {xp_gained} experience points!")

        if len(unlocked_vocations) > 0:
            data = await self.read_int_from_ram(DQIXConstants.UNLOCKABLE_VOCATIONS_OFFSET, 2)
            new_data = data

            for vocation_item, mask in VOCATION_MASKS.items():
                unlocked = bool(data & mask)
                if vocation_item in unlocked_vocations and not unlocked:
                    target_vocation: str = VOCATIONS_BY_ITEM_ID[vocation_item]
                    self.info("Unlocking vocation: " + target_vocation)
                    self.client_info(f"Praise the Almighty - You can now change your vocation to {target_vocation}!")
                self.info(f"Vocation Unlock - {vocation_item}: {'Yes' if unlocked else 'No'}")

                new_data |= VOCATION_MASKS[vocation_item]

            writes_list.append(WriteAddressGuarded(DQIXConstants.UNLOCKABLE_VOCATIONS_OFFSET, 2, new_data, data))

        if len(writes_list) == 0:
            return

        missing_item_count = DQIXConstants.IMPORTANT_ITEMS_SEGMENTS - len(updated_items)
        updated_items.extend([DQIXConstants.ITEM_DATA_NO_ITEM for _ in range(missing_item_count)])
        updated_item_counts.extend([0 for _ in range(missing_item_count)])

        for index, item in enumerate(updated_items):
            type_address = DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET + 2 * index
            amount_address = DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET + 1 * index
            writes_list.append(WriteAddressGuarded(type_address, 2, item, important_items[index]))
            writes_list.append(WriteAddressGuarded(amount_address, 1, updated_item_counts[index], important_item_counts[index]))

        await self.guarded_write_ints_to_ram(writes_list)

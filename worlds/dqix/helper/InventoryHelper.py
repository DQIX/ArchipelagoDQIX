from enum import Enum
from typing import TYPE_CHECKING

from .BaseHelper import WriteAddressGuarded
from ..Constants import DQIXConstants
from ..Items import ItemType, DQIXItems, VOCATIONS_BY_ITEM_ID
from ..helper.BaseHelper import BaseHelper
from ..helper.BestiaryHelper import BestiaryHelper

if TYPE_CHECKING:
    # noinspection protected-member
    from worlds._bizhawk.context import BizHawkClientContext

VOCATION_MASKS: dict[str, int] = {
    "Ranger": 0x0800,  # Bit 11
    "Luminary": 0x0400,  # Bit 10
    "Sage": 0x0200,  # Bit 9
    "Paladin": 0x0100,  # Bit 8
    "Armamentalist": 0x0080,  # Bit 7
    "Gladiator": 0x0040,  # Bit 6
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
                return await self.grant_gold(item_id=item_id)
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.EXPERIENCE:
                await self.grant_experience(item_id=item_id)
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.IMPORTANT_ITEM:
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case ItemType.COMMON_ITEM:
                return await self.give_player_item(item_offset=DQIXConstants.COMMON_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.COMMON_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.COMMON_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.EQUIPMENT:
                return await self.grant_equipment(item_id=item_id)
            case ItemType.BOSS_KEY:
                await self.grant_boss_item(item_id=item_id)
                return await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case ItemType.VOCATION:
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
                return await self.grant_vocation(item_id=item_id)
            case None:
                self.warning("Uh-oh, could not determine the item type for item with ID = {0}. This should not happen, please report this error to the author.".format(item_id))
                return False
        return True

    async def grant_gold(self, item_id: int) -> bool:
        current_gold = await self.read_int_from_ram(address=DQIXConstants.GOLD_AT_HAND, size=DQIXConstants.GOLD_VALUE_SIZE)
        gold_gained = 0
        match item_id:
            case 22360:
                gold_gained = 50
            case 22361:
                gold_gained = 500
            case 22362:
                gold_gained = 5000
            case 22363:
                gold_gained = 50000
        return await self.guarded_write_int_to_ram(address=DQIXConstants.GOLD_AT_HAND, size=DQIXConstants.GOLD_VALUE_SIZE, value=min(max(current_gold + gold_gained, 0), 999999999), current_value=current_gold)

    async def grant_experience(self, item_id: int) -> bool:
        xp_gained = 0
        match item_id:
            case 22370:
                xp_gained = 50
            case 22371:
                xp_gained = 4096
            case 22372:
                xp_gained = 12288
            case 22373:
                xp_gained = 40200

        if xp_gained > 0:
            char_1_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_1_VOCATION_EXP_OFFSET)
            char_2_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_2_VOCATION_EXP_OFFSET)
            char_3_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_3_VOCATION_EXP_OFFSET)
            char_4_xp = await self.get_character_experiences(experience_offset=DQIXConstants.CHAR_4_VOCATION_EXP_OFFSET)

            return await self.apply_experience([char_1_xp, char_2_xp, char_3_xp, char_4_xp], xp_gained)
        self.warning("Tried to grant 0 XP - this should not happen!")
        return True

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

    async def grant_boss_item(self, item_id: int):
        monster_id = BestiaryHelper.BOSS_KEYS_TO_MONSTER_ID[item_id]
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

    async def apply_experience(self, all_experiences: list[dict[int, int]], earned_experience: int):
        write_data = []
        for char_data in all_experiences:
            for address, current_xp in char_data.items():
                new_xp = current_xp + earned_experience
                write_data.append(WriteAddressGuarded(address, 4, new_xp, current_xp))

        return await self.guarded_write_ints_to_ram(write_data)

    async def grant_vocation(self, item_id: int) -> bool:
        data = await self.read_int_from_ram(DQIXConstants.UNLOCKABLE_VOCATIONS_OFFSET, 2)
        new_data = data

        target_vocation: str = VOCATIONS_BY_ITEM_ID[item_id]

        for vocation, mask in VOCATION_MASKS.items():
            unlocked = bool(data & mask)
            if vocation == target_vocation and not unlocked:
                self.info("Unlocking vocation: " + target_vocation)
            self.debug(f"Vocation Unlock - {vocation}: {'Yes' if unlocked else 'No'}")

        new_data |= VOCATION_MASKS[target_vocation]

        return await self.guarded_write_int_to_ram(DQIXConstants.UNLOCKABLE_VOCATIONS_OFFSET, 2, new_data, data)

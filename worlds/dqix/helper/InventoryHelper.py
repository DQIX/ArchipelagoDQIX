from enum import Enum
from typing import TYPE_CHECKING

from ..Constants import DQIXConstants
from ..Items import ItemType, DQIXItems
from ..Items import VOCATIONS_BY_ITEM_ID
from ..helper.BaseHelper import BaseHelper
from ..helper.BestiaryHelper import BestiaryHelper

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext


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
        if 12000 <= item_id < 22000:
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
        elif 21000 <= item_id < 22000:
            return EquipmentType.SHIELDS
        elif 12100 <= item_id < 13000:
            return EquipmentType.HEADWEAR
        elif 13000 <= item_id < 14000:
            return EquipmentType.TORSO
        elif 15000 <= item_id < 15300:
            return EquipmentType.ARMS
        elif 16000 <= item_id < 16400:
            return EquipmentType.LEGS
        elif 17000 <= item_id < 17500:
            return EquipmentType.FOOTWEAR
        elif 18000 <= item_id <= 18055:
            return EquipmentType.ACCESSORIES
        return None

    async def grant_received_item(self, item_id: int):
        item_type = self.determine_item_type(item_id)

        match item_type:
            case ItemType.GOLD:
                await self.grant_gold(item_id=item_id)
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.EXPERIENCE:
                await self.grant_experience(item_id=item_id)
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.IMPORTANT_ITEM:
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case ItemType.COMMON_ITEM:
                await self.give_player_item(item_offset=DQIXConstants.COMMON_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.COMMON_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.COMMON_ITEMS_SEGMENTS, item_id=item_id)
            case ItemType.EQUIPMENT:
                await self.grant_equipment(item_id=item_id)
            case ItemType.BOSS_KEY:
                await self.grant_boss_item(item_id=item_id)
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case ItemType.VOCATION:
                await self.grant_vocation(item_id=item_id)
                await self.give_player_item(item_offset=DQIXConstants.IMPORTANT_ITEMS_TYPE_OFFSET, amount_offset=DQIXConstants.IMPORTANT_ITEMS_COUNTS_OFFSET, segment_count=DQIXConstants.IMPORTANT_ITEMS_SEGMENTS, item_id=item_id, skip_duplicates=True)
            case None:
                self.warning("Uh-oh, could not determine the item type for item with ID = {0}. This should not happen, please report this error to the author.".format(item_id))

    async def grant_gold(self, item_id: int):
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
        await self.write_int_to_ram(address=DQIXConstants.GOLD_AT_HAND, size=DQIXConstants.GOLD_VALUE_SIZE, value=min(max(current_gold + gold_gained, 0), 999999999))

    async def grant_experience(self, item_id: int):
        # TODO Check if it breaks anything when modifying EXP like this
        exp_gained = 0
        match item_id:
            case 22370:
                exp_gained = 50
            case 22371:
                exp_gained = 4096
            case 22372:
                exp_gained = 12288
            case 22373:
                exp_gained = 40200

        if exp_gained > 0:
            character_vocations = await self.read_ints_from_ram([
                DQIXConstants.CHAR_1_CURRENT_VOCATION,
                DQIXConstants.CHAR_2_CURRENT_VOCATION,
                DQIXConstants.CHAR_3_CURRENT_VOCATION,
                DQIXConstants.CHAR_4_CURRENT_VOCATION
            ], 4)

            await self.give_character_experience(current_vocation=character_vocations[0], experience_offset=DQIXConstants.CHAR_1_VOCATION_EXP_OFFSET, earned_experience=exp_gained)
            await self.give_character_experience(current_vocation=character_vocations[1], experience_offset=DQIXConstants.CHAR_2_VOCATION_EXP_OFFSET, earned_experience=exp_gained)
            await self.give_character_experience(current_vocation=character_vocations[2], experience_offset=DQIXConstants.CHAR_3_VOCATION_EXP_OFFSET, earned_experience=exp_gained)
            await self.give_character_experience(current_vocation=character_vocations[3], experience_offset=DQIXConstants.CHAR_4_VOCATION_EXP_OFFSET, earned_experience=exp_gained)

    async def grant_equipment(self, item_id: int):
        equipment_type = self.determine_equipment_type(item_id)

        match equipment_type:
            case EquipmentType.WEAPONS:
                await self.give_player_item(DQIXConstants.WEAPONS_TYPE_OFFSET, DQIXConstants.WEAPONS_COUNTS_OFFSET, DQIXConstants.WEAPONS_SEGMENTS, item_id)
            case EquipmentType.SHIELDS:
                await self.give_player_item(DQIXConstants.SHIELDS_TYPE_OFFSET, DQIXConstants.SHIELDS_COUNTS_OFFSET, DQIXConstants.SHIELDS_SEGMENTS, item_id)
            case EquipmentType.HEADWEAR:
                await self.give_player_item(DQIXConstants.HEADWEAR_TYPE_OFFSET, DQIXConstants.HEADWEAR_COUNTS_OFFSET, DQIXConstants.HEADWEAR_SEGMENTS, item_id)
            case EquipmentType.TORSO:
                await self.give_player_item(DQIXConstants.TORSO_TYPE_OFFSET, DQIXConstants.TORSO_COUNTS_OFFSET, DQIXConstants.TORSO_SEGMENTS, item_id)
            case EquipmentType.ARMS:
                await self.give_player_item(DQIXConstants.ARMS_TYPE_OFFSET, DQIXConstants.ARMS_COUNTS_OFFSET, DQIXConstants.ARMS_SEGMENTS, item_id)
            case EquipmentType.LEGS:
                await self.give_player_item(DQIXConstants.LEGS_TYPE_OFFSET, DQIXConstants.LEGS_COUNTS_OFFSET, DQIXConstants.LEGS_SEGMENTS, item_id)
            case EquipmentType.FOOTWEAR:
                await self.give_player_item(DQIXConstants.FOOTWEAR_TYPE_OFFSET, DQIXConstants.FOOTWEAR_COUNTS_OFFSET, DQIXConstants.FOOTWEAR_SEGMENTS, item_id)
            case EquipmentType.ACCESSORIES:
                await self.give_player_item(DQIXConstants.ACCESSORIES_TYPE_OFFSET, DQIXConstants.ACCESSORIES_COUNTS_OFFSET, DQIXConstants.ACCESSORIES_SEGMENTS, item_id)
            case None:
                self.warning("Uh-oh, could not determine the equipment type for equipment with ID = {0}. This should not happen, please report this error to the author.".format(item_id))

    async def grant_boss_item(self, item_id: int):
        monster_id = BestiaryHelper.BOSS_KEYS_TO_MONSTER_ID[item_id]
        self.debug("Removing Boss (from normal receive) with monster ID: " + str(monster_id))
        if monster_id in self.dqix_client.forbidden_monsters:
            self.dqix_client.forbidden_monsters.remove(monster_id)

    async def give_player_item(self, item_offset: int, amount_offset: int, segment_count: int, item_id: int, skip_duplicates: bool = False):
        item_inventory = await self.read_segments_as_ints_from_ram(item_offset, segment_count, DQIXConstants.ITEM_TYPE_SIZE)

        try:
            target_slot = item_inventory.index(item_id)
            existing_slot = True
            if skip_duplicates:
                return
        except ValueError:
            try:
                target_slot = item_inventory.index(DQIXConstants.ITEM_DATA_NO_ITEM)
                existing_slot = False
            except ValueError:
                self.warning("Cannot add item \"{}\": No empty slot in inventory found!".format(item_id))
                return

        item_address = hex(item_offset + 2 * target_slot)
        amount_address = hex(amount_offset + target_slot)

        if existing_slot:
            old_value = await self.read_int_from_ram(address=amount_address, size=DQIXConstants.ITEM_AMOUNT_SIZE)
            await self.write_int_to_ram(address=amount_address, size=DQIXConstants.ITEM_AMOUNT_SIZE, value=min(old_value + 1, 99))
        else:
            await self.write_int_to_ram(address=item_address, size=DQIXConstants.ITEM_TYPE_SIZE, value=item_id)
            await self.write_int_to_ram(address=amount_address, size=DQIXConstants.ITEM_AMOUNT_SIZE, value=1)

    async def give_character_experience(self, current_vocation: int, experience_offset: int, earned_experience: int):
        self.warning("Current vocation: " + str(current_vocation))
        self.warning("Exp Offset: " + hex(experience_offset))
        if current_vocation == 0:
            return

        for vocation in range(0, 12):
            target_address = experience_offset + vocation * 4
            current_exp = await self.read_int_from_ram(target_address, 4)
            await self.write_int_to_ram(target_address, 4, current_exp + earned_experience)

    async def grant_vocation(self, item_id: int):
        data = await self.read_int_from_ram(DQIXConstants.UNLOCKABLE_VOCATIONS_OFFSET, 2)
        data_as_str: str = '{:016b}'.format(data)

        target_vocation: str = VOCATIONS_BY_ITEM_ID[item_id]

        self.info("Unlocking vocation: " + target_vocation)

        self.debug("Starting vocation data: " + data_as_str)

        ranger: bool = True if int(data_as_str[4:5], 2) == 1 else False
        luminary: bool = True if int(data_as_str[5:6], 2) == 1 else False
        sage: bool = True if int(data_as_str[6:7], 2) == 1 else False
        paladin: bool = True if int(data_as_str[7:8], 2) == 1 else False
        armamentalist: bool = True if int(data_as_str[8:9], 2) == 1 else False
        gladiator: bool = True if int(data_as_str[9:10], 2) == 1 else False

        self.debug("Vocation Unlocks - Ranger: " + ("Yes" if ranger else "No"))
        self.debug("Vocation Unlocks - Luminary: " + ("Yes" if luminary else "No"))
        self.debug("Vocation Unlocks - Sage: " + ("Yes" if sage else "No"))
        self.debug("Vocation Unlocks - Paladin: " + ("Yes" if paladin else "No"))
        self.debug("Vocation Unlocks - Armamentalist: " + ("Yes" if armamentalist else "No"))
        self.debug("Vocation Unlocks - Gladiator: " + ("Yes" if gladiator else "No"))

        if target_vocation == "Ranger":
            ranger = True
        elif target_vocation == "Luminary":
            luminary = True
        elif target_vocation == "Sage":
            sage = True
        elif target_vocation == "Paladin":
            paladin = True
        elif target_vocation == "Armamentalist":
            armamentalist = True
        elif target_vocation == "Gladiator":
            gladiator = True

        out = "0000"

        for voc in [ranger, luminary, sage, paladin, armamentalist, gladiator]:
            out += "1" if voc else "0"

        out += "000000"

        self.debug("New vocation string: " + out)

        await self.write_int_to_ram(DQIXConstants.UNLOCKABLE_VOCATIONS_OFFSET, 2, int(out, 2))

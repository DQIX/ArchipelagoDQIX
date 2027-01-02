from typing import TYPE_CHECKING, Optional, List

# noinspection protected-member
import worlds._bizhawk as bizhawk
from NetUtils import NetworkItem, ClientStatus
# noinspection protected-member
from worlds._bizhawk.client import BizHawkClient
from .Rom import DQIXPatch  # type: ignore[unused-imports]
from ..dqix.Constants import DQIXConstants
from ..dqix.helper.BaseHelper import BaseHelper
from ..dqix.helper.BestiaryHelper import BestiaryHelper
from ..dqix.helper.InventoryHelper import InventoryHelper
from ..dqix.options import EndBoss

if TYPE_CHECKING:
    # noinspection protected-member
    from worlds._bizhawk.context import BizHawkClientContext


class DQIXClient(BizHawkClient):
    base_helper: Optional[BaseHelper] = None
    game = "Dragon Quest IX"
    system = "NDS"
    patch_suffix = ".apdqix"

    def __init__(self):
        self.boss_list_updated = False
        self.forbidden_monsters: list[int] = list(BestiaryHelper.BOSS_KEYS_TO_MONSTER_ID.values())
        self.syncing: bool = False
        self.visited_locations = []
        self.next_expected_item_index = None
        self.current_cycle = 0
        super().__init__()

    async def validate_rom(self, ctx: "BizHawkClientContext") -> bool:
        try:
            # Check ROM name/patch version
            rom_name = ((await bizhawk.read(ctx.bizhawk_ctx, [(0x0, 12, "ROM")]))[0]).decode("ascii")
            if not rom_name.startswith("APDQIX"):
                return False
        except bizhawk.RequestFailedError:
            return False  # Not able to get a response, say no for now

        # All good
        ctx.game = self.game
        ctx.want_slot_data = True
        ctx.items_handling = 0b111

        return True

    async def game_watcher(self, ctx: "BizHawkClientContext") -> None:
        if ctx.server is None:
            return

        if ctx.slot_data is None:
            return

        try:
            if self.base_helper is None:
                self.base_helper = BaseHelper(ctx)
                assert self.base_helper is not None

            if await self.is_ready_and_in_game():
                saved_expected_index = await self.base_helper.read_int_from_ram(DQIXConstants.NEXT_EXPECTED_INDEX, 4)
                # If no previous value is known, use the value loaded from the save
                if self.next_expected_item_index is None:
                    self.next_expected_item_index = saved_expected_index
                    BaseHelper.info("Read next expected index from RAM, it is: " + str(self.next_expected_item_index))
                # If the expected index is lower that before, a save was probably loaded, so we use the new value and request a resync
                elif saved_expected_index < self.next_expected_item_index:
                    self.next_expected_item_index = saved_expected_index
                    self.syncing = True

                if self.syncing:
                    sync_msg = [{'cmd': 'Sync'}]
                    if ctx.locations_checked:
                        # noinspection bad-argument-type
                        sync_msg.append({"cmd": "LocationChecks", "locations": list(ctx.locations_checked)})
                    await ctx.send_msgs(sync_msg)
                    self.syncing = False
                    return

                if self.current_cycle == 0:
                    await self.location_check(ctx)
                elif self.current_cycle == 1:
                    await self.bestiary_check(ctx)
                elif self.current_cycle == 2:
                    await self.process_received_items(ctx)
                elif self.current_cycle == 3:
                    await self.process_inventory_items(ctx)

                self.current_cycle += 1

                if self.current_cycle == 4:
                    self.current_cycle = 0

                # BaseHelper.debug("Completed one round of location, bestiary and received item checks")

        except bizhawk.RequestFailedError:
            # The connector didn't respond. Exit handler and return to main loop to reconnect
            pass

    async def is_ready_and_in_game(self) -> bool:
        assert self.base_helper is not None
        is_in_game = await self.base_helper.read_int_from_ram(address=DQIXConstants.IN_GAME, size=1) == 0
        is_in_battle = await self.base_helper.read_int_from_ram(address=DQIXConstants.IN_BATTLE, size=1) == 0
        has_char_name = await self.base_helper.read_int_from_ram(address=DQIXConstants.HERO_NAME_START, size=1) != 0

        result = is_in_game and has_char_name and not is_in_battle
        if not result:
            # BaseHelper.debug("game is not ready yet. Current data as follows:")
            # BaseHelper.debug("-- is_in_game = " + str(is_in_game))
            # BaseHelper.debug("-- is_in_battle = " + str(is_in_battle))
            # BaseHelper.debug("-- has_char_name = " + str(has_char_name))

            if is_in_game and has_char_name and is_in_battle:
                await self.punish_player()
        else:
            return True
            # BaseHelper.debug("Game is currently ready and runs")

        return result

    async def location_check(self, ctx: "BizHawkClientContext"):
        assert self.base_helper is not None
        # BaseHelper.debug("Begin: Checking Locations")
        current_location = await self.base_helper.read_int_from_ram(address=DQIXConstants.CURRENT_MAP, size=2)
        if current_location not in self.visited_locations:
            self.visited_locations.append(current_location)
            await ctx.check_locations([current_location])
        # BaseHelper.debug("End: Checking Locations")

    async def process_received_items(self, ctx: "BizHawkClientContext"):
        assert self.base_helper is not None
        # BaseHelper.debug("Begin: Checking Received Items")
        network_item: NetworkItem
        inventory_helper = InventoryHelper(ctx=ctx, dqix_client=self)
        for index, network_item in enumerate(ctx.items_received):
            if index == self.next_expected_item_index:
                if not await inventory_helper.grant_received_item(item_id=network_item.item):
                    # If the item could not be granted for whatever reason, try again next cycle / run
                    return
                self.next_expected_item_index = index + 1
                BaseHelper.debug("Updating last known index, it is now " + str(index))
                await self.base_helper.write_int_to_ram(DQIXConstants.NEXT_EXPECTED_INDEX, 4, self.next_expected_item_index)
            elif index > self.next_expected_item_index:
                self.syncing = True
        # BaseHelper.debug("End: Checking Received Items")
        if not self.boss_list_updated:
            self.update_boss_list(ctx.items_received)
            self.boss_list_updated = True

    @staticmethod
    async def bestiary_check(ctx: "BizHawkClientContext"):
        # BaseHelper.debug("Begin: Checking Bestiary")
        bestiary_helper = BestiaryHelper(ctx=ctx)

        target_boss_option = ctx.slot_data["end_boss"]
        match target_boss_option:
            case EndBoss.option_master_of_nuun:
                final_boss_data = await bestiary_helper.get_monster_data(BestiaryHelper.BOSSES.get("Master of Nu'un"))
            case EndBoss.option_greygnarl:
                final_boss_data = await bestiary_helper.get_monster_data(BestiaryHelper.BOSSES.get("Greygnarl"))
            case EndBoss.option_corvus:
                final_boss_data = await bestiary_helper.get_monster_data(BestiaryHelper.BOSSES.get("Corvus (II)"))
            case _:
                final_boss_data = None
        if not ctx.finished_game and final_boss_data is not None and final_boss_data.has_defeated_monster():
            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
            ctx.finished_game = True
        # BaseHelper.debug("End: Checking Bestiary")

    async def punish_player(self):
        assert self.base_helper is not None
        current_monster = await self.base_helper.read_int_from_ram(DQIXConstants.CURRENT_MONSTER, 2)

        if current_monster in self.forbidden_monsters:
            BaseHelper.debug("Punishing for fighting monster with ID = " + str(current_monster))
            for char_hp_address in [DQIXConstants.CHAR_1_BATTLE_HP, DQIXConstants.CHAR_2_BATTLE_HP, DQIXConstants.CHAR_3_BATTLE_HP, DQIXConstants.CHAR_4_BATTLE_HP]:
                char_hp = await self.base_helper.read_int_from_ram(char_hp_address, 2)
                if char_hp > 1:
                    # Set current HP to 1
                    if await self.base_helper.guarded_write_int_to_ram(char_hp_address, 2, 1, char_hp) is None:
                        BaseHelper.debug("Could not update HP at address {} - HP changed while updating from original: {}".format(char_hp_address, char_hp))

            for char_mp_address in [DQIXConstants.CHAR_1_BATTLE_MP, DQIXConstants.CHAR_2_BATTLE_MP, DQIXConstants.CHAR_3_BATTLE_MP, DQIXConstants.CHAR_4_BATTLE_MP]:
                char_mp = await self.base_helper.read_int_from_ram(char_mp_address, 2)
                if char_mp > 0:
                    # Set current MP to 0
                    if await self.base_helper.guarded_write_int_to_ram(char_mp_address, 2, 0, char_mp) is None:
                        BaseHelper.debug("Could not update MP at address {} - MP changed while updating from original: {}".format(char_mp_address, char_mp))

            for char_status_address in [DQIXConstants.CHAR_1_BATTLE_STATUS, DQIXConstants.CHAR_2_BATTLE_STATUS, DQIXConstants.CHAR_3_BATTLE_STATUS, DQIXConstants.CHAR_4_BATTLE_STATUS]:
                current_status = await self.base_helper.read_int_from_ram(char_status_address, 1)
                # If not already dead or paralyzed, combined flag of 0x01 and 0x08
                if not (current_status & 0x09):
                    # Set paralyzed
                    new_status = current_status | 0x08
                    if await self.base_helper.guarded_write_int_to_ram(char_status_address, 1, new_status, current_status) is None:
                        BaseHelper.debug("Could not update Character Status at address {} - Status changed while updating from original: {}".format(char_status_address, current_status))

    def update_boss_list(self, items_received: List[NetworkItem]):
        boss_key_item_ids = BestiaryHelper.BOSS_KEYS_TO_MONSTER_ID.keys()
        lowest_boss_key_id = min(boss_key_item_ids)
        highest_boss_key_id = max(boss_key_item_ids)
        for _, network_item in enumerate(items_received):
            if lowest_boss_key_id <= network_item.item <= highest_boss_key_id:
                monster_id = BestiaryHelper.BOSS_KEYS_TO_MONSTER_ID[network_item.item]
                BaseHelper.debug("Removing Boss with monster ID: " + str(monster_id))
                if monster_id in self.forbidden_monsters:
                    self.forbidden_monsters.remove(monster_id)

    async def process_inventory_items(self, ctx: "BizHawkClientContext"):
        inventory_helper = InventoryHelper(ctx, self)
        current_location = await inventory_helper.read_int_from_ram(address=DQIXConstants.CURRENT_MAP, size=2)

        is_at_church = current_location in DQIXConstants.CHURCHES
        is_at_questers_rest = current_location == DQIXConstants.MAP_QUESTERS_REST

        await inventory_helper.process_inventory_items(is_at_church, is_at_questers_rest)

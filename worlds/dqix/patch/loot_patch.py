import zipfile
from typing import TYPE_CHECKING

from ..apnds.narc import Narc
from ..apnds.rom import Rom
from ..game.LootContainer import LootContainer, LootContainerType, LootType
from ..game.NitroScript import NitroScript

if TYPE_CHECKING:
    from .. import DQIXPatch


def randomize_red_chests(patch_instance: "DQIXPatch"):
    pass


def write_patch(patch_instance: "DQIXPatch", opened_zipfile: zipfile.ZipFile) -> None:
    randomize_red_chests(patch_instance)
    # opened_zipfile.writestr("skilltrees.json", json.dumps(randomize_skill_trees(patch_instance)))


def patch(rom: Rom, patch_instance: "DQIXPatch") -> None:
    archive_data = rom.files["/data/scenario/treasure.nsarc"]
    archive = Narc.from_bytes(archive_data)

    for file_name, file_id in archive.filename_id_map.items():
        script_table = NitroScript.from_bytes(archive.files[file_id])
        red_chests: list[LootContainer] = []
        updated_instructions = []
        for instruction in script_table.instructions:
            if instruction.opcode == '6700':
                chest = LootContainer(instruction)
                if chest.get_container_type() == LootContainerType.RED_CHEST:
                    # red_chests.append(chest)
                    chest.set_item_or_rank(20029)
                    # chest.set_loot_type(LootType.GOLD)
                    instruction = chest.to_instruction()
            updated_instructions.append(instruction)

        script_table.instructions = updated_instructions
        archive.files[file_id] = script_table.to_bytes()

        # if red_chests:
        #     logging.warning(f"\n\n--------------- Treasure Entry: {file_name} ---------------")
        #     for chest in red_chests:
        #         logging.warning("Found red chest, data is as follows:")
        #         logging.warning(f"-- ID: {chest.get_id()}")
        #         logging.warning(f"-- Item ID or Rank: {chest.get_item_or_rank()}")
        #         logging.warning(f"-- Container Type: {chest.get_container_type()}")
        #         logging.warning(f"-- Loot Type: {chest.get_loot_type()}")
        #         logging.warning(f"-- Position: {chest.get_position()}")

    rom.files["/data/scenario/treasure.nsarc"] = archive.to_bytes()

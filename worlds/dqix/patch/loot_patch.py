import logging
import zipfile
from typing import TYPE_CHECKING

from ..apnds.narc import Narc
from ..apnds.rom import Rom
from ..game.Instruction import Instruction
from ..game.LootContainer import LootContainer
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
        # if file_name == "/C01M16.bin" or file_name == "/C01M10.bin":
        logging.warning(f"\n\n--------------- Treasure Entry: {file_name} ---------------")
        script_table = NitroScript.from_bytes(archive.files[file_id])
        red_chests: list[Instruction] = []
        for instruction in script_table.instructions:
            if instruction.opcode == '6700':
                chest = LootContainer(instruction)
                if chest.parameter_count == 6:
                    logging.warning("Found loot container, data is as follows:")
                    logging.warning(f"-- ID: {chest.get_id()}")
                    logging.warning(f"-- Item ID or Rank: {chest.get_item_or_rank()}")
                    logging.warning(f"-- Container Type: {chest.get_container_type()}")
                    logging.warning(f"-- Loot Type: {chest.get_loot_type()}")
                    logging.warning(f"-- Position: {chest.get_position()}")

                red_chests.append(chest)
    # if red_chests:
    #     logging.warning("\nRed Chests in region file named {}".format(file_name))
    #     logging.warning("---------------  ---------------\n")
    # for chest in red_chests:
    # logging.warning("Parameter Count: {}, the values being: {}".format(chest.parameter_count, [x for x in chest.parameter_values]))
    # for i, param in enumerate(chest.parameter_values):
    #     logging.warning("Parameter {}: Type is {}, content is {}".format(i, chest.parameter_types[i], param))

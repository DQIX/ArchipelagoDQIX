import json
import logging
import zipfile
from typing import TYPE_CHECKING

from ..apnds.narc import Narc
from ..apnds.rom import Rom
from ..game.NitroScript import NitroScript
from ..game.loot.LootContainer import LootContainer, LootContainerType

if TYPE_CHECKING:
    from .. import DQIXPatch


def write_patch(patch_instance: "DQIXPatch", opened_zipfile: zipfile.ZipFile) -> None:
    opened_zipfile.writestr("loot_containers.json", json.dumps(patch_instance.red_chest_data))


def patch(rom: Rom, patch_instance: "DQIXPatch") -> None:
    if not patch_instance.has_file("loot_containers.json"):
        raise Exception("Tried to apply loot patch, but loot_containers.json was not present!")

    patch_red_chests(rom, json.loads(patch_instance.get_file("loot_containers.json")))


def patch_red_chests(rom: Rom, data: dict[str, dict[str, int]]):
    archive_data = rom.files["/data/scenario/treasure.nsarc"]
    archive = Narc.from_bytes(archive_data)

    for file_name, file_id in archive.filename_id_map.items():
        logging.warning(f"Parsing file {file_name}")
        script_table = NitroScript.from_bytes(archive.files[file_id])
        updated_instructions = []
        for instruction in script_table.instructions:
            if instruction.opcode == '6700':
                chest = LootContainer(instruction)
                if chest.get_container_type() == LootContainerType.RED_CHEST:
                    logging.warning(f"-- Contains red chest with ID of {chest.get_id()} and default contents {chest.get_item_or_rank()} of type {chest.get_loot_type()}")
                    chest_id = str(1000000 + chest.get_id())
                    if chest_id in data:
                        chest_data: dict[str, int] = data[chest_id]
                        chest.set_item_or_rank(chest_data["item_id"])
                        chest.set_loot_type(chest_data["content_type"])
                        chest.set_locked(False)
                        instruction = chest.to_instruction()

            updated_instructions.append(instruction)

        script_table.instructions = updated_instructions
        archive.files[file_id] = script_table.to_bytes()

    rom.files["/data/scenario/treasure.nsarc"] = archive.to_bytes()

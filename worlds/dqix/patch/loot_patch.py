import json
import zipfile
from typing import TYPE_CHECKING, Any

from ..apnds.narc import Narc
from ..apnds.rom import Rom
from ..game.LootContainer import LootContainer, LootContainerType, LootType
from ..game.NitroScript import NitroScript

if TYPE_CHECKING:
    from .. import DQIXPatch


def randomize_red_chests(patch_instance: "DQIXPatch") -> dict[int, dict[str, Any]]:
    return {}


def write_patch(patch_instance: "DQIXPatch", opened_zipfile: zipfile.ZipFile) -> None:
    opened_zipfile.writestr("loot_containers.json", json.dumps(randomize_red_chests(patch_instance)))


def patch(rom: Rom, patch_instance: "DQIXPatch") -> None:
    archive_data = rom.files["/data/scenario/treasure.nsarc"]
    archive = Narc.from_bytes(archive_data)

    for file_name, file_id in archive.filename_id_map.items():
        script_table = NitroScript.from_bytes(archive.files[file_id])
        updated_instructions = []
        for instruction in script_table.instructions:
            if instruction.opcode == '6700':
                chest = LootContainer(instruction)
                if chest.get_container_type() == LootContainerType.RED_CHEST:
                    chest.set_item_or_rank(20029)
                    # chest.set_loot_type(LootType.GOLD)
                    # chest.set_locked(True)
                    # chest.set_container_type(LootContainerType.BARREL)
                    instruction = chest.to_instruction()
            updated_instructions.append(instruction)

        script_table.instructions = updated_instructions
        archive.files[file_id] = script_table.to_bytes()

    rom.files["/data/scenario/treasure.nsarc"] = archive.to_bytes()

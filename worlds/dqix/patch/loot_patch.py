import logging
import zipfile
from typing import TYPE_CHECKING

from ..apnds.narc import Narc
from ..apnds.rom import Rom
from ..game.Instruction import Instruction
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
        if file_name == "/C01M16.bin":
            logging.warning("\nCurrent file in treasure table: " + file_name + " | Size: " + str(len(archive.files[file_id])) + " bytes")
            script_table = NitroScript.from_bytes(archive.files[file_id])
            red_chests: list[Instruction] = []
            for instruction in script_table.instructions:
                if instruction.opcode == '6700':
                    red_chests.append(instruction)
            if red_chests:
                logging.warning("Red Chests in region file named {}".format(file_name))
                for chest in red_chests:
                    logging.warning("Parameter Count: {}, the values being: {}".format(chest.parameter_count, [x for x in chest.parameter_values]))
                    for i, param in enumerate(chest.parameter_values):
                        logging.warning("Parameter {}: Type is {}, content is {}".format(i, chest.parameter_types[i], param))

from enum import IntEnum

from ..game.Instruction import Instruction


class LootContainerType(IntEnum):
    RED_CHEST = 0
    POT = 1
    BARREL = 2
    CUPBOARD = 3
    BLUE_CHEST = 4


class LootContainer(Instruction):
    def __init__(self, instruction: Instruction):
        super().__init__()
        self.opcode = instruction.opcode
        self.parameter_count = instruction.parameter_count
        self.parameter_types = instruction.parameter_types
        self.parameter_values = instruction.parameter_values

    def get_id(self):
        return int.from_bytes(self.parameter_values[0], "little") >> 16

    def get_item_or_rank(self):
        return int.from_bytes(self.parameter_values[0], "little") & 0xFFFF

    def get_loot_type(self):
        return (int.from_bytes(self.parameter_values[1], "little") & 0b00001100) >> 2

    def get_container_type(self):
        return (int.from_bytes(self.parameter_values[1], "little") & 0b01110000) >> 4

    def get_position(self):
        return [x for x in self.parameter_values[2:]]

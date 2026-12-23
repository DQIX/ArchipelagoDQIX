from enum import IntEnum

from ...game.Instruction import Instruction


class LootContainerType(IntEnum):
    RED_CHEST = 0
    POT = 1
    BARREL = 2
    CUPBOARD = 3
    BLUE_CHEST = 4


class LootType(IntEnum):
    NOTHING = 0
    GOLD = 1
    ITEM = 2
    AMBUSH = 3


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

    def set_item_or_rank(self, item_or_rank: int):
        current = int.from_bytes(self.parameter_values[0], "little")
        # Clear old bytes for the value, then set the new one (same as in get_item_or_rank)
        updated = (current & ~0xFFFF) | (item_or_rank & 0xFFFF)

        self.parameter_values[0] = updated.to_bytes(4, "little")

    def get_loot_type(self):
        return (int.from_bytes(self.parameter_values[1], "little") & 0b00001100) >> 2

    def set_loot_type(self, loot_type: int):
        current = int.from_bytes(self.parameter_values[1], "little")
        mask = 0b00001100
        updated = (current & ~mask) | ((loot_type << 2) & mask)
        self.parameter_values[1] = updated.to_bytes(4, "little")

    def get_container_type(self):
        return (int.from_bytes(self.parameter_values[1], "little") & 0b01110000) >> 4

    def set_container_type(self, container_type: int):
        current = int.from_bytes(self.parameter_values[1], "little")
        mask = 0b01110000
        updated = (current & ~mask) | ((container_type << 4) & mask)
        self.parameter_values[1] = updated.to_bytes(4, "little")

    def is_locked(self):
        return bool(int.from_bytes(self.parameter_values[1], "little") & 1)

    def set_locked(self, locked: bool):
        current = int.from_bytes(self.parameter_values[1], "little")
        mask = 0b00000001
        updated = (current & ~mask) | int(locked)
        self.parameter_values[1] = updated.to_bytes(4, "little")

    def get_position(self):
        return [x for x in self.parameter_values[2:]]

    def to_instruction(self):
        instruction = Instruction()
        instruction.opcode = self.opcode
        instruction.parameter_count = self.parameter_count
        instruction.parameter_types = self.parameter_types
        instruction.parameter_values = self.parameter_values

        return instruction

    def to_dict(self):
        return {
            "id": self.get_id(),
            "loot_type": self.get_loot_type(),
            "item_or_rank": self.get_item_or_rank(),
            "container_type": self.get_container_type()
        }

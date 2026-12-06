from ..game.Instruction import Instruction


class LootContainer(Instruction):
    def __init__(self, instruction: Instruction):
        super().__init__()
        self.opcode = instruction.opcode
        self.parameter_count = instruction.parameter_count
        self.parameter_types = instruction.parameter_types
        self.parameter_values = instruction.parameter_values

    def get_id(self):
        return int(format(int.from_bytes(self.parameter_values[0], "little"), f'0{32}b')[0:16], 2)

    def get_item_or_rank(self):
        return int(format(int.from_bytes(self.parameter_values[0], "little"), f'0{32}b')[16:], 2)

    def get_loot_type(self):
        return int(format(int.from_bytes(self.parameter_values[1], "little"), f'0{8}b')[::-1][3:5], 2)

    def get_container_type(self):
        return int(format(int.from_bytes(self.parameter_values[1], "little"), f'0{8}b')[::-1][5:8], 2)
        # Bits:           0000 1000
        # ContainerType = 0 <== Red Chest
        # lootType      = 2 <== Item

    def get_position(self):
        return [x for x in self.parameter_values[2:]]

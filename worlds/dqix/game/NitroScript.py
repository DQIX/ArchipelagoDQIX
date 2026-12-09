import struct
from math import ceil

from ..game.Instruction import Instruction


class NitroScript:
    instruction_count: int
    data_section_offset: int
    data_section_length: int
    string_count: int
    timestamp: bytes

    def __init__(self):
        self.instructions: list[Instruction] = []

    @staticmethod
    def from_bytes(data: bytes):
        script = NitroScript()

        script.instruction_count, script.data_section_offset, script.data_section_length, script.string_count = struct.unpack("<IIII", data[0:16])
        current_offset = 16
        for _ in range(script.instruction_count):
            instruction = Instruction()
            instruction.opcode = data[current_offset:current_offset + 2].hex()
            current_offset += 2
            instruction.parameter_count = int.from_bytes(data[current_offset:current_offset + 1], "little")
            current_offset += 1
            if instruction.parameter_count > 0:
                types_bin_string = format(int.from_bytes(data[current_offset:current_offset + ceil(instruction.parameter_count / 4)], "little"), f'0{instruction.parameter_count * 2}b')
                for i in range(instruction.parameter_count):
                    offset_start = 2 * i
                    offset_end = offset_start + 2
                    part = types_bin_string[offset_start:offset_end]
                    instruction.parameter_types.append(int(part, 2))
                current_offset += ceil(instruction.parameter_count / 4)
            if current_offset % 4 > 0:
                current_offset += (current_offset % 4) + 2

            for c in range(instruction.parameter_count):
                # param_type = instruction.parameter_types[c]
                # if param_type == 0:
                #     instruction.parameter_values.append(data[current_offset:current_offset + 4].decode("ascii"))
                # elif param_type == 1:
                #     instruction.parameter_values.append(struct.unpack("<I", data[current_offset:current_offset + 4])[0])
                # elif param_type == 2:
                #     instruction.parameter_values.append(struct.unpack("<f", data[current_offset:current_offset + 4])[0])
                # else:
                #     raise Exception("Could not parse a parameter value - this should not happen!", instruction, data[current_offset:current_offset + 4])
                instruction.parameter_values.append(data[current_offset:current_offset + 4])
                current_offset += 4
            script.instructions.append(instruction)

        script.timestamp = data[-32:]

        return script

    def to_bytes(self) -> bytes:
        out = bytearray()
        out += struct.pack("<IIII", self.instruction_count, self.data_section_offset, self.data_section_length, self.string_count)

        for instruction in self.instructions:
            out += instruction.to_bytes()

        missing_offset = len(out) % 16
        if missing_offset > 0:
            for _ in range(16 - missing_offset):
                out += b'\xFF'

        out += self.timestamp

        return bytes(out)

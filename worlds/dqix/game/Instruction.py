import struct
from math import ceil


class Instruction:

    def __init__(self):
        self.opcode: str
        self.parameter_count: int
        self.parameter_types: list[int] = []
        self.parameter_values: list[bytes] = []

    def to_bytes(self) -> bytearray:
        out = bytearray()
        out += bytes.fromhex(self.opcode)
        out += struct.pack("<B", self.parameter_count)

        types_string = ""
        for param_type in self.parameter_types:
            types_string += format(param_type, '02b')

        target_length = ceil(self.parameter_count / 4) * 8
        stuff = format(types_string, f"0>{target_length}")
        for i in reversed(range(0, len(stuff), 8)):
            out += int(stuff[i:i + 8], 2).to_bytes(1, "little")

        missing_offset = len(out) % 4
        if missing_offset > 0:
            for _ in range(4 - missing_offset):
                out += b'\xFF'

        # Actual parameter values
        for param in self.parameter_values:
            out += param

        return out

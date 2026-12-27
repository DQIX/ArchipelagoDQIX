import struct
from copy import deepcopy

from ...game.item.ItemName import ItemName


class ItemNameTable:
    records: list[ItemName]
    string_pool: bytearray

    def __init__(self):
        self.records = []

    @staticmethod
    def from_bytes(data: bytes):
        packed_header = struct.unpack_from("<I", data)[0]

        item_count = packed_header & 0xFFF

        offset = 4
        instance = ItemNameTable()
        for _ in range(item_count):
            instance.records.append(ItemName.from_bytes(data[offset:offset + 16]))
            offset += 16

        instance.string_pool = bytearray(data[offset:])

        return instance

    def to_bytes(self):
        out: bytearray = bytearray()
        out += struct.pack("<I", (len(self.string_pool) << 12) | len(self.records))
        for record in self.records:
            out += record.to_bytes()

        out += self.string_pool

        return out

    def add_copy_of_item(self, new_id: int, source: int, singular: str, plural: str):
        for record in self.records:
            if record.item_id == source:
                new_record = deepcopy(record)
                new_record.item_id = new_id

                new_record.singular_offset = len(self.string_pool)
                self.string_pool += singular.encode("ascii") + b'\x00'

                new_record.plural_offset = len(self.string_pool)
                self.string_pool += plural.encode("ascii") + b'\x00'

                self.records.append(new_record)
                return
        raise Exception(f"Tried to copy from non-existing item with ID {source} to new ID {new_id}")

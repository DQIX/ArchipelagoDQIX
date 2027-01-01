import struct
from copy import deepcopy

from ..item.ItemDefinition import ItemDefinition


class ItemDefinitionTable:
    normal_records: list[ItemDefinition]
    auxiliary_records: list[ItemDefinition]
    flag: int
    category_counts: bytearray
    string_pool_data: bytearray
    unknown_header_bytes: bytearray

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemDefinitionTable()
        instance.normal_records = []
        instance.auxiliary_records = []

        packed_header, instance.unknown_header_bytes, string_pool_size = struct.unpack("<III", data[0:12])
        item_count = packed_header & 0xFFFF
        auxiliary_count = (packed_header >> 16) & 0x7FFF
        instance.flag = (packed_header >> 31) & 1

        offset = 12
        for _ in range(item_count):
            instance.normal_records.append(ItemDefinition.from_bytes(data[offset:offset + 32]))
            offset += 32

        for _ in range(auxiliary_count):
            instance.auxiliary_records.append(ItemDefinition.from_bytes(data[offset:offset + 32]))
            offset += 32

        instance.category_counts = bytearray(data[offset:offset + 88])
        instance.string_pool_data = bytearray(data[offset + 88:])

        return instance

    def to_bytes(self):
        out: bytearray = bytearray()

        out += struct.pack("<III", (self.flag << 31) | (len(self.auxiliary_records) << 16) | len(self.normal_records), self.unknown_header_bytes, len(self.string_pool_data))

        for record in self.normal_records:
            out += record.to_bytes()

        for record in self.auxiliary_records:
            out += record.to_bytes()

        out += self.category_counts

        out += self.string_pool_data

        return out

    def copy_entry(self, new_id: int, source: int):
        for record in self.normal_records:
            if record.item_id == source:
                new_record = deepcopy(record)
                new_record.item_id = new_id
                new_record.set_category(9)
                new_record.set_sub_category(29)
                new_record.string_offset = len(self.string_pool_data)
                return new_record
        raise Exception(f"Tried to copy from non-existing item with ID {source} to new ID {new_id}")

import struct

from .ItemDescription import ItemDescription


class ItemDescriptionTable:
    records: list[ItemDescription]
    string_pool: bytearray

    def __init__(self):
        self.records = []

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemDescriptionTable()

        packed_header = struct.unpack_from("<I", data, 0)[0]

        item_count = packed_header & 0xFFF

        offset = 4
        for _ in range(item_count):
            instance.records.append(ItemDescription.from_bytes(data[offset:offset + 8]))
            offset += 8

        instance.string_pool = bytearray(data[offset:])

        return instance

    def to_bytes(self):
        out = bytearray()

        packed_header = (len(self.string_pool) << 12) | len(self.records)
        out += struct.pack("<I", packed_header)

        for record in self.records:
            out += record.to_bytes()

        out += self.string_pool

        return out

    def add_description_for_item(self, item_id, description: str):
        record = ItemDescription()
        record.item_id = item_id
        record.description_offset = len(self.string_pool)

        self.records.append(record)
        self.string_pool += description.encode("ascii") + b'\x00'

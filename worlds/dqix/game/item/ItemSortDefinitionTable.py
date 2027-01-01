import struct
from copy import deepcopy

from ..item.ItemSortDefinition import ItemSortDefinition


class ItemSortDefinitionTable:
    record_count_plus_3: int
    footer_offset: int
    footer_length: int = 0x1B
    footer_data: bytes
    metadata_field_1: int = int("02", 16)
    metadata_field_2: int = int("00010065", 16)
    metadata_field_3: int = int("00", 16)
    metadata_field_4: int = int("00010064", 16)
    metadata_field_5: int = int("14", 16)
    metadata_field_6: int = int("01010066", 16)
    item_count: int

    records: list[ItemSortDefinition]

    def __init__(self):
        self.records = []

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemSortDefinitionTable()

        footer_offset = struct.unpack_from("<I", data, 0x04)[0]
        item_count = struct.unpack_from("<I", data, 0x24)[0]

        offset = 40

        for i in range(item_count):
            instance.records.append(ItemSortDefinition.from_bytes(data[offset:offset + 28]))
            offset += 28

        instance.footer_data = data[footer_offset:]

        return instance

    def to_bytes(self):
        out: bytearray = bytearray()
        out += struct.pack("<10I",
                           len(self.records) + 3, 40 + (len(self.records) * 28), self.footer_length, self.metadata_field_1,
                           self.metadata_field_2, self.metadata_field_3, self.metadata_field_4,
                           self.metadata_field_5, self.metadata_field_6, len(self.records))

        self.records.sort(key=lambda x: x.default_sort_rank)

        for record in self.records:
            out += record.to_bytes()

        out += self.footer_data

        return out

    def insert_entry(self, new_id: int, source: int, sort_rank: int, localized_sort_rank: int):
        for record in self.records:
            if record.item_id == source:
                new_record = deepcopy(record)
                new_record.item_id = new_id
                new_record.default_sort_rank = sort_rank
                new_record.localized_sort_rank = localized_sort_rank
                new_record.category = 9
                new_record.subcategory = 29
                self.records.append(new_record)
                return
        raise Exception(f"Tried to copy from non-existing item with ID {source} to new ID {new_id}")

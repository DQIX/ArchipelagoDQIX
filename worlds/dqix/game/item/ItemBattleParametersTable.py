import struct
from copy import deepcopy

from ..item.ItemBattleParameters import ItemBattleParameters


class ItemBattleParametersTable:
    records: list[ItemBattleParameters]

    def __init__(self):
        self.records = []

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemBattleParametersTable()

        entry_count = struct.unpack("<I", data[:4])[0]

        offset = 4
        for _ in range(entry_count):
            instance.records.append(ItemBattleParameters.from_bytes(data[offset:offset + 44]))
            offset += 44

        return instance

    def to_bytes(self):
        out = bytearray()
        out += struct.pack("<I", len(self.records))

        for record in self.records:
            out += record.to_bytes()

        return out

    def copy_entry(self, new_id: int, source: int):
        for record in self.records:
            if record.item_id == source:
                new_record = deepcopy(record)
                new_record.item_id = new_id
                self.records.append(new_record)
                return
        raise Exception(f"Tried to copy from non-existing item with ID {source} to new ID {new_id}")

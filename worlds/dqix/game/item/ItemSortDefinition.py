import struct


class ItemSortDefinition:
    constant_1: int
    constant_2: int
    item_id: int
    default_sort_rank: int
    localized_sort_rank: int
    category: int
    subcategory: int

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemSortDefinition()

        instance.constant_1, instance.constant_2, instance.item_id, instance.default_sort_rank, instance.localized_sort_rank, instance.category, instance.subcategory = struct.unpack("<7I", data)

        return instance

    def to_bytes(self) -> bytes:
        return struct.pack("<7I", self.constant_1, self.constant_2, self.item_id, self.default_sort_rank, self.localized_sort_rank, self.category, self.subcategory)

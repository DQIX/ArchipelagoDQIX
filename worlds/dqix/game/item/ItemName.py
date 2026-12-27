import struct


class ItemName:
    singular_offset: int
    plural_offset: int
    grammatical_flags: int
    item_id: int

    @staticmethod
    def from_bytes(data: bytes):
        instance = ItemName()

        instance.singular_offset, instance.plural_offset, instance.grammatical_flags, instance.item_id = struct.unpack("<IIII", data)

        return instance

    def to_bytes(self) -> bytes:
        return struct.pack("<IIII", self.singular_offset, self.plural_offset, self.grammatical_flags, self.item_id)
